from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from OffresApp.serializers import OffreSerializer
from .models import expedition
from .serializers import ExpeditionsSerializer


class ExpeditionList(APIView):
    def get(self, request):
        expeditions = expedition.objects.filter(statut='publiee')
        serializer = ExpeditionsSerializer(expeditions, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ExpeditionsSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ExpeditionDetail(APIView):
    def get_object(self, pk):
        return get_object_or_404(expedition, pk=pk, statut='publiee')

    def get(self, request, pk):
        exp = self.get_object(pk)
        serializer = ExpeditionsSerializer(exp)
        return Response(serializer.data)

    def put(self, request, pk):
        exp = self.get_object(pk)
        serializer = ExpeditionsSerializer(exp, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        exp = self.get_object(pk)
        serializer = ExpeditionsSerializer(exp, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        exp = self.get_object(pk)
        exp.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ExpeditionsViewSet(viewsets.ModelViewSet):
    queryset = expedition.objects.filter(statut='publiee')
    serializer_class = ExpeditionsSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ('ville_depart', 'ville_arrivee', 'entreprise')
    search_fields = ('reference', 'description')
    ordering_fields = ('poids_kg', 'date_souhaitee', 'created_at')

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        exp = self.get_object()
        serializer = OffreSerializer(exp.offres.all(), many=True)
        return Response(serializer.data)
