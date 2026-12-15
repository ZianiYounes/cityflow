"""Point d'entree du service auth : cree l'app, branche le routeur, les metriques
et les sondes. La logique est dans services/, l'acces base dans repositories/."""
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import text
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from config import settings
from config.database import SessionLocal
from routers.auth_router import bp
from services.auth_service import seed_admin


def create_app():
    app = Flask(__name__)
    CORS(app)
    app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
    app.register_blueprint(bp)
    from observability import instrument
    instrument(app)

    @app.get("/health")
    def health():
        return jsonify(service="auth", status="ok")

    @app.get("/health/live")
    def live():
        return jsonify(status="alive")

    @app.get("/health/ready")
    def ready():
        try:
            with SessionLocal() as s:
                s.execute(text("SELECT 1"))
            return jsonify(status="ready")
        except Exception:
            return jsonify(status="not_ready"), 503

    return app


app = create_app()
seed_admin()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.PORT)
