"""Point d'entree du service fraud : serveur gRPC (cours 3).

Le transport (gRPC) est ici ; la LOGIQUE est dans services/fraud_service.py.
"""
import grpc
from concurrent import futures
import fraud_pb2
import fraud_pb2_grpc
from services.fraud_service import evaluate


class FraudServicer(fraud_pb2_grpc.FraudServiceServicer):
    def Check(self, request, context):
        approved, reason, score = evaluate(request.amount_cents)
        return fraud_pb2.Verdict(approved=approved, reason=reason, score=score)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    fraud_pb2_grpc.add_FraudServiceServicer_to_server(FraudServicer(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("[fraud] serveur gRPC sur :50051", flush=True)
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
