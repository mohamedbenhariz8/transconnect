from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from .models import offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = offre.objects.all()
    serializer_class = OffreSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ('statut', 'expedition', 'entreprise', 'vehicule')
    ordering_fields = ('prix', 'delai_jours', 'date_proposition')
