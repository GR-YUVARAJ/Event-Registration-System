from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views

urlpatterns = [
    # auth
    path("auth/signup/", views.SignupView.as_view()),
    path("auth/login/", obtain_auth_token),  # POST username + password -> token
    # events
    path("events/", views.EventListView.as_view()),
    path("events/<int:pk>/", views.EventDetailView.as_view()),
    path("events/<int:pk>/register/", views.RegisterForEventView.as_view()),
    # my registrations
    path("registrations/", views.MyRegistrationsView.as_view()),
    path("registrations/<int:pk>/", views.RegistrationDetailView.as_view()),
]
