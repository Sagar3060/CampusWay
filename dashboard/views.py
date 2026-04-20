from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from events.models import Event, EventRegistration, Bookmark
from accounts.models import CustomUser
from django.db.models import Count, Q

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('student_dashboard')
    
    total_events = Event.objects.count()
    total_users = CustomUser.objects.count()
    total_registrations = EventRegistration.objects.count()
    
    context = {
        'total_events': total_events,
        'total_users': total_users,
        'total_registrations': total_registrations,
        'recent_events': Event.objects.order_by('-created_at')[:5],
        'pending_staff': CustomUser.objects.filter(role='staff', is_active=False),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)

@login_required
def staff_dashboard(request):
    if request.user.role != 'staff':
        return redirect('student_dashboard')
    
    my_events = Event.objects.filter(created_by=request.user)
    total_participants = sum(event.current_participants for event in my_events) if my_events else 0
    
    # Event counts by status
    upcoming_count = my_events.filter(date__gt=timezone.now()).count()
    ongoing_count = my_events.filter(
        Q(date__lte=timezone.now()) & 
        Q(end_date__gte=timezone.now()) |
        Q(end_date__isnull=True) & Q(date__gte=timezone.now().date())
    ).count()
    completed_count = my_events.filter(
        Q(end_date__lt=timezone.now()) | 
        Q(date__lt=timezone.now(), end_date__isnull=True)
    ).count()
    
    # Simple attendance rate calculation
    total_regs = EventRegistration.objects.filter(event__created_by=request.user).count()
    attended = EventRegistration.objects.filter(event__created_by=request.user, attended=True).count()
    attendance_rate = round((attended / total_regs * 100) if total_regs > 0 else 0)
    
    # Recent registrations
    recent_registrations = EventRegistration.objects.filter(
        event__created_by=request.user
    ).order_by('-registered_at')[:5]
    
    context = {
        'my_events': my_events,
        'total_events': my_events.count(),
        'total_participants': total_participants,
        'attendance_rate': attendance_rate,
        'upcoming_count': upcoming_count,
        'ongoing_count': ongoing_count,
        'completed_count': completed_count,
        'cancelled_count': my_events.filter(status='cancelled').count(),
        'recent_registrations': recent_registrations,
        'today_events': my_events.filter(date__date=timezone.now().date()).count(),
        'week_events': my_events.filter(
            date__date__gte=timezone.now().date(),
            date__date__lte=timezone.now().date() + timezone.timedelta(days=7)
        ).count(),
    }
    return render(request, 'dashboard/staff_dashboard.html', context)

@login_required
def student_dashboard(request):
    # Get user registrations
    user_registrations = EventRegistration.objects.filter(user=request.user)
    
    # Registered events
    registered_event_ids = user_registrations.values_list('event__id', flat=True)
    registered_events = Event.objects.filter(id__in=registered_event_ids)
    
    # Upcoming events (not registered yet)
    upcoming_events = Event.objects.filter(
        date__gte=timezone.now(),
        is_active=True
    ).exclude(
        id__in=registered_event_ids
    ).order_by('date')[:5]
    
    # Split registrations into upcoming and past
    upcoming_registrations = user_registrations.filter(
        event__date__gte=timezone.now()
    ).order_by('event__date')
    
    past_registrations = user_registrations.filter(
        event__date__lt=timezone.now()
    ).order_by('-event__date')
    
    # Bookmarked events
    bookmarked_events = Bookmark.objects.filter(user=request.user).count()
    
    # Attended events
    attended_events = user_registrations.filter(attended=True).count()
    
    # Certificates (placeholder)
    certificates = user_registrations.filter(attended=True).count()
    
    # Recommended events (simple logic)
    if registered_events.exists():
        # Get categories of registered events
        from events.models import EventCategory
        categories = registered_events.values_list('category', flat=True).distinct()
        recommended_events = Event.objects.filter(
            category__in=categories,
            date__gte=timezone.now(),
            is_active=True
        ).exclude(
            id__in=registered_event_ids
        ).order_by('?')[:3]
    else:
        recommended_events = Event.objects.filter(
            date__gte=timezone.now(),
            is_active=True
        ).order_by('?')[:3]
    
    context = {
        'total_registered': registered_events.count(),
        'attended_events': attended_events,
        'bookmarked_events': bookmarked_events,
        'certificates': certificates,
        'upcoming_events': upcoming_events,
        'registered_events': registered_events,
        'upcoming_registrations': upcoming_registrations,
        'past_registrations': past_registrations,
        'recommended_events': recommended_events,
    }
    return render(request, 'dashboard/student_dashboard.html', context)

def dashboard(request):
    user = request.user
    if user.is_authenticated:
        if user.role == 'admin':
            return redirect('admin_dashboard')
        elif user.role == 'staff':
            return redirect('staff_dashboard')
        else:
            return redirect('student_dashboard')
    return redirect('login')