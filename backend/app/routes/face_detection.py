

from flask import Blueprint, request, jsonify
from ..models import db, History

face_bp = Blueprint('face_detection', __name__)

@face_bp.route('/api/face/detect', methods=['POST'])
def detect_face():
    return jsonify({'success': True, 'message': ''})
