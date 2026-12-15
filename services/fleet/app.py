"""Point d'entree du service fleet (MongoDB + GraphQL)."""
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from config import settings
from config.database import ping
from routers.fleet_router import bp


def create_app():
    app = Flask(__name__)
    CORS(app)
    app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})
    app.register_blueprint(bp)
    from observability import instrument
    instrument(app)

    @app.get("/health")
    def health():
        return jsonify(service="fleet", status="ok")

    @app.get("/health/live")
    def live():
        return jsonify(status="alive")

    @app.get("/health/ready")
    def ready():
        try:
            ping()
            return jsonify(status="ready")
        except Exception:
            return jsonify(status="not_ready"), 503

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.PORT)
