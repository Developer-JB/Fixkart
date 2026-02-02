from rest_framework import serializers
from .models import Category, Service
from accounts.serializers import ProviderProfileSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ServiceSerializer(serializers.ModelSerializer):
    provider = ProviderProfileSerializer(read_only=True)

    class Meta:
        model = Service
        fields = '__all__'
