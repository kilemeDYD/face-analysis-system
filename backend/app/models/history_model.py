# backend/app/models/history_model.py

from datetime import datetime
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.sql import func
from app.extensions import db


class History(db.Model):
    __tablename__ = 'history_records'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), nullable=True, index=True)
    action_type = db.Column(db.String(50), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=True)
    image_name = db.Column(db.String(255), nullable=True)
    result = db.Column(JSON, nullable=False, default={})
    timestamp = db.Column(
        db.DateTime(timezone=True),
        server_default=func.now(),
        index=True
    )

    def to_dict(self, host: str = None) -> dict:
        """
        序列化记录为字典，方便前端展示或下载。
        如果提供了 host，会在返回值中拼接 image_url。
        """
        data = {
            'id':          self.id,
            'username':    self.username,
            'action_type': self.action_type,
            'filename':    self.filename,
            'result':      self.result,  # 已经是 Python dict
            'timestamp':   self.timestamp.isoformat() if self.timestamp else None,
        }

        if self.image_name and host:
            # 拼接出前端可访问的图片 URL
            data['image_url'] = f"{host}static/uploads/{self.image_name}"

        return data

    def __repr__(self):
        return (
            f"<History id={self.id} "
            f"user={self.username!r} "
            f"action_type={self.action_type!r} "
            f"timestamp={self.timestamp}>"
        )
