from rest_framework import viewsets
from .models import offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = offre.objects.all().order_by('-date_proposition')
    serializer_class = OffreSerializer
    filterset_fields = ('statut', 'expedition', 'entreprise', 'vehicule')
    ordering_fields = ('prix', 'delai_jours', 'date_proposition')
