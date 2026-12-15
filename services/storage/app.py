"""Point d'entree du service storage (fichiers dans MinIO)."""
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from config import settings
from clients.object_storage_client import ensure_bucket
from routers.file_router import bp


def create_app():
    ensure_bucket()
    app = Flask(__name__)
    CORS(app)
    app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
    app.register_blueprint(bp)
    from observability import instrument
    instrument(app)

    @app.get("/health")
    def health():
        return jsonify(service="storage", status="ok", bucket=settings.BUCKET)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.PORT)
