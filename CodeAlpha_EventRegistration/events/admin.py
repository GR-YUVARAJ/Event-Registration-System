from django.contrib import admin

from .models import Event, Registration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "start_time", "location", "capacity", "spots_left")
    search_fields = ("title", "location")
    list_filter = ("start_time",)
    readonly_fields = ("organizer",)

    def save_model(self, request, obj, form, change):
        if not change:  # new event: record who created it
            obj.organizer = request.user
        super().save_model(request, obj, form, change)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("user", "event", "status", "created_at")
    list_filter = ("status", "event")
    search_fields = ("user__username", "event__title")
