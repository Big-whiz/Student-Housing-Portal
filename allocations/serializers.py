from rest_framework import serializers
from .models import Room, Allocation, Waitlist, Student

class RoomSerializer(serializers.ModelSerializer):
    hostel_name = serializers.CharField(source='hostel.name', read_only=True)
    hostel_image = serializers.ImageField(source='hostel.image', read_only=True)
    is_full = serializers.BooleanField(read_only=True)

    class Meta:
        model = Room
        fields = ['room_id', 'hostel_name', 'hostel_image', 'room_number', 'bed_capacity', 'current_occupancy', 'is_full']

class AllocationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    room_number = serializers.CharField(source='room.room_number', read_only=True)

    class Meta:
        model = Allocation
        fields = ['allocation_id', 'student', 'student_name', 'room', 'room_number', 'academic_year', 'payment_status', 'created_at']
        read_only_fields = ['allocation_id', 'payment_status', 'created_at']

class WaitlistSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = Waitlist
        fields = ['waitlist_id', 'student', 'student_name', 'academic_year', 'priority_score', 'status', 'application_date', 'offer_expires_at']
        read_only_fields = ['waitlist_id', 'priority_score', 'status', 'application_date', 'offer_expires_at']
