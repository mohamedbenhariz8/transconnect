from datetime import date
from rest_framework import serializers
from config.serializer_mixins import ModelCleanMixin
from EntreprisesApp.models import Entreprise
from .models import expedition


class ExpeditionsSerializer(ModelCleanMixin, serializers.ModelSerializer):
    entreprise = serializers.PrimaryKeyRelatedField(queryset=Entreprise.objects.all())

    class Meta:
        model = expedition
        fields = ('id', 'reference', 'ville_depart', 'ville_arrivee', 'poids_kg', 'date_souhaitee', 'description', 'statut', 'entreprise', 'created_at', 'updated_at')
        read_only_fields = ('reference', 'created_at', 'updated_at')

    def validate_date_souhaitee(self, value):
        if value < date.today():
            raise serializers.ValidationError("la date souhaitee ne peut pas etre dans le passe")
        return value

    def validate(self, attrs):
        depart = attrs.get('ville_depart', self.instance.ville_depart if self.instance else '')
        arrivee = attrs.get('ville_arrivee', self.instance.ville_arrivee if self.instance else '')
        if depart.strip().lower() == arrivee.strip().lower():
            raise serializers.ValidationError({'ville_arrivee': "la ville d'arrivee doit etre differente de la ville de depart"})
        return super().validate(attrs)
