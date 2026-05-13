from django.urls import path
from . import views
urlpatterns = [
    path('',views.index,name='index'),
    path('login/', views.user_login, name='user_login'),
    path('register/', views.register, name='register'),
    path('logout/',views.user_logout, name='user_logout'),

    path('dashboard/',views.dashboard, name='dashboard'),
    path('doctor_dashboard/',views.doctor_dashboard, name='doctor_dashboard'),
    path('update/<int:appointment_id>/<str:status>/',views.update_status,name='update_status'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
         
         
    
   

]
