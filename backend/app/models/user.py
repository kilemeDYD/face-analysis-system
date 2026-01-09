

from app.extensions import db



class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)  # 注意这里改成 256 或 512


    def __repr__(self):
        return f'<User {self.username}>'
