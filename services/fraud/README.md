# Service fraud (gRPC) — cours 3

Communication **synchrone fortement typee** entre services internes, en **gRPC**
(HTTP/2 + Protocol Buffers), par opposition au REST exposé à l'exterieur.

## Regenerer les stubs depuis le .proto
```bash
python -m grpc_tools.protoc -I . --python_out=. --grpc_python_out=. fraud.proto
```

## Lancer
```bash
pip install -r requirements.txt
python server.py            # serveur gRPC sur :50051
python client_demo.py       # demo d'appel
```

## Branchement avec trips
trips appelle fraud pendant la Saga quand `FRAUD_GRPC=1` (voir services/trips/grpc_fraud.py) :
un montant > 8000 est refuse, le vehicule est libere (compensation).
