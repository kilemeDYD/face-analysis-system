# app/utils/history.py

import json
from functools import wraps
from flask import current_app, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.extensions import db
from app.models.history_model import History

def log_history(action_type):
    """
    自动在 history_records 里写一条记录。
    装饰在返回 JSON 的接口上，装饰器会：
      1. 验证 JWT（可改成 optional）
      2. 执行原视图函数，拿到返回值
      3. 从返回值里提取 .get_json()，序列化存到 result
      4. 插入 username + action_type + result
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # 1. 执行视图函数
            rv = fn(*args, **kwargs)

            # 2. 尝试解析 JSON 响应
            try:
                # 如果你给视图返回 (jsonify(..), status) 或 jsonify 本身
                if isinstance(rv, tuple):
                    resp = rv[0]
                else:
                    resp = rv
                data = resp.get_json()
            except Exception:
                data = None

            # 3. 验证 JWT 并取 identity
            username = None
            try:
                verify_jwt_in_request()
                username = get_jwt_identity()
            except Exception:
                # 可选的话改成 verify_jwt_in_request(optional=True)
                username = None

            # 4. 写记录
            try:
                record = History(
                    username    = username,
                    action_type = action_type,
                    result      = json.dumps(data or {}, ensure_ascii=False)
                )
                db.session.add(record)
                db.session.commit()
            except Exception as e:
                current_app.logger.error(f"[History] 自动写入失败: {e}")

            # 5. 返回原视图响应
            return rv
        return wrapper
    return decorator
