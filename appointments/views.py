from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from accounts.models import Doctor
from .models import Appointment
from django.db.models import Q
from datetime import datetime, timedelta, date
from django.contrib import messages
from .models import Doctor, Appointment

# Create your views here.


def generate_time_slots(start_time, end_time, interval=60):
    slots = []
    start = datetime.combine(date.today(), start_time)
    end = datetime.combine(date.today(), end_time)

    while start < end:
        slots.append(start.strftime("%H:%M"))
        start += timedelta(minutes=interval)

    return slots


def book_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    patient = request.user.patient

    selected_date = request.GET.get('date')

    all_slots = generate_time_slots(
        doctor.available_from,
        doctor.available_to,
        interval=30 
    )

    available_slots = all_slots

    if selected_date:
        try:
            selected_day = datetime.strptime(selected_date, "%Y-%m-%d").strftime("%a")

            if doctor.available_days and selected_day not in doctor.available_days:
                available_slots = []
            else:
                booked_slots = Appointment.objects.filter(
                    doctor=doctor,
                    date=selected_date
                ).values_list('time', flat=True)

                booked_slots = [t.strftime("%H:%M") for t in booked_slots]

                available_slots = [
                    slot for slot in all_slots if slot not in booked_slots
                ]

                if selected_date == str(date.today()):
                    now = datetime.now()

                    available_slots = [
                        slot for slot in available_slots
                        if datetime.combine(
                            date.today(),
                            datetime.strptime(slot, "%H:%M").time()
                        ) > now
                    ]

        except:
            available_slots = []

    if request.method == 'POST':
        date_val = request.POST.get('date')
        time_val = request.POST.get('time')

        if Appointment.objects.filter(
            doctor=doctor,
            date=date_val,
            time=time_val
        ).exists():
            return render(request, 'book_appointment.html', {
                'doctor': doctor,
                'available_slots': available_slots,
                'selected_date': selected_date,
                'today': date.today(),
                'error': 'Slot already booked!'
            })

        Appointment.objects.create(
            doctor=doctor,
            patient=patient,
            date=date_val,
            time=time_val
        )

        messages.success(request, "Appointment booked successfully!")
        return redirect('dashboard')

    return render(request, 'book_appointment.html', {
        'doctor': doctor,
        'available_slots': available_slots,
        'selected_date': selected_date,
        'today': date.today()
    })

@login_required(login_url='user_login')
def my_appointments(request):
    patient = request.user.patient 

    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')

    return render(request, 'my_appointments.html', {
        'appointments': appointments
    })



@login_required(login_url='user_login')
def doctor_list(request):
    specialization = request.GET.get('specialization')

    if specialization:
        doctors = Doctor.objects.filter(
            specialization__icontains=specialization
        )
    else:
        doctors = Doctor.objects.all()

    return render(request, 'doctor_list.html', {'doctors': doctors})

    

@login_required(login_url='user_login')
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if request.user == appointment.patient.user:
        appointment.status = 'cancelled'
        appointment.save()

    return redirect('my_appointments')