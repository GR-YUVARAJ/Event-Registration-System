from django.conf import settings
from django.db import models


class Event(models.Model):
    """An event that users can register for."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200)
    start_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=50)
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="organized_events",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return self.title

    @property
    def spots_left(self):
        """Capacity minus confirmed registrations (cancelled ones free a spot)."""
        taken = self.registrations.filter(status=Registration.Status.CONFIRMED).count()
        return max(self.capacity - taken, 0)


class Registration(models.Model):
    """Links one user to one event. Cancelling keeps the row but changes status."""

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations"
    )
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="registrations"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # A user can only have one registration row per event
            models.UniqueConstraint(fields=["user", "event"], name="unique_user_event")
        ]

    def __str__(self):
        return f"{self.user} -> {self.event} ({self.status})"
