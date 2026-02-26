from django.urls import path
from . import views

urlpatterns = [
    path('rooms/available/', views.AvailableRoomList.as_view(), name='available-rooms'),
    path('allocate/', views.AllocateRoomView.as_view(), name='allocate-room'),
    path('waitlist/join/', views.JoinWaitlistView.as_view(), name='join-waitlist'),
]
