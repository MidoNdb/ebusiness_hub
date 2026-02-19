import grpc
import time
from concurrent import futures
import identity_pb2
import identity_pb2_grpc

# Base de donnees simulee des citoyens enregistres
CITOYENS = {
    '2233445566': {'nom_complet': 'Ahmed Mohamed', 'actif': True},
    '9988776655': {'nom_complet': 'Fatima Ahmed', 'actif': True},
    '3344556677': {'nom_complet': 'Mohamed Brahim', 'actif': True},
    '4455667788': {'nom_complet': 'Mariem Cheikh', 'actif': True},
    '5566778899': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '6677889900': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '0099887766': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '8877665544': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '7766554433': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '6655443322': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},
    '6677889900': {'nom_complet': 'Abdallahi Ould Sidi', 'actif': True},

}


class IdentiteServicer(identity_pb2_grpc.IdentiteServiceServicer):

    def VerifierIdentite(self, request, context):
        nin = request.nin.strip()

        if not nin:
            return identity_pb2.VerificationResponse(
                est_valide=False,
                nom_complet='',
                message='NIN vide ou invalide.'
            )

        citoyen = CITOYENS.get(nin)

        if citoyen is None:
            return identity_pb2.VerificationResponse(
                est_valide=False,
                nom_complet='',
                message=f'NIN {nin} introuvable dans le registre national.'
            )

        if not citoyen['actif']:
            return identity_pb2.VerificationResponse(
                est_valide=False,
                nom_complet=citoyen['nom_complet'],
                message='Ce citoyen est marque comme inactif dans le registre.'
            )

        return identity_pb2.VerificationResponse(
            est_valide=True,
            nom_complet=citoyen['nom_complet'],
            message='Identite verifiee avec succes.'
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    identity_pb2_grpc.add_IdentiteServiceServicer_to_server(IdentiteServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print('Serveur gRPC demarre sur le port 50051')
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)
        print('Serveur arrete.')


if __name__ == '__main__':
    serve()
