from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Booking
from .serializers import BookingSerializer
from services.models import Service

class BookingViewSet(viewsets.ModelViewSet):

    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == 'customer':
            return Booking.objects.filter(customer=user)

        if user.role == 'provider':
            return Booking.objects.filter(provider=user.profile)

        return Booking.objects.none()

    def perform_create(self, serializer):
        service_id = self.request.data.get('service')
        service = Service.objects.get(id=service_id)

        serializer.save(
            customer=self.request.user,
            provider=service.provider,
            status='pending'
        )

    # Provider actions 👇

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        booking = self.get_object()
        booking.status = 'confirmed'
        booking.save()
        return Response({"message": "Booking accepted"})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        booking.status = 'cancelled'
        booking.save()
        return Response({"message": "Booking cancelled"})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        booking = self.get_object()
        booking.status = 'completed'
        booking.save()
        return Response({"message": "Service completed"})
