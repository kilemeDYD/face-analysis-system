# backend/app/routes/history.py

import os
import json
from flask import Blueprint, request, jsonify, current_app, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.history_model import History

history_bp = Blueprint('history', __name__, url_prefix='/api/history')


@history_bp.route('', methods=['GET'])
@jwt_required()
def list_history():
    """
    分页/搜索/排序获取当前用户的历史记录
    GET /api/history?page=1&size=10&search=&sort=timestamp&order=desc
    """
    user = get_jwt_identity()
    page   = request.args.get('page',  1,  type=int)
    size   = request.args.get('size', 10,  type=int)
    search = request.args.get('search', '', type=str)
    sort   = request.args.get('sort', 'timestamp', type=str)
    order  = request.args.get('order','desc',      type=str)

    # 只查询当前用户
    q = History.query.filter_by(username=user)

    # 搜索 filename
    if search:
        q = q.filter(History.filename.ilike(f"%{search}%"))

    # 安全排序白名单
    allowed_sorts = {
        'timestamp': History.timestamp,
        'action_type': History.action_type,
        'filename': History.filename
    }
    sort_col = allowed_sorts.get(sort, History.timestamp)
    q = q.order_by(sort_col.asc() if order == 'asc' else sort_col.desc())

    total = q.count()
    items = q.offset((page - 1) * size).limit(size).all()

    host = request.host_url.rstrip('/') + '/'
    data = [rec.to_dict(host) for rec in items]

    return jsonify({'items': data, 'total': total})


@history_bp.route('/<int:hid>', methods=['DELETE'])
@jwt_required()
def delete_history(hid):
    """
    删除指定历史记录及其上传图片
    DELETE /api/history/123
    """
    user = get_jwt_identity()
    rec = History.query.get_or_404(hid)

    # 权限校验
    if rec.username != user:
        return jsonify({'message': 'Permission denied'}), 403

    # 删除磁盘上的图片（如有）
    if rec.image_name:
        path = os.path.join(current_app.root_path, 'static', 'uploads', rec.image_name)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError as e:
                current_app.logger.warning(f"删除文件失败: {path} -> {e}")

    db.session.delete(rec)
    db.session.commit()
    return jsonify({'message': 'deleted'})


@history_bp.route('/<int:hid>/download', methods=['GET'])
@jwt_required()
def download_history(hid):
    """
    导出指定记录的 JSON 结果
    GET /api/history/123/download
    """
    user = get_jwt_identity()
    rec = History.query.get_or_404(hid)

    # 权限校验
    if rec.username != user:
        return jsonify({'message': 'Permission denied'}), 403

    payload = rec.to_dict(request.host_url.rstrip('/') + '/')
    json_str = json.dumps(payload, ensure_ascii=False, indent=2)

    # 以流的方式下载 JSON
    filename = rec.filename or f"history_{rec.id}"
    return Response(
        json_str,
        mimetype='application/json',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}_result.json"'
        }
    )
