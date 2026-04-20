from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils import timezone
from django.core.mail import send_mass_mail   # ✅ ADDED
from accounts.models import CustomUser        # ✅ ADDED
from .utils import generate_event_pdf

from .models import (
    Event,
    EventCategory,
    EventRegistration,
    Comment,
    Bookmark,
    Notification
)
from .forms import (
    EventForm,
    CommentForm,
    EventRegistrationForm,
    EventSearchForm
)
def contact(request):
    return render(request, 'events/contact.html')

def event_list(request):
    events = Event.objects.filter(is_active=True)
    form = EventSearchForm(request.GET)
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        date_range = form.cleaned_data.get('date_range')
        sort_by = form.cleaned_data.get('sort_by')
        
        if query:
            events = events.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(location__icontains=query)
            )
        
        if category:
            events = events.filter(category=category)
        
        if date_range:
            today = timezone.now().date()
            if date_range == 'today':
                events = events.filter(date__date=today)
            elif date_range == 'week':
                events = events.filter(
                    date__date__gte=today,
                    date__date__lte=today + timezone.timedelta(days=7)
                )
            elif date_range == 'month':
                events = events.filter(
                    date__month=today.month,
                    date__year=today.year
                )
            elif date_range == 'upcoming':
                events = events.filter(date__gte=timezone.now())
        
        if sort_by:
            if sort_by == 'popular':
                events = events.annotate(
                    reg_count=Count('registrations')
                ).order_by('-reg_count')
            else:
                events = events.order_by(sort_by)
    
    paginator = Paginator(events, 12)
    page = request.GET.get('page')
    events = paginator.get_page(page)
    
    categories = EventCategory.objects.all()
    featured_events = Event.objects.filter(
        is_featured=True,
        is_active=True
    )[:3]
    
    context = {
        'events': events,
        'categories': categories,
        'featured_events': featured_events,
        'form': form,
        'today': timezone.now(),
    }
    return render(request, 'events/event_list.html', context)


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_active=True)
    comments = event.comments.all()
    
    is_registered = False
    user_registration = None
    if request.user.is_authenticated:
        is_registered = EventRegistration.objects.filter(
            event=event,
            user=request.user,
            status__in=['registered', 'waiting']
        ).exists()
        user_registration = EventRegistration.objects.filter(
            event=event,
            user=request.user
        ).first()
    
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            event=event,
            user=request.user
        ).exists()
    
    related_events = Event.objects.filter(
        category=event.category,
        is_active=True
    ).exclude(id=event.id)[:3]
    
    comment_form = CommentForm()
    
    context = {
        'event': event,
        'comments': comments,
        'comment_form': comment_form,
        'is_registered': is_registered,
        'user_registration': user_registration,
        'is_bookmarked': is_bookmarked,
        'related_events': related_events,
        'now': timezone.now(),
    }
    return render(request, 'events/event_detail.html', context)


@login_required
def create_event(request):
    if request.user.role not in ['staff', 'admin']:
        messages.error(request, "You don't have permission to create events.")
        return redirect('event_list')
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            
            # =================================================
            # 🔔 EXISTING ADMIN IN-APP NOTIFICATION (UNCHANGED)
            # =================================================
            if request.user.role != 'admin':
                admin_users = CustomUser.objects.filter(role='admin')
                for admin in admin_users:
                    Notification.objects.create(
                        user=admin,
                        title="New Event Created",
                        message=f"{request.user.username} created a new event: {event.title}",
                        notification_type='new_event',
                        related_event=event
                    )
            
            # =================================================
            # 📧 NEW: EMAIL TO ALL USERS (STUDENT + STAFF + ADMIN)
            # =================================================
            users = CustomUser.objects.filter(
                is_active=True
            ).exclude(email__isnull=True).exclude(email='')

            email_list = list(users.values_list('email', flat=True))

            if email_list:
                subject = f"📢 New Event Added: {event.title}"
                message = f"""
Hello,

A new event has been added on CampusWay.

📌 Title: {event.title}
📅 Date: {event.date.strftime('%d %B %Y, %I:%M %p')}
📍 Location: {event.location}

📝 Description:
{event.description}

Visit CampusWay to view and register.

Regards,
CampusWay Team
"""
                send_mass_mail(
                    ((subject, message, None, email_list),),
                    fail_silently=True
                )
            
            messages.success(
                request,
                "✅ Event created successfully! Email notification sent to all users."
            )
            return redirect('event_detail', slug=event.slug)
    else:
        form = EventForm()
    
    context = {
        'form': form,
        'title': 'Create New Event'
    }
    return render(request, 'events/event_form.html', context)


@login_required
def edit_event(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    if not (request.user.role == 'admin' or event.created_by == request.user):
        messages.error(request, "You don't have permission to edit this event.")
        return redirect('event_detail', slug=slug)
    
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            event = form.save()
            
            registrations = event.registrations.filter(status='registered')
            for registration in registrations:
                Notification.objects.create(
                    user=registration.user,
                    title=f"Event Updated: {event.title}",
                    message="An event you registered for has been updated. Please check the event page for details.",
                    notification_type='event_update',
                    related_event=event
                )
            
            messages.success(request, 'Event updated successfully!')
            return redirect('event_detail', slug=event.slug)
    else:
        form = EventForm(instance=event)
    
    context = {
        'form': form,
        'title': 'Edit Event',
        'event': event
    }
    return render(request, 'events/event_form.html', context)


@login_required
def register_event(request, slug):
    event = get_object_or_404(Event, slug=slug, is_active=True)
    
    if not event.is_registration_open:
        messages.error(request, "Registration for this event is closed.")
        return redirect('event_detail', slug=slug)
    
    if EventRegistration.objects.filter(event=event, user=request.user).exists():
        messages.warning(request, "You are already registered for this event.")
        return redirect('event_detail', slug=slug)
    
    if event.current_participants >= event.max_participants:
        EventRegistration.objects.create(
            event=event,
            user=request.user,
            status='waiting'
        )
        messages.info(request, "Event is full. You have been added to the waiting list.")
    else:
        EventRegistration.objects.create(
            event=event,
            user=request.user,
            status='registered'
        )
        messages.success(request, "Successfully registered for the event!")
        
        Notification.objects.create(
            user=request.user,
            title="Registration Confirmed",
            message=f"You have successfully registered for {event.title}",
            notification_type='registration_confirmation',
            related_event=event
        )
    
    return redirect('event_detail', slug=slug)


@login_required
def cancel_registration(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    try:
        registration = EventRegistration.objects.get(
            event=event,
            user=request.user,
            status__in=['registered', 'waiting']
        )
        registration.status = 'cancelled'
        registration.save()
        messages.success(request, "Your registration has been cancelled.")
    except EventRegistration.DoesNotExist:
        messages.error(request, "You are not registered for this event.")
    
    return redirect('event_detail', slug=slug)


@login_required
def add_comment(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.event = event
            comment.user = request.user
            comment.is_approved = True   # ✅ FIX

            comment.save()
            messages.success(request, "Comment added successfully!")
    
    return redirect('event_detail', slug=slug)
@login_required
def toggle_bookmark(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    bookmark, created = Bookmark.objects.get_or_create(
        event=event,
        user=request.user
    )
    
    if not created:
        bookmark.delete()
        messages.info(request, "Removed from bookmarks.")
    else:
        messages.success(request, "Added to bookmarks!")
    
    return redirect('event_detail', slug=slug)


@login_required
def my_events(request):
    registrations = EventRegistration.objects.filter(
        user=request.user,
        status__in=['registered', 'waiting']
    ).select_related('event')
    
    upcoming = []
    past = []
    
    for registration in registrations:
        if registration.event.date > timezone.now():
            upcoming.append(registration)
        else:
            past.append(registration)
    
    context = {
        'upcoming_registrations': upcoming,
        'past_registrations': past,
    }
    return render(request, 'events/my_events.html', context)


def download_event_report(request, event_id):
    event = Event.objects.get(id=event_id)
    pdf = generate_event_pdf(event)

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{event.title}_report.pdf"'
    return response