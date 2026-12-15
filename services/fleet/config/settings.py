import os
PORT = int(os.getenv("PORT", "8005"))
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/cityflow")
