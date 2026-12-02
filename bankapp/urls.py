
from django.urls import include, path

from bankapp import admin
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('donor/', views.donor, name='donor'),
    path('availability/', views.availability, name='availability'),
    path('donor/edit/<int:donor_id>/', views.edit_donor, name='edit_donor'),
    path('donor/delete/<int:donor_id>/', views.delete_donor, name='delete_donor'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path(
    'session-demo/',
    views.session_cookie_demo,
    name='session_demo'
),
path(
    'clear-session/',
    views.clear_session_demo,
    name='clear_session'
),
    path('blood-request/', views.blood_request, name='blood_request'),
    path('donation-camps/', views.donation_camps, name='donation_camps'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/delete-image/', views.delete_profile_image, name='delete_profile_image'),
]
