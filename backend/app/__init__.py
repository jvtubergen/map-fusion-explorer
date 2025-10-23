from flask import Flask
from flask_cors import CORS
from .database import init_db

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')

    CORS(app)
    init_db(app)

    # Register blueprints
    from .routes import api
    app.register_blueprint(api, url_prefix='/api')

    return app

app = create_app()
