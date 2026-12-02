from pathlib import Path
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Donor, BloodRequest, UserProfile

class DonorForm(forms.ModelForm):

    class Meta:
        model = Donor

        fields = [
            'name',
            'age',
            'gender',
            'blood_group',
            'phone',
            'location',
            'last_donation',
            'availability'
        ]

        widgets = {
            'last_donation': forms.DateInput(
                attrs={'type': 'date'}
            )
        }

class SignupForm(UserCreationForm):

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]


class BloodRequestForm(forms.ModelForm):

    class Meta:
        model = BloodRequest
        fields = [
            'blood_group',
            'units_required',
            'location',
            'urgency'
        ]

        widgets = {
            'blood_group': forms.Select(
                choices=[
                    ('A+', 'A+'), ('A-', 'A-'),
                    ('B+', 'B+'), ('B-', 'B-'),
                    ('O+', 'O+'), ('O-', 'O-'),
                    ('AB+', 'AB+'), ('AB-', 'AB-')
                ]
            ),
            'units_required': forms.NumberInput(attrs={'min': 1}),
            'location': forms.TextInput(attrs={'placeholder': 'Enter your city'}),
        }


class UserProfileForm(forms.ModelForm):

    class Meta:
        model = UserProfile
        fields = ['profile_image', 'phone', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact number'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Tell us a bit about yourself...'
            }),
            'profile_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'profile-image-input'
            }),
        }

    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image and hasattr(image, 'size'):
            # Maximum 5MB
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Profile picture size must not exceed 5 MB.")
            allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp']
            ext = Path(image.name).suffix.lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError("Only JPG, JPEG, PNG, and WEBP image files are allowed.")
        return image


class UserUpdateForm(forms.ModelForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

