from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from .models import Student, Room, Allocation, Waitlist

def allocate_room(student: Student, room: Room, academic_year: str) -> Allocation:
    """
    Safely allocates a room to a student using database transactions to prevent double-booking.
    """
    # 1. Basic Gender Validation
    if student.gender != room.hostel.gender_type and room.hostel.gender_type != 'MIXED':
        raise ValueError(f"Gender mismatch: Cannot allocate a {student.get_gender_display()} student to a {room.hostel.get_gender_type_display()} hostel.")

    try:
        # 2. Start a transaction block
        with transaction.atomic():
            # 3. Lock the Room row to prevent concurrent modifications
            locked_room = Room.objects.select_for_update().get(pk=room.pk)
            
            # 4. Check Capacity
            if locked_room.is_full:
                raise ValueError("Room is already at full capacity.")
            
            # 5. Check if student already has an active allocation for the year
            if Allocation.objects.filter(student=student, academic_year=academic_year).exists():
                raise ValueError("Student already has an active allocation for this academic year.")

            # 6. Create Allocation
            allocation = Allocation.objects.create(
                student=student,
                room=locked_room,
                academic_year=academic_year,
                payment_status='PENDING'
            )
            
            # 7. Update Room Occupancy
            locked_room.current_occupancy += 1
            locked_room.save()

            return allocation

    except Exception as e:
        # If any error occurs or validation fails, the transaction automatically rolls back.
        raise e


def calculate_priority_score(student: Student) -> int:
    """
    Calculates the waitlist priority score based on student attributes.
    """
    score = 0
    
    if student.has_disability:
        score += 100
        
    if student.academic_level == 100:
        score += 50
    elif student.academic_level == 400:
        score += 30
    else:
        score += 10
        
    return score


def process_waitlist(academic_year: str):
    """
    Background task logic: Finds available beds and offers them to top waitlist students.
    """
    # Get all waitlist entries for the year that are pending, ordered by priority (desc) then date (asc)
    pending_waitlist = Waitlist.objects.filter(
        academic_year=academic_year, 
        status='PENDING'
    ).order_by('-priority_score', 'application_date')

    for entry in pending_waitlist:
        student = entry.student
        
        # Find an available room that matches the student's gender requirements
        # (For simplicity, we just look for any room that isn't full in an appropriate hostel)
        available_room = None
        
        # We need a transaction here to lock the row while we search and potentially allocate.
        # This is simplified. In reality, you might query for rooms and then try `allocate_room` in a loop.
        with transaction.atomic():
            # Find eligible hostels based on gender
            eligible_hostel_types = [student.gender, 'MIXED']
            
            # Find a room with space (this locking strategy might need refinement depending on db size, 
            # but getting the first available with select_for_update(skip_locked=True) is a good approach for Postgres)
            try:
                available_room = Room.objects.filter(
                    hostel__gender_type__in=eligible_hostel_types,
                    current_occupancy__lt=models.F('bed_capacity')
                ).select_for_update(skip_locked=True).first()
                
                if available_room:
                    # Soft reserve: In a real system you might change the Waitlist status to 'OFFERED'
                    # and set an 'offer_expires_at' datetime, rather than immediately allocating.
                    # For this demo, let's change status to OFFERED and set a 48 hour window.
                    entry.status = 'OFFERED'
                    entry.offer_expires_at = timezone.now() + timedelta(hours=48)
                    entry.save()
                    
                    # TODO: Trigger Email Notification here
                    print(f"Room offered to {student.name}. Expires at {entry.offer_expires_at}")
                    
                    # We continue to the next student if there are more rooms, but since we locked 
                    # one room, the outer loop will find the next student and try to find another room.
                
            except Exception:
                pass 
