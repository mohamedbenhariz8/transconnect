from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ('type_vehicule', 'disponible', 'entreprise')
    search_fields = ('immatriculation',)
    ordering_fields = ('capacite_kg', 'created_at')
