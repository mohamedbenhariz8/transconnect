from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from .models import expedition
from .serializers import ExpeditionsSerializer


class ExpeditionsViewSet(viewsets.ModelViewSet):
    queryset = expedition.objects.filter(statut='publiee')
    serializer_class = ExpeditionsSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ('ville_depart', 'ville_arrivee', 'entreprise')
    search_fields = ('reference', 'description')
    ordering_fields = ('poids_kg', 'date_souhaitee', 'created_at')
