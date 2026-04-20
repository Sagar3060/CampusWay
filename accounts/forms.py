from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class StudentRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'roll_no',
            'department',
            'year',
            'password1',
            'password2',
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'student'
        user.is_approved = True
        if commit:
            user.save()
        return user


class StaffRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'designation',
            'password1',
            'password2',
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'staff'          # ✅ FIX
        user.is_approved = False     # ✅ PENDING
        if commit:
            user.save()
        return user


class AdminRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'password1',
            'password2',
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'admin'
        user.is_approved = True
        user.is_staff = True
        user.is_superuser = True
        if commit:
            user.save()
        return user
