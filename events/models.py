from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


# =========================
# EVENT CATEGORY
# =========================
class EventCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='fas fa-calendar')
    color = models.CharField(max_length=7, default='#4361ee')
    
    def __str__(self):
        return self.name


# =========================
# EVENT MODEL
# =========================
class Event(models.Model):
    STATUS_CHOICES = (
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    detailed_description = models.TextField(blank=True)

    category = models.ForeignKey(EventCategory, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')

    date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    location = models.CharField(max_length=200)
    venue = models.CharField(max_length=200, blank=True)

    # Images
    image = models.ImageField(upload_to='event_images/')
    banner_image = models.ImageField(upload_to='event_banners/', blank=True)

    # Creator
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_events')
    created_at = models.DateTimeField(auto_now_add=True)

    # 🔥 NEW FIELDS (REPORT)
    organized_by = models.CharField(max_length=200, blank=True)
    objective = models.TextField(blank=True, null=True)
    impact_analysis = models.TextField(blank=True, null=True)
    total_students = models.IntegerField(default=0)

    # Participation
    max_participants = models.IntegerField(default=100)
    current_participants = models.IntegerField(default=0)

    # Status flags
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    # Registration
    registration_deadline = models.DateTimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    # Extra details
    requirements = models.TextField(blank=True)
    takeaways = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=15, blank=True)

    def save(self, *args, **kwargs):
        # Auto slug
        if not self.slug:
            from django.utils.text import slugify
            from django.utils.crypto import get_random_string
            base_slug = slugify(self.title)
            self.slug = f"{base_slug}-{get_random_string(4)}"
        
        # Auto status update
        now = timezone.now()
        if self.date <= now:
            if self.end_date and now <= self.end_date:
                self.status = 'ongoing'
            elif self.end_date and now > self.end_date:
                self.status = 'completed'
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def is_upcoming(self):
        return self.date > timezone.now()

    @property
    def is_registration_open(self):
        if self.registration_deadline:
            return timezone.now() <= self.registration_deadline
        return self.is_upcoming

    @property
    def spots_left(self):
        return self.max_participants - self.current_participants

    @property
    def registration_percentage(self):
        if self.max_participants == 0:
            return 0
        return (self.current_participants / self.max_participants) * 100


# =========================
# EVENT REGISTRATION
# =========================
class EventRegistration(models.Model):
    STATUS_CHOICES = (
        ('registered', 'Registered'),
        ('waiting', 'Waiting List'),
        ('cancelled', 'Cancelled'),
        ('attended', 'Attended'),
    )
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='event_registrations')

    registered_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='registered')

    attended = models.BooleanField(default=False)
    check_in_time = models.DateTimeField(null=True, blank=True)

    feedback = models.TextField(blank=True)
    rating = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 6)])

    class Meta:
        unique_together = ['event', 'user']
        ordering = ['-registered_at']

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new and self.status == 'registered':
            self.event.current_participants = self.event.registrations.filter(
                status='registered'
            ).count()
            self.event.save()

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"


# =========================
# COMMENTS (FEEDBACK)
# =========================
class Comment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.user.username} on {self.event.title}"


# =========================
# BOOKMARK
# =========================
class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='bookmarked_by')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'event']

    def __str__(self):
        return f"{self.user.username} bookmarked {self.event.title}"


# =========================
# NOTIFICATIONS
# =========================
class Notification(models.Model):
    TYPE_CHOICES = (
        ('event_reminder', 'Event Reminder'),
        ('event_update', 'Event Update'),
        ('registration_confirmation', 'Registration Confirmation'),
        ('event_cancelled', 'Event Cancelled'),
        ('new_event', 'New Event'),
        ('system', 'System'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')

    title = models.CharField(max_length=200)
    message = models.TextField()

    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES)

    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    related_event = models.ForeignKey(Event, on_delete=models.SET_NULL, null=True, blank=True)
    link = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"


# =========================
# EVENT IMAGE (GALLERY)
# =========================
class EventImage(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='gallery_images'
    )
    image = models.ImageField(upload_to='event_gallery/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Gallery image for {self.event.title}"