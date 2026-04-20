from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from events.models import Event, EventCategory, EventRegistration, Bookmark
import random
from datetime import timedelta

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample data for testing'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample data...')
        
        # Create categories
        categories_data = [
            {'name': 'Workshop', 'icon': 'fas fa-tools', 'color': '#4361ee'},
            {'name': 'Seminar', 'icon': 'fas fa-chalkboard-teacher', 'color': '#7209b7'},
            {'name': 'Cultural', 'icon': 'fas fa-music', 'color': '#f72585'},
            {'name': 'Sports', 'icon': 'fas fa-running', 'color': '#4cc9f0'},
            {'name': 'Technical', 'icon': 'fas fa-laptop-code', 'color': '#f8961e'},
            {'name': 'Hackathon', 'icon': 'fas fa-code', 'color': '#38b000'},
            {'name': 'Conference', 'icon': 'fas fa-users', 'color': '#9d4edd'},
        ]
        
        categories = []
        for data in categories_data:
            category, created = EventCategory.objects.get_or_create(**data)
            categories.append(category)
        
        # Create events
        event_titles = [
            'Web Development Bootcamp',
            'AI & Machine Learning Workshop',
            'Annual Cultural Fest',
            'Inter-College Cricket Tournament',
            'Startup Pitch Competition',
            'Hackathon 2024',
            'Career Fair 2024',
            'Robotics Workshop',
            'Music Concert',
            'Dance Competition',
        ]
        
        for i, title in enumerate(event_titles):
            event = Event.objects.create(
                title=title,
                description=f'Join us for an amazing {title}!',
                detailed_description=f'This is a detailed description for {title}. Learn new skills, meet new people, and have fun!',
                category=random.choice(categories),
                date=timezone.now() + timedelta(days=random.randint(1, 30)),
                end_date=timezone.now() + timedelta(days=random.randint(2, 35)),
                location='Main Campus',
                venue=random.choice(['Auditorium', 'Sports Ground', 'CS Lab', 'Seminar Hall']),
                created_by=User.objects.filter(role='staff').first(),
                max_participants=random.randint(50, 200),
                registration_deadline=timezone.now() + timedelta(days=random.randint(1, 20)),
                price=0 if random.random() > 0.3 else random.randint(100, 1000),
                is_featured=random.random() > 0.7,
                requirements='Bring your laptop and enthusiasm!',
                takeaways='Certificate of Participation, Networking Opportunities',
                contact_email='events@campusway.edu',
                contact_phone='+91 9876543210',
            )
            
            # Add some registrations
            users = User.objects.filter(role='student')[:random.randint(10, 50)]
            for user in users:
                EventRegistration.objects.create(
                    event=event,
                    user=user,
                    attended=random.random() > 0.5 if event.date < timezone.now() else False,
                    rating=random.randint(1, 5) if random.random() > 0.7 else None,
                )
            
            # Update participant count
            event.current_participants = event.registrations.count()
            event.save()
        
        self.stdout.write(self.style.SUCCESS('Successfully created sample data!'))