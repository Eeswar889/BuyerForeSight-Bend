from flask import Flask
from flasgger import Swagger

from .routes import users_bp


def create_app(user_data_file: str = "data/users.json") -> Flask:
    app = Flask(__name__)
    app.config["SWAGGER"] = {
        "title": "BuyerForeSight User Management API",
        "uiversion": 3,
    }
    app.config["USER_DATA_FILE"] = user_data_file
    Swagger(app)
    app.register_blueprint(users_bp)

    @app.get("/health")
    def health() -> tuple[dict[str, str], int]:
        """Health check endpoint.
        ---
        tags:
          - Health
        responses:
          200:
            description: Service is healthy
            schema:
              type: object
              properties:
                status:
                  type: string
                  example: ok
        """
        return {"status": "ok"}, 200

    return app
