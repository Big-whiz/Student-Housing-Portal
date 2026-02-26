from django.contrib import admin
from .models import Student, Hostel, Room, Allocation, Waitlist
from django.db.models import Sum

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'gender', 'academic_level', 'has_disability')
    list_filter = ('gender', 'academic_level', 'has_disability')
    search_fields = ('student_id', 'name')

@admin.register(Hostel)
class HostelAdmin(admin.ModelAdmin):
    list_display = ('name', 'gender_type', 'total_capacity', 'occupied_beds', 'image')
    
    def occupied_beds(self, obj):
        # Calculate sum of current_occupancy across all rooms in this hostel
        total = obj.rooms.aggregate(total_occupied=Sum('current_occupancy'))['total_occupied']
        return total or 0
    occupied_beds.short_description = 'Occupied Beds'

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'hostel_name', 'bed_capacity', 'current_occupancy', 'is_full_status')
    list_filter = ('hostel',)
    search_fields = ('room_number',)
    
    def hostel_name(self, obj):
        return obj.hostel.name
    
    def is_full_status(self, obj):
        return obj.is_full
    is_full_status.boolean = True
    is_full_status.short_description = 'Is Full?'

@admin.register(Allocation)
class AllocationAdmin(admin.ModelAdmin):
    list_display = ('student', 'room', 'academic_year', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'academic_year')
    search_fields = ('student__name', 'student__student_id', 'room__room_number')
    date_hierarchy = 'created_at'

@admin.register(Waitlist)
class WaitlistAdmin(admin.ModelAdmin):
    list_display = ('student', 'priority_score', 'status', 'academic_year', 'application_date', 'offer_expires_at')
    list_filter = ('status', 'academic_year')
    search_fields = ('student__name', 'student__student_id')
    ordering = ('-priority_score', 'application_date')
    date_hierarchy = 'application_date'
