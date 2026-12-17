"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path
from django.urls import include
from django.contrib.auth.decorators import login_not_required
from django.views.generic import TemplateView
from EntreprisesApp.views import InscriptionView, ProfilView, ProfilUpdateView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView
from ExpeditionsApp.api_views import ExpeditionsViewSet
# from ExpeditionsApp.api_views import ExpeditionList, ExpeditionDetail
from VehiculesApp.api_views import VehiculeViewSet
from OffresApp.api_views import OffreViewSet
from EntreprisesApp.api_views import EntrepriseViewSet

router = DefaultRouter()
router.register(r'expeditions', ExpeditionsViewSet)
router.register(r'vehicules', VehiculeViewSet)
router.register(r'offres', OffreViewSet)
router.register(r'entreprises', EntrepriseViewSet)

urlpatterns = [
    # pages publiques (LoginRequiredMiddleware protege tout le reste)
    path('', login_not_required(TemplateView.as_view(template_name='home.html')), name='accueil'),
    path('inscription/', login_not_required(InscriptionView.as_view()), name='inscription'),
    path('admin/', admin.site.urls),
    # authentification : vues fournies par Django, directement a la racine :
    # /login/, /logout/, /password_change/, ...
    path('profil/', ProfilView.as_view(), name='profil'),
    path('profil/modifier/', ProfilUpdateView.as_view(), name='profil_modifier'),
    path('', include('django.contrib.auth.urls')),
    path('expedition/', include('ExpeditionsApp.urls')),
    path('entreprise/', include('EntreprisesApp.urls')),
    path('vehicule/', include('VehiculesApp.urls')),
    path('offre/', include('OffresApp.urls')),
    # path('api/expeditions/', ExpeditionList.as_view()),
    # path('api/expeditions/<int:pk>/', ExpeditionDetail.as_view()),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
]
