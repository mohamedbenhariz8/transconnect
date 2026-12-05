from rest_framework import serializers
from .models import offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = offre
        fields = ('id', 'prix', 'delai_jours', 'statut', 'date_proposition', 'entreprise', 'expedition', 'vehicule', 'created_at', 'updated_at')
        read_only_fields = ('date_proposition', 'created_at', 'updated_at')
