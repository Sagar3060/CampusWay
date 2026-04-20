from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.utils import timezone
from events.models import Event
from .forms import StudentRegistrationForm, StaffRegistrationForm, AdminRegistrationForm
from .models import CustomUser
from django.contrib.auth import logout
from django.shortcuts import redirect


def logout_view(request):
    logout(request)
    return redirect('login')


def home(request):
    upcoming_events = Event.objects.filter(
        is_active=True
    ).order_by('date')[:3]
    
    featured_events = Event.objects.filter(
        is_active=True
    )[:3]
    
    context = {
        'upcoming_events': upcoming_events,
        'featured_events': featured_events,
    }
    return render(request, 'home.html', context)


def register(request):
    return render(request, 'accounts/register.html')


def register_student(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'student'
            user.is_approved = True   # ✅ AUTO APPROVE STUDENT
            user.save()

            messages.success(
                request,
                '🎉 Registration Successful! Please log in to continue.'
            )
            return redirect('registration_success')
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register_student.html', {'form': form})


def register_staff(request):
    if request.method == 'POST':
        form = StaffRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'staff'
            user.is_approved = False  # 🚫 STAFF NEEDS ADMIN APPROVAL
            user.save()

            messages.success(
                request,
                '✅ Registration successful! Your account is pending admin approval.'
            )
            return redirect('registration_success')
    else:
        form = StaffRegistrationForm()

    return render(request, 'accounts/register_staff.html', {'form': form})


def register_admin(request):
    if request.method == 'POST':
        form = AdminRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'admin'
            user.is_approved = True   # ✅ AUTO APPROVE ADMIN
            user.is_staff = True
            user.is_superuser = True
            user.save()

            messages.success(
                request,
                '🎉 Registration Successful! Please log in to continue.'
            )
            return redirect('registration_success')
    else:
        form = AdminRegistrationForm()

    return render(request, 'accounts/register_admin.html', {'form': form})


def registration_success(request):
    return render(request, 'accounts/registration_success.html')


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:

                # 🚫 BLOCK UNAPPROVED STAFF LOGIN
                if user.role == 'staff' and not user.is_approved:
                    messages.error(
                        request,
                        '⏳ Your staff account is pending admin approval.'
                    )
                    return redirect('login')

                login(request, user)

                # Redirect based on user role (UNCHANGED)
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                elif user.role == 'staff':
                    return redirect('staff_dashboard')
                else:
                    return redirect('student_dashboard')
    else:
        form = AuthenticationForm()
    
    # Add form field classes
    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})
    
    return render(request, 'accounts/login.html', {'form': form})
