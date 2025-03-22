from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    referral_code = forms.CharField(max_length=20, required=False)
    wallet_consent = forms.BooleanField(
        required=True,
        label="I understand that a wallet will be created for me",
        help_text="A secure wallet will be created for you to store your NFTs and funds."
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2', 'referral_code', 'wallet_consent') 