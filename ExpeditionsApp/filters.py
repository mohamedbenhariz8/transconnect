import django_filters
from .models import expedition


class ExpeditionFilter(django_filters.FilterSet):
    date_souhaitee = django_filters.DateFromToRangeFilter(field_name='date_souhaitee')

    class Meta:
        model = expedition
        fields = ('statut', 'ville_depart', 'ville_arrivee', 'entreprise', 'date_souhaitee')
