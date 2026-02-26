from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from datetime import timedelta

class Student(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    LEVEL_CHOICES = [
        (100, 'First Year'),
        (200, 'Second Year'),
        (300, 'Third Year'),
        (400, 'Final Year'),
        (500, 'Postgraduate'),
    ]

    student_id = models.CharField(max_length=20, primary_key=True) # e.g., University ID
    name = models.CharField(max_length=255)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    academic_level = models.IntegerField(choices=LEVEL_CHOICES)
    has_disability = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.student_id})"


class Hostel(models.Model):
    GENDER_TYPE_CHOICES = [
        ('M', 'Male Only'),
        ('F', 'Female Only'),
        ('MIXED', 'Mixed'),
    ]

    hostel_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    gender_type = models.CharField(max_length=5, choices=GENDER_TYPE_CHOICES)
    total_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    image = models.ImageField(upload_to='hostel_images/', blank=True, null=True, help_text="Upload a local image of the hostel")

    def __str__(self):
        return f"{self.name} ({self.get_gender_type_display()})"


class Room(models.Model):
    room_id = models.AutoField(primary_key=True)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=10)
    bed_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    current_occupancy = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('hostel', 'room_number') # Prevent duplicate room numbers in the same hostel

    def __str__(self):
        return f"Room {self.room_number} - {self.hostel.name}"

    @property
    def is_full(self):
        return self.current_occupancy >= self.bed_capacity


class Allocation(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Payment'),
        ('CONFIRMED', 'Payment Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]

    allocation_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='allocations')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='allocations')
    academic_year = models.CharField(max_length=9) # e.g., "2023/2024"
    payment_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Crucial Validation: Single Active Allocation per student per year
        unique_together = ('student', 'academic_year')

    def __str__(self):
        return f"{self.student.name} - {self.room} ({self.academic_year})"


class Waitlist(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('OFFERED', 'Room Offered'),
        ('EXPIRED', 'Offer Expired'),
        ('FULFILLED', 'Allocated'),
    ]

    waitlist_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='waitlist_entries')
    academic_year = models.CharField(max_length=9)
    application_date = models.DateTimeField(auto_now_add=True)
    priority_score = models.IntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    offer_expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'academic_year')

    def __str__(self):
        return f"Waitlist: {self.student.name} (Score: {self.priority_score}) - {self.status}"
