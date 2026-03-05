from flask import Flask, request
from src.config import Config
from src.routes.health import bp as health_bp
from src.routes.auth import bp as auth_bp
from src.routes.tasks import bp as tasks_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    
    @app.post("/hello")
    def hello_post():
        data = request.get_json(silent=True) or {}
        name = data.get("name", "world")
        return {"message": f"hello {name} (POST)"}

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)