from django import forms
from django.contrib.auth.models import User
from .models import Patient,CustomUser

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'email', 'password']


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['phone', 'address']



