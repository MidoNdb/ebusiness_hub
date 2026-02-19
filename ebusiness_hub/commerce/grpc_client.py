import grpc
import time
from . import identity_pb2, identity_pb2_grpc

# GRPC_HOST = 'localhost:50051'
MAX_RETRIES = 3
RETRY_DELAY = 1  # secondes
import os
GRPC_HOST = os.environ.get('GRPC_HOST', 'localhost:50051')

def verifier_identite(nin: str) -> dict:
    """
    Appelle le service central d'identite via gRPC.
    Strategie de retry : 3 tentatives avec delai exponentiel.
    Retourne un dict avec les cles : valide, nom_complet, message.
    """
    for attempt in range(MAX_RETRIES):
        try:
            channel = grpc.insecure_channel(GRPC_HOST)
            stub = identity_pb2_grpc.IdentiteServiceStub(channel)
            response = stub.VerifierIdentite(
                identity_pb2.VerificationRequest(nin=nin),
                timeout=3
            )
            return {
                'valide': response.est_valide,
                'nom_complet': response.nom_complet,
                'message': response.message,
            }
        except grpc.RpcError as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))
                continue
            return {
                'valide': False,
                'nom_complet': '',
                'message': f'Service d identite indisponible apres {MAX_RETRIES} tentatives.',
            }