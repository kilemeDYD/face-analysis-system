from .auth import auth_bp
from .face import face_bp
from .emotion import emotion_bp
from .age_gender import age_gender_bp
from .history import history_bp
from .keypoints import keypoints_bp
from .video_tracking import video_tracking_bp
from .settings import settings_bp

all_blueprints = [
    auth_bp,
    face_bp,
    emotion_bp,
    age_gender_bp,
    history_bp,
    keypoints_bp,
    video_tracking_bp,
    settings_bp
]
