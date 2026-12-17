from rest_framework import serializers
from config.serializer_mixins import ModelCleanMixin
from .models import Vehicule


class VehiculeSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = ('id', 'immatriculation', 'type_vehicule', 'capacite_kg', 'disponible', 'entreprise', 'created_at', 'updated_at')
        read_only_fields = ('created_at', 'updated_at')
