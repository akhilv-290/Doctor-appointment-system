from django.urls import path
from . import views

urlpatterns = [
    path('book/<int:doctor_id>/',views.book_appointment, name='book_appointment'),
    path('doctors/',views.doctor_list, name='doctor_list'),
    path('my-appointments/',views.my_appointments, name='my_appointments'),
    path('cancel/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
]    