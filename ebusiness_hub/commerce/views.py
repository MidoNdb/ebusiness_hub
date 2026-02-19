from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import User, Entreprise, Licence, Document, Opportunite
from .serializers import *
from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import connection

from .models import User, Entreprise, Licence, Document, Opportunite, Evenement
from .serializers import (
    UserSerializer, RegisterSerializer, EntrepriseSerializer,
    LicenceSerializer, DocumentSerializer, OpportuniteSerializer,
    EvenementSerializer
)
from .grpc_client import verifier_identite


# ---------------------------------------------------------------------------
# Authentification
# ---------------------------------------------------------------------------

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {'detail': 'Identifiants invalides.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


# ---------------------------------------------------------------------------
# Healthcheck (requis pour Kubernetes liveness/readiness probes)
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def health_check(request):
    db_ok = True
    try:
        connection.ensure_connection()
    except Exception:
        db_ok = False

    payload = {
        'status': 'ok' if db_ok else 'degraded',
        'database': 'ok' if db_ok else 'error',
        'service': 'commerce',
    }
    http_status = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return Response(payload, status=http_status)


# ---------------------------------------------------------------------------
# Verification d'identite via gRPC
# ---------------------------------------------------------------------------

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verifier_nin(request):
    """
    Appelle le service d'identite central via gRPC pour valider un NIN.
    Corps attendu : { "nin": "..." }
    """
    nin = request.data.get('nin')
    if not nin:
        return Response({'detail': 'Le champ nin est requis.'}, status=status.HTTP_400_BAD_REQUEST)

    resultat = verifier_identite(nin)
    return Response(resultat)


# ---------------------------------------------------------------------------
# Entreprises
# ---------------------------------------------------------------------------

class EntrepriseViewSet(viewsets.ModelViewSet):
    serializer_class = EntrepriseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'AGENT':
            return Entreprise.objects.all()
        elif user.role == 'ENTREPRENEUR':
            return Entreprise.objects.filter(proprietaire=user)
        return Entreprise.objects.filter(statut='VALIDEE')

    def perform_create(self, serializer):
        serializer.save(proprietaire=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def valider(self, request, pk=None):
        entreprise = self.get_object()
        entreprise.statut = 'VALIDEE'
        entreprise.save()  # Le signal EDA publie l'evenement automatiquement
        return Response({'status': 'Entreprise validee'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def rejeter(self, request, pk=None):
        entreprise = self.get_object()
        entreprise.statut = 'REJETEE'
        entreprise.save()
        return Response({'status': 'Entreprise rejetee'})


# ---------------------------------------------------------------------------
# Opportunites
# ---------------------------------------------------------------------------

class OpportuniteViewSet(viewsets.ModelViewSet):
    serializer_class = OpportuniteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'INVESTISSEUR':
            return Opportunite.objects.filter(statut_offre='OUVERTE')
        if user.role == 'ENTREPRENEUR':
            return Opportunite.objects.filter(entreprise__proprietaire=user)
        return Opportunite.objects.all()


# ---------------------------------------------------------------------------
# Licences
# ---------------------------------------------------------------------------

class LicenceViewSet(viewsets.ModelViewSet):
    serializer_class = LicenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'AGENT':
            return Licence.objects.all()
        return Licence.objects.filter(entreprise__proprietaire=user)


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------

class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'AGENT':
            return Document.objects.all()
        return Document.objects.filter(entreprise__proprietaire=user)


# ---------------------------------------------------------------------------
# Evenements EDA (lecture seule pour les services abonnes)
# ---------------------------------------------------------------------------

class EvenementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Evenement.objects.all().order_by('-publie_le')
    serializer_class = EvenementSerializer
    permission_classes = [permissions.AllowAny]

    @action(detail=True, methods=['post'])
    def acquitter(self, request, pk=None):
        """Marquer un evenement comme traite par un service abonne."""
        evenement = self.get_object()
        evenement.est_traite = True
        evenement.save()
        return Response({'status': 'Evenement acquitte'})