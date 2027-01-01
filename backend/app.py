from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from config import Config
from schemas import AppError
from routes import register_routes


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": Config.FRONTEND_ORIGIN}})
    register_routes(app)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    @app.errorhandler(AppError)
    def app_error(error):
        return jsonify(error=error.message), error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        app.logger.exception(error)
        return jsonify(error="Internal server error"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5000, debug=Config.DEBUG)
