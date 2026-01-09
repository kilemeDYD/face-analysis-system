from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.user import User
from werkzeug.security import check_password_hash, generate_password_hash

settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')


@settings_bp.route('/get', methods=['GET'])
@jwt_required()
def get_user_settings():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    return jsonify({
        'success': True,
        'settings': {
            'nickname': user.username,
            'language': 'zh',
            'theme': 'light'
        }
    })


@settings_bp.route('/update', methods=['POST'])
@jwt_required()
def update_user_settings():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    data = request.json
    new_name = data.get('nickname')
    if new_name:
        user.username = new_name
        db.session.commit()
        return jsonify({'success': True, 'message': '昵称已更新'})
    return jsonify({'success': False, 'message': '未提供昵称'}), 400


@settings_bp.route('/change_password', methods=['POST'])
@jwt_required()
def change_password():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404

    data = request.get_json()
    old_password = data.get('old_password')
    new_password = data.get('new_password')

    if not check_password_hash(user.password_hash, old_password):
        return jsonify({'success': False, 'message': '旧密码错误'}), 400

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return jsonify({'success': True, 'message': '密码修改成功'})
