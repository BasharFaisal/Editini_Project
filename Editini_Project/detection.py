import cv2
from PIL import Image
import numpy as np

class Detection:
    """كشف الوجوه والعيون باستخدام Haar Cascade"""
    def __init__(self, gui):
        self.gui = gui
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    def detect_faces_and_eyes(self):
        img = self.gui.get_current_image()
        if img is None:
            return

        # تحويل PIL -> OpenCV
        cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        # كشف الوجوه
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
        for (x, y, w, h) in faces:
            cv2.rectangle(cv_img, (x, y), (x + w, y + h), (255, 0, 0), 2)
            roi_gray = gray[y:y + h, x:x + w]
            roi_color = cv_img[y:y + h, x:x + w]
            # كشف العيون داخل الوجه
            eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.3, 5)
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (0, 255, 0), 1)

        # تحويل OpenCV -> PIL
        result = Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))
        self.gui.set_current_image(result)
        self.gui.update_image_display(result)
