from rest_framework import viewsets, permissions
from .models import Category, Service
from .serializers import CategorySerializer, ServiceSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import F
import math

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # Automatically assign the provider
        serializer.save(provider=self.request.user.profile)

    @action(detail=False, methods=['get'], url_path='nearby')
    def nearby_services(self, request):
        """
        Filter services near the given latitude & longitude
        """
        lat = float(request.query_params.get('lat', 0))
        lon = float(request.query_params.get('lon', 0))
        radius_km = float(request.query_params.get('radius', 5))  # default 5 km

        services = []
        for service in Service.objects.filter(is_active=True):
            prov = service.provider
            if prov.latitude and prov.longitude:
                # Haversine formula to calculate distance
                distance = self.haversine(lat, lon, float(prov.latitude), float(prov.longitude))
                if distance <= radius_km:
                    services.append(service)

        serializer = self.get_serializer(services, many=True)
        return Response(serializer.data)

    def haversine(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two points in km
        """
        R = 6371  # Earth radius in km
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(delta_lambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
