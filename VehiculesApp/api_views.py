from rest_framework import viewsets
from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all().order_by('-created_at')
    serializer_class = VehiculeSerializer
    filterset_fields = ('type_vehicule', 'disponible', 'entreprise')
    search_fields = ('immatriculation',)
    ordering_fields = ('capacite_kg', 'created_at')
