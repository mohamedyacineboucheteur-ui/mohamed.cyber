from pathlib import Path
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import pyautogui

# 1. إعداد كاشف اليد باستخدام النموذج الموجود في نفس مجلد السكربت
model_path = Path(__file__).resolve().parent / "hand_landmarker.task"
base_options = python.BaseOptions(model_asset_path=str(model_path))
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=2
)
detector = vision.HandLandmarker.create_from_options(options)

# أدوات الرسم الافتراضية من MediaPipe
mp_drawing = vision.drawing_utils
mp_hands = vision.HandLandmarksConnections
mp_drawing_styles = vision.drawing_styles

def draw_landmarks(image, detection_result):
    img_copy = np.copy(image)
    hand_landmarks_list = detection_result.hand_landmarks

    for hand_landmarks in hand_landmarks_list:
        # رسم النقاط والخطوط على اليد
        mp_drawing.draw_landmarks(
            img_copy,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )

        # التحكم في الصوت: مقارنة النقطة 8 (طرف السبابة) بالنقطة 6 (مفصل السبابة)
        index_tip_y = hand_landmarks[8].y
        index_pip_y = hand_landmarks[6].y

        if index_tip_y < index_pip_y:
            pyautogui.press('volumeup')

    return img_copy

def detect_hands(frame):
    # تحويل الصورة من BGR إلى RGB لكي يقبلها MediaPipe
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    # تنفيذ الكشف
    detection_result = detector.detect(mp_image)

    # رسم النقاط على نسخة من الصورة
    drawn_image = draw_landmarks(mp_image.numpy_view(), detection_result)

    # إرجاع الصورة إلى صيغة BGR لعرضها عبر OpenCV
    return cv2.cvtColor(drawn_image, cv2.COLOR_RGB2BGR)

# 2. تشغيل الكاميرا عبر DirectShow (CAP_DSHOW) لتفادي مشكلة MSMF في Windows
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("تعذر فتح الكاميرا.")
    raise SystemExit(1)

while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        continue

    annotated_frame = detect_hands(frame)
    cv2.imshow('Hand Tracking', annotated_frame)

    # اضغط ESC لإغلاق النافذة (رمز المفتاح 27)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
