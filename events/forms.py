from django import forms
from django.utils import timezone
from .models import Event, EventCategory, Comment, EventRegistration

class EventForm(forms.ModelForm):
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )
    end_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M'],
        required=False
    )
    registration_deadline = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M'],
        required=False
    )
    
    class Meta:
        model = Event
        fields = [
            'title', 'category', 'description', 
            'date', 'end_date', 'location', 'venue', 'image', 'banner_image',
            'max_participants', 'registration_deadline', 'price','organized_by',
            'objective','impact_analysis',
            
        ]
        widgets = {
    'description': forms.Textarea(attrs={'rows': 4}),
    
    # NEW
    'objective': forms.Textarea(attrs={'rows': 3}),
    'impact_analysis': forms.Textarea(attrs={'rows': 3}),
}
    
    def clean(self):
        cleaned_data = super().clean()
        date = cleaned_data.get('date')
        end_date = cleaned_data.get('end_date')
        registration_deadline = cleaned_data.get('registration_deadline')
        
        if date and date < timezone.now():
            raise forms.ValidationError("Event date cannot be in the past.")
        
        if end_date and end_date < date:
            raise forms.ValidationError("End date cannot be before start date.")
        
        if registration_deadline and registration_deadline > date:
            raise forms.ValidationError("Registration deadline cannot be after event start.")
        
        return cleaned_data

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Write your comment here...',
                'class': 'comment-textarea'
            })
        }

class EventRegistrationForm(forms.ModelForm):
    class Meta:
        model = EventRegistration
        fields = []  # No additional fields needed for basic registration

class EventSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search events...',
            'class': 'search-input'
        })
    )
    category = forms.ModelChoiceField(
        queryset=EventCategory.objects.all(),
        required=False,
        empty_label="All Categories"
    )
    date_range = forms.ChoiceField(
        choices=[
            ('all', 'All Dates'),
            ('today', 'Today'),
            ('week', 'This Week'),
            ('month', 'This Month'),
            ('upcoming', 'Upcoming'),
        ],
        required=False,
        initial='all'
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('date', 'Date (Nearest)'),
            ('-date', 'Date (Farthest)'),
            ('title', 'Title (A-Z)'),
            ('-title', 'Title (Z-A)'),
            ('popular', 'Most Popular'),
        ],
        required=False,
        initial='date'
    )