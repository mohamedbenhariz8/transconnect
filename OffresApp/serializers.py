from rest_framework import serializers
from config.serializer_mixins import ModelCleanMixin
from .models import offre


class OffreSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = offre
        fields = ('id', 'prix', 'delai_jours', 'statut', 'date_proposition', 'entreprise', 'expedition', 'vehicule', 'created_at', 'updated_at')
        read_only_fields = ('statut', 'date_proposition', 'created_at', 'updated_at')
