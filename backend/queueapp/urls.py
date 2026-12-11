from django.urls import path
from . import views
urlpatterns = [
    path("users/register/", views.RegisterView.as_view()),
    path("users/profile/", views.ProfileView.as_view()),
    path("departments/", views.departments),
    path("services/", views.ServiceListView.as_view()),
    path("services/<int:pk>/", views.ServiceDetailView.as_view()),
    path("services/<int:service_id>/availability/", views.availability),
    path("bookings/", views.BookingListCreateView.as_view()),
    path("bookings/<int:pk>/", views.BookingDetailView.as_view()),
    path("bookings/<int:booking_id>/cancel/", views.cancel_booking),
    path("counter/queue/", views.counter_queue),
    path("counter/bookings/<int:booking_id>/advance/", views.advance_booking),
    path("counter/bookings/<int:booking_id>/no-show/", views.no_show_booking),
]
