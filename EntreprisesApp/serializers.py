from rest_framework import serializers
from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entreprise
        exclude = ('gerant',)
        read_only_fields = ('created_at', 'updated_at')
