import os
PORT = int(os.getenv("PORT", "8003"))
MAX_CENTS = int(os.getenv("PAYMENT_MAX_CENTS", "10000"))
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
