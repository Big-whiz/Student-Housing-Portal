from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Room, Allocation, Waitlist, Student
from .serializers import RoomSerializer, AllocationSerializer, WaitlistSerializer
from .services import allocate_room, calculate_priority_score

class AvailableRoomList(generics.ListAPIView):
    serializer_class = RoomSerializer

    def get_queryset(self):
        """
        Optionally restricts the returned rooms to a given gender,
        by filtering against a `gender` query parameter in the URL.
        """
        queryset = Room.objects.all()
        # Only return rooms that are not full
        queryset = [room for room in queryset if not room.is_full]
        
        gender = self.request.query_params.get('gender')
        if gender:
            # Filter rooms by hostel gender type (allowing MIXED as well)
            queryset = [room for room in queryset if room.hostel.gender_type in [gender, 'MIXED']]
        return queryset


class AllocateRoomView(APIView):
    """
    Endpoint to trigger the room allocation transaction safely.
    """
    def post(self, request):
        student_id = request.data.get('student_id')
        room_id = request.data.get('room_id')
        academic_year = request.data.get('academic_year')

        if not all([student_id, room_id, academic_year]):
            return Response({"error": "student_id, room_id, and academic_year are required."}, status=status.HTTP_400_BAD_REQUEST)

        student = get_object_or_404(Student, pk=student_id)
        room = get_object_or_404(Room, pk=room_id)

        try:
            allocation = allocate_room(student, room, academic_year)
            serializer = AllocationSerializer(allocation)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": "An unexpected error occurred during allocation."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class JoinWaitlistView(APIView):
    """
    Endpoint for a student to apply for the waitlist. Priority score is auto-calculated.
    """
    def post(self, request):
        student_id = request.data.get('student_id')
        academic_year = request.data.get('academic_year')

        if not all([student_id, academic_year]):
            return Response({"error": "student_id and academic_year are required."}, status=status.HTTP_400_BAD_REQUEST)

        student = get_object_or_404(Student, pk=student_id)

        # Check if already on waitlist for this year
        if Waitlist.objects.filter(student=student, academic_year=academic_year).exists():
           return Response({"error": "Student is already on the waitlist for this academic year."}, status=status.HTTP_400_BAD_REQUEST)

        priority_score = calculate_priority_score(student)

        waitlist_entry = Waitlist.objects.create(
            student=student,
            academic_year=academic_year,
            priority_score=priority_score,
            status='PENDING'
        )

        serializer = WaitlistSerializer(waitlist_entry)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
