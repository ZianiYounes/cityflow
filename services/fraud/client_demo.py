"""Demo : appelle le service fraud en gRPC (lancer server.py d'abord)."""
import grpc
import fraud_pb2
import fraud_pb2_grpc

ch = grpc.insecure_channel("localhost:50051")
stub = fraud_pb2_grpc.FraudServiceStub(ch)
for amt in (250, 9000):
    v = stub.Check(fraud_pb2.TxRequest(user_id=1, vehicle_id=42, amount_cents=amt))
    print(f"montant {amt} -> approuve={v.approved}, raison={v.reason}, score={round(v.score,2)}")
