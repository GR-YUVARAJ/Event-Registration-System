from django.contrib import admin
from django.urls import include, path

from events.views import api_root

urlpatterns = [
    path("", api_root),                   # list of endpoints
    path("admin/", admin.site.urls),      # organizer admin panel
    path("api/", include("events.urls")),
]
