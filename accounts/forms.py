
from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm
)
from django.core.exceptions import ValidationError

from .models import User


# Customer Registration
class CustomerRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Email already registered."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = User.Role.CUSTOMER

        if commit:
            user.save()

        return user


# Seller Registration
class SellerRegistrationForm(UserCreationForm):

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.SELLER

        if commit:
            user.save()

        return user


# Role-based Login
class RoleLoginForm(AuthenticationForm):

    role = forms.ChoiceField(
        choices=User._meta.get_field('role').choices,
        widget=forms.RadioSelect,
        required=True
    )

    def clean(self):
        cleaned_data = super().clean()

        selected_role = cleaned_data.get('role')

        if self.user_cache and selected_role:
            if self.user_cache.role != selected_role:
                raise ValidationError(
                    "Incorrect account type selected. "
                    "Please choose your correct role."
                )

        return cleaned_data


from .models import CustomerAddress


class CustomerAddressForm(forms.ModelForm):

    class Meta:
        model = CustomerAddress

        fields = [
            'full_name',
            'mobile_number',
            'house_number',
            'street',
            'landmark',
            'city',
            'state',
            'pincode',
            'is_default'
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name'
            }),

            'mobile_number': forms.TextInput(attrs={
                'placeholder': 'Enter mobile number'
            }),

            'house_number': forms.TextInput(attrs={
                'placeholder': 'House / Flat number'
            }),

            'street': forms.TextInput(attrs={
                'placeholder': 'Enter street name'
            }),

            'landmark': forms.TextInput(attrs={
                'placeholder': 'Nearby landmark'
            }),

            'city': forms.TextInput(attrs={
                'placeholder': 'Enter city'
            }),

            'state': forms.TextInput(attrs={
                'placeholder': 'Enter state'
            }),

            'pincode': forms.TextInput(attrs={
                'placeholder': 'Enter PIN code'
            })
        }
