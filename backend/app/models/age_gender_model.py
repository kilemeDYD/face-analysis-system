

from tensorflow.keras.models import load_model


MODEL_PATH = "E:/python lib/face-analysis-system/backend/app/models/age_gender_model.h5"

# 加载模型
age_gender_model = load_model(MODEL_PATH)
