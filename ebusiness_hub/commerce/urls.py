from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EntrepriseViewSet, LicenceViewSet, DocumentViewSet, OpportuniteViewSet
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView, LoginView, MeView,
    EntrepriseViewSet, LicenceViewSet, DocumentViewSet,
    OpportuniteViewSet, EvenementViewSet,
    health_check, verifier_nin,
)

router = DefaultRouter()
router.register(r'entreprises', EntrepriseViewSet, basename='entreprise')
router.register(r'licences', LicenceViewSet, basename='licence')
router.register(r'documents', DocumentViewSet, basename='document')
router.register(r'opportunites', OpportuniteViewSet, basename='opportunite')
router.register(r'evenements', EvenementViewSet, basename='evenement')

urlpatterns = [
    # Auth
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', MeView.as_view(), name='me'),

    # Healthcheck
    path('health/', health_check, name='health'),

    # gRPC proxy
    path('identite/verifier/', verifier_nin, name='verifier_nin'),

    # Ressources
    path('', include(router.urls)),
]