from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.extensions import db
from app.routes import (
    auth_bp,
    face_bp,
    emotion_bp,
    age_gender_bp,
    keypoints_bp,
    video_tracking_bp,
    history_bp,
    settings_bp,

)

jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config['JSON_AS_ASCII'] = False
    app.config['JWT_SECRET_KEY'] = 'super-secret-key'  # 可以换成你自己的密钥
    app.config['JWT_TOKEN_LOCATION'] = ['headers']
    app.config['JWT_HEADER_NAME'] = 'Authorization'
    app.config['JWT_HEADER_TYPE'] = 'Bearer'

    CORS(app)
    db.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(face_bp)
    app.register_blueprint(emotion_bp)
    app.register_blueprint(age_gender_bp)
    app.register_blueprint(keypoints_bp)
    app.register_blueprint(video_tracking_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(settings_bp)


    return app
