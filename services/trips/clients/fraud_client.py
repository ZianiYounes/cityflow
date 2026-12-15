"""Couche clients : controle anti-fraude en gRPC (cours 3), actif si FRAUD_GRPC=1."""
import os


def check_fraud(user_id, vehicle_id, amount_cents):
    if os.getenv("FRAUD_GRPC", "0") != "1":
        return True
    try:
        import grpc
        import fraud_pb2
        import fraud_pb2_grpc
        ch = grpc.insecure_channel(os.getenv("FRAUD_ADDR", "localhost:50051"))
        stub = fraud_pb2_grpc.FraudServiceStub(ch)
        v = stub.Check(fraud_pb2.TxRequest(
            user_id=int(user_id), vehicle_id=int(vehicle_id),
            amount_cents=int(amount_cents)), timeout=2)
        return bool(v.approved)
    except Exception as exc:
        print(f"[saga] fraud gRPC indisponible ({exc}), on approuve", flush=True)
        return True
