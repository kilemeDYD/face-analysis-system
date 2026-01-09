# backend/run.py 或 app/__init__.py
from flask import Flask
from app.extensions import db
# … 其它 imports …

def create_app():
    app = Flask(__name__)
    # … 你的 config …

    db.init_app(app)
    # … register blueprints …

    return app
