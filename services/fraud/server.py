# Service FRAUD -- serveur gRPC (Protocol Buffers)
# TODO -- a ecrire a la main :
#   - importer fraud_pb2 / fraud_pb2_grpc
#   - classe FraudServicer : Check(TxRequest) -> Verdict (approved si amount_cents <= seuil, score)
#   - demarrer un serveur grpc sur le port 50051
