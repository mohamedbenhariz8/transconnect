from rest_framework import serializers
from .models import expedition


class ExpeditionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = expedition
        fields = ('id', 'reference', 'ville_depart', 'ville_arrivee', 'poids_kg', 'date_souhaitee', 'description', 'statut', 'entreprise', 'created_at', 'updated_at')
        read_only_fields = ('reference', 'created_at', 'updated_at')
