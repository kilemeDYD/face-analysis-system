# backend/run.py

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager  #  引入 JWT
from app.extensions import db
from app.routes import all_blueprints

jwt = JWTManager()  # 初始化实例

def create_app():
    app = Flask(__name__)


    app.config['JWT_SECRET_KEY'] = 'super-secret-key'
    app.config['JWT_TOKEN_LOCATION'] = ['headers']
    app.config['JWT_HEADER_NAME'] = 'Authorization'
    app.config['JWT_HEADER_TYPE'] = 'Bearer'

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost:3306/face_analysis'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key'

    db.init_app(app)
    jwt.init_app(app)  #  注册 JWT
    CORS(app)

    for bp in all_blueprints:
        app.register_blueprint(bp)

    return app


if __name__ == '__main__':
    app = create_app()
    app.config['PROPAGATE_EXCEPTIONS'] = True
    app.run(debug=True)
