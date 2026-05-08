from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Player

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        model = Player
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2']

class LoginForm(AuthenticationForm):
    pass
