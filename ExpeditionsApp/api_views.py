from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from OffresApp.serializers import OffreSerializer
from .filters import ExpeditionFilter
from .models import expedition
from .serializers import ExpeditionsSerializer


class ExpeditionList(APIView):
    def get(self, request):
        expeditions = expedition.objects.all().order_by('-created_at')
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
        return get_object_or_404(expedition, pk=pk)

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
    queryset = expedition.objects.all().order_by('-created_at')
    serializer_class = ExpeditionsSerializer
    filterset_class = ExpeditionFilter
    search_fields = ('reference', 'description', 'ville_depart', 'ville_arrivee')
    ordering_fields = ('date_souhaitee', 'poids_kg', 'created_at')

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        exp = self.get_object()
        offres = exp.offres.order_by('prix', 'delai_jours')
        return Response(OffreSerializer(offres, many=True).data)
