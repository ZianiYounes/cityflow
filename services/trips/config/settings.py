import os
PORT = int(os.getenv("PORT", "8002"))
FLEET_URL = os.getenv("FLEET_URL", "http://localhost:8005")
PAYMENTS_URL = os.getenv("PAYMENTS_URL", "http://localhost:8003")
DEFAULT_PRICE_CENTS = int(os.getenv("DEFAULT_PRICE_CENTS", "250"))
