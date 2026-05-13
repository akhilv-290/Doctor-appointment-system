from django.shortcuts import render, redirect
from .forms import RegisterForm, PatientForm
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from appointments.models import Appointment
from django.contrib.auth.decorators import login_required
from .models import CustomUser,Doctor, Patient
from django.template import TemplateDoesNotExist
from django.db.models import Q



# Create your views here.
def index(request):
    return render(request,'index.html')

def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        messages.success(request, "Message sent successfully!")

    return render(request, 'contact.html')


@login_required(login_url='user_login')
def dashboard(request):
    user = request.user

    if user.user_type == 'doctor':
        doctor = getattr(user, 'doctor', None)

        if not doctor:
            return redirect('user_login') 

        appointments = Appointment.objects.filter(doctor=doctor)

        return render(request, 'dashboard/doctor_dashboard.html', {
            'appointments': appointments
        })

    elif user.user_type == 'patient':
        doctors = Doctor.objects.all()

        return render(request, 'dashboard/patient_dashboard.html', {
            'doctors': doctors
        })

    return redirect('user_login')


@login_required(login_url='user_login')
def doctor_dashboard(request):
    doctor = request.user.doctor
    appointments = Appointment.objects.filter(doctor=doctor)

    q = request.GET.get('q')
    if q:
        appointments = appointments.filter(patient__user__username__icontains=q)

    date = request.GET.get('date')
    if date:
        appointments = appointments.filter(date=date)

    pending_count = appointments.filter(status='pending').count()
    approved_count = appointments.filter(status='approved').count()
    rejected_count = appointments.filter(status='rejected').count()

    return render(request, 'dashboard/doctor_dashboard.html', {
        'appointments': appointments,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count
    })


def patient_dashboard(request):
    query = request.GET.get('q')

    doctors = Doctor.objects.all()

    if query:
        doctors = doctors.filter(
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(specialization__icontains=query) |
            Q(qualification__icontains=query)
        )
        print("RESULTS:", doctors)

    return render(request, 'dashboard/patient_dashboard.html', {
        'doctors': doctors,
        'query': query
    })



def update_status(request, appointment_id, status):
    appointment = Appointment.objects.get(id=appointment_id)
    appointment.status = status
    appointment.save()
    return redirect('doctor_dashboard')



def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user_type = request.POST.get('user_type')

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        if CustomUser.objects.filter(username=username).exists():
            return render(request, 'register.html', {
                'error': 'Username already exists'
            })

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            user_type=user_type,
            first_name=first_name,
            last_name=last_name
        )

        if user_type == 'doctor':
            specialization = request.POST.get('specialization')
            qualification = request.POST.get('qualification')
            available_from = request.POST.get('available_from')
            available_to = request.POST.get('available_to')
            days = request.POST.getlist('available_days') 
            days_string = ", ".join(days)
            image = request.FILES.get('image')

            if not (specialization and qualification and available_from and available_to):
                user.delete()
                return render(request, 'register.html', {
                    'error': 'Fill all doctor fields'
                })

            Doctor.objects.create(
                user=user,
                specialization=specialization,
                qualification=qualification,
                available_from=available_from,
                available_to=available_to,
                available_days=days_string,
                image=image
            )

        elif user_type == 'patient':
            phone = request.POST.get('phone')
            address = request.POST.get('address')
            age = request.POST.get('age')
            gender = request.POST.get('gender')

            if not (phone and address and age and gender):
                user.delete()
                return render(request, 'register.html', {
                    'error': 'Please fill all patient fields'
                })

            Patient.objects.create(
                user=user,
                phone=phone,
                address=address,
                age=age,
                gender=gender
            )

        login(request, user)
        return redirect('dashboard')

    return render(request, 'register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out successfully!")
    return redirect('user_login')


@login_required
def profile(request):
    user = request.user
    context = {
        'user': user,
        'patient': getattr(user, 'patient', None),
        'doctor': getattr(user, 'doctor', None),
    }

    return render(request, 'profile.html', context)



User = get_user_model()
@login_required
def edit_profile(request):
    user = request.user
    patient = getattr(user, 'patient', None)
    doctor = getattr(user, 'doctor', None)

    if request.method == 'POST':
        username = request.POST.get('username')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        image = request.FILES.get('image')

        if not username:
            messages.error(request, "Username cannot be empty")
            return redirect('edit_profile')

        if User.objects.exclude(id=user.id).filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect('edit_profile')

        user.username = username
        user.save()

        if patient:
            patient.phone = phone
            patient.address = address
            patient.save()

        if doctor:
            doctor.specialization = request.POST.get('specialization', doctor.specialization)
            if image:
                doctor.image = image

            doctor.save()

        print("FILES:", request.FILES)

        messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    return render(request, 'edit_profile.html', {
        'user': user,
        'patient': patient,
        'doctor': doctor,
    })