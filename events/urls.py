from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('create/', views.create_event, name='create_event'),

    # ✅ STATIC URLs FIRST
    path('my-events/', views.my_events, name='my_events'),
    path('contact/', views.contact, name='contact'),

    # ✅ SLUG-BASED URLs LAST
    path('<slug:slug>/edit/', views.edit_event, name='edit_event'),
    path('<slug:slug>/register/', views.register_event, name='register_event'),
    path('<slug:slug>/cancel/', views.cancel_registration, name='cancel_registration'),
    path('<slug:slug>/comment/', views.add_comment, name='add_comment'),
    path('<slug:slug>/bookmark/', views.toggle_bookmark, name='toggle_bookmark'),
    path('<slug:slug>/', views.event_detail, name='event_detail'),
    path('download-report/<int:event_id>/', views.download_event_report, name='download_report'),
]
