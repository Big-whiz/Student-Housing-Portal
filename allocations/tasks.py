from celery import shared_task
from .services import process_waitlist

@shared_task
def run_waitlist_processor():
    """
    Periodic task to match waitlisted students with available rooms.
    Assume the current academic year is dynamically determined in a real system.
    For this prototype, we'll hardcode or fetch the most active year.
    """
    # In a real app, you'd calculate current academic year dynamically.
    current_academic_year = "2023/2024" 
    
    print(f"Running automated waitlist processor for {current_academic_year}...")
    process_waitlist(current_academic_year)
    return "Waitlist processing completed."
