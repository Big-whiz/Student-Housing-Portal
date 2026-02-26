from django.test import TransactionTestCase, TestCase
from django.db import IntegrityError
import threading
from allocations.models import Student, Hostel, Room, Allocation, Waitlist
from allocations.services import allocate_room, calculate_priority_score

class AllocationConcurrencyTests(TransactionTestCase):
    """
    Needs TransactionTestCase instead of TestCase to support threads and atomic transaction testing.
    """
    def setUp(self):
        self.hostel = Hostel.objects.create(name="Atomic Hall", gender_type="M", total_capacity=100)
        # Create a room with a bed capacity of EXACTLY 1.
        self.room = Room.objects.create(hostel=self.hostel, room_number="101", bed_capacity=1)
        
        self.student1 = Student.objects.create(student_id="S001", name="Alice Context", gender="M", academic_level=100)
        self.student2 = Student.objects.create(student_id="S002", name="Bob Thread", gender="M", academic_level=100)

    def test_concurrent_allocation_prevents_overbooking(self):
        """
        Simulate two requests trying to book the same room at the exact same time
        where there is only one bed available.
        """
        academic_year = "2023/2024"
        results = []
        exceptions = []

        def worker_allocate(student):
            try:
                # We fetch a fresh instance of the room specifically inside the thread
                # to simulate a totally separate web request.
                fresh_room = Room.objects.get(pk=self.room.pk)
                allocation = allocate_room(student, fresh_room, academic_year)
                results.append(allocation)
            except Exception as e:
                exceptions.append(e)

        # Create two threads representing two concurrent user requests
        t1 = threading.Thread(target=worker_allocate, args=(self.student1,))
        t2 = threading.Thread(target=worker_allocate, args=(self.student2,))

        # Start them at the exact same time
        t1.start()
        t2.start()

        # Wait for both to finish
        t1.join()
        t2.join()

        # Refresh room to see final state
        self.room.refresh_from_db()

        # ONLY ONE allocation should have succeeded due to the select_for_update lock.
        self.assertEqual(len(results), 1)
        
        # ONE thread should have raised a ValueError("Room is already at full capacity.")
        self.assertEqual(len(exceptions), 1)
        self.assertIsInstance(exceptions[0], ValueError)
        
        # The room's occupancy should exactly match the bed capacity (1)
        self.assertEqual(self.room.current_occupancy, 1)


class WaitlistLogicTests(TestCase):
    def setUp(self):
        self.student_standard = Student.objects.create(student_id="W001", name="Standard", gender="F", academic_level=200)
        self.student_freshman = Student.objects.create(student_id="W002", name="Freshman", gender="F", academic_level=100)
        self.student_senior = Student.objects.create(student_id="W003", name="Senior", gender="F", academic_level=400)
        self.student_disabled = Student.objects.create(student_id="W004", name="Disabled", gender="F", academic_level=200, has_disability=True)

    def test_priority_score_calculation(self):
        self.assertEqual(calculate_priority_score(self.student_standard), 10)  # Standard continuing student
        self.assertEqual(calculate_priority_score(self.student_freshman), 50)  # Freshman priority
        self.assertEqual(calculate_priority_score(self.student_senior), 30)    # Final Year priority
        self.assertEqual(calculate_priority_score(self.student_disabled), 110) # Disabled (+100) + Continuing (+10)

    def test_waitlist_ordering(self):
        year = "2024/2025"
        
        # Create waitlist entries in arbitrary order
        w1 = Waitlist.objects.create(student=self.student_standard, academic_year=year, priority_score=calculate_priority_score(self.student_standard))
        w2 = Waitlist.objects.create(student=self.student_freshman, academic_year=year, priority_score=calculate_priority_score(self.student_freshman))
        w3 = Waitlist.objects.create(student=self.student_senior, academic_year=year, priority_score=calculate_priority_score(self.student_senior))
        w4 = Waitlist.objects.create(student=self.student_disabled, academic_year=year, priority_score=calculate_priority_score(self.student_disabled))

        # Query just like the background task does
        ordered_queue = list(Waitlist.objects.filter(academic_year=year, status='PENDING').order_by('-priority_score', 'application_date'))

        # The disabled student (Score 110) should be first
        self.assertEqual(ordered_queue[0], w4)
        # The freshman (Score 50) should be second
        self.assertEqual(ordered_queue[1], w2)
        # The senior (Score 30) should be third
        self.assertEqual(ordered_queue[2], w3)
        # The standard student (Score 10) should be last
        self.assertEqual(ordered_queue[3], w1)
