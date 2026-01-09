from flask import Flask
from flask_cors import CORS

def create_app():
    app = Flask(__name__)

    # 配置 CORS，允许所有源、方法、头部，并支持 cookie（可拓展）
    from flask_cors import CORS


    CORS(app,
         supports_credentials=True,
         origins=["http://localhost:5173"],
         allow_headers=["Content-Type"],
         methods=["GET", "POST", "OPTIONS"])

    # 注册 auth 蓝图（登录、注册相关）
    from .routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    @app.route('/')
    def index():
        return "人脸识别系统后端正在运行"

    from .routes.face import face_bp
    app.register_blueprint(face_bp)

    from .routes.emotion import emotion_bp
    app.register_blueprint(emotion_bp)

    return app
