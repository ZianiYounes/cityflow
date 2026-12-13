import grpc
from concurrent import futures
import fraud_pb2 
import fraud_pb2_grpc


class FraudServicer(fraud_pb2_grpc.FraudServiceServicer):
    def Check(self, request, context):
        score = min(1.0, request.amount_cents / 10000.0)
        approved = request.amount_cents <= 8000
        reason = "ok" if approved else "montant anormalement eleve"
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
