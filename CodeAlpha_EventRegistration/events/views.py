from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer, SignupSerializer


def api_root(request):
    """Friendly index so http://127.0.0.1:8000/ is not a 404."""
    return JsonResponse(
        {
            "name": "Event Registration API",
            "endpoints": {
                "POST /api/auth/signup/": "create account, returns token",
                "POST /api/auth/login/": "get token",
                "GET /api/events/": "list events",
                "GET /api/events/<id>/": "event details",
                "POST /api/events/<id>/register/": "register (auth required)",
                "GET /api/registrations/": "my registrations (auth required)",
                "DELETE /api/registrations/<id>/": "cancel registration (auth required)",
                "/admin/": "organizer admin panel",
            },
        }
    )


# ---------- authentication ----------
class SignupView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # 400 with error details if invalid
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"username": user.username, "token": token.key},
            status=status.HTTP_201_CREATED,
        )


# ---------- events (public) ----------
class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.AllowAny]


class EventDetailView(generics.RetrieveAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.AllowAny]


# ---------- registrations (login required) ----------
class RegisterForEventView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        # atomic + select_for_update stops two people grabbing the last spot at once
        with transaction.atomic():
            event = get_object_or_404(Event.objects.select_for_update(), pk=pk)

            if event.start_time <= timezone.now():
                return Response(
                    {"error": "This event has already started."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            reg = Registration.objects.filter(user=request.user, event=event).first()
            if reg and reg.status == Registration.Status.CONFIRMED:
                return Response(
                    {"error": "You are already registered for this event."},
                    status=status.HTTP_409_CONFLICT,
                )

            if event.spots_left <= 0:
                return Response(
                    {"error": "This event is full."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if reg:  # re-registering after an earlier cancellation
                reg.status = Registration.Status.CONFIRMED
                reg.cancelled_at = None
                reg.save()
            else:
                reg = Registration.objects.create(user=request.user, event=event)

        return Response(RegistrationSerializer(reg).data, status=status.HTTP_201_CREATED)


class MyRegistrationsView(generics.ListAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only the logged-in user's own registrations
        return Registration.objects.filter(user=self.request.user).select_related("event")


class RegistrationDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_registration(self, request, pk):
        # Filtering by user means other people's registrations return 404
        return get_object_or_404(
            Registration.objects.select_related("event"), pk=pk, user=request.user
        )

    def get(self, request, pk):
        reg = self.get_registration(request, pk)
        return Response(RegistrationSerializer(reg).data)

    def delete(self, request, pk):
        """Cancel the registration (status becomes 'cancelled')."""
        reg = self.get_registration(request, pk)
        if reg.status == Registration.Status.CANCELLED:
            return Response(
                {"error": "This registration is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reg.status = Registration.Status.CANCELLED
        reg.cancelled_at = timezone.now()
        reg.save()
        return Response(RegistrationSerializer(reg).data)
