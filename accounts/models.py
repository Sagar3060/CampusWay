from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('student', 'Student'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True)
    
    # ✅ NEW FIELD (DOES NOT BREAK ANYTHING)
    is_approved = models.BooleanField(default=False)

    # Student specific fields
    roll_no = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    year = models.IntegerField(blank=True, null=True)
    
    # Staff specific fields
    designation = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"
