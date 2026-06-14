import cv2
from PIL import Image
import numpy as np


class GeometryOperations:
    """التحويلات الهندسية الأساسية + القص بالفأرة"""
    def __init__(self, gui):
        self.gui = gui
        self.start_point = None
        self.end_point = None
        self.cropping = False

    # ------------- القص بالفأرة -------------
    def crop_with_mouse(self):
        if self.gui.get_current_image() is None:
            return

        # تحويل PIL -> OpenCV
        img = cv2.cvtColor(np.array(self.gui.get_current_image()), cv2.COLOR_RGB2BGR)
        clone = img.copy()
        window_name = "حدد المنطقة ثم اضغط ENTER"

        def mouse_crop(event, x, y, flags, param):
            nonlocal img
            if event == cv2.EVENT_LBUTTONDOWN:
                self.start_point = (x, y)
                self.cropping = True
            elif event == cv2.EVENT_MOUSEMOVE and self.cropping:
                img = clone.copy()
                cv2.rectangle(img, self.start_point, (x, y), (0, 255, 0), 2)
            elif event == cv2.EVENT_LBUTTONUP:
                self.end_point = (x, y)
                self.cropping = False
                cv2.rectangle(img, self.start_point, self.end_point, (0, 255, 0), 2)

        cv2.namedWindow(window_name)
        cv2.setMouseCallback(window_name, mouse_crop)

        while True:
            cv2.imshow(window_name, img)
            key = cv2.waitKey(1) & 0xFF
            if key == 13:  # Enter
                break
        cv2.destroyWindow(window_name)

        if self.start_point and self.end_point:
            x1, y1 = self.start_point
            x2, y2 = self.end_point
            roi = clone[y1:y2, x1:x2]
            # تحويل OpenCV -> PIL
            roi_pil = Image.fromarray(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
            self.gui.set_current_image(roi_pil)
            self.gui.update_image_display(roi_pil)

    # ----------- مثال لدوال هندسية موجودة سابقاً -----------
    def rotate(self, angle):
        img = self.gui.get_current_image()
        if img is None: return
        self.gui.set_current_image(img.rotate(angle, expand=True))
        self.gui.update_image_display(self.gui.get_current_image())

    def flip_horizontal(self):
        img = self.gui.get_current_image()
        if img is None: return
        self.gui.set_current_image(img.transpose(Image.FLIP_LEFT_RIGHT))
        self.gui.update_image_display(self.gui.get_current_image())

    def flip_vertical(self):
        img = self.gui.get_current_image()
        if img is None: return
        self.gui.set_current_image(img.transpose(Image.FLIP_TOP_BOTTOM))
        self.gui.update_image_display(self.gui.get_current_image())

    def resize(self, w, h):
        img = self.gui.get_current_image()
        if img is None: return
        self.gui.set_current_image(img.resize((w, h), Image.Resampling.LANCZOS))
        self.gui.update_image_display(self.gui.get_current_image())


    def translate(self, dx, dy):
        """نقل/إزاحة الصورة بمقدار dx, dy."""
        img = self.gui.get_current_image()
        if img is None:
            return
    
        # تحويل PIL -> OpenCV
        cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        rows, cols, _ = cv_img.shape
    
        # مصفوفة التحويل
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        shifted = cv2.warpAffine(cv_img, M, (cols, rows))
    
        # OpenCV -> PIL
        result = Image.fromarray(cv2.cvtColor(shifted, cv2.COLOR_BGR2RGB))
        self.gui.set_current_image(result)
        self.gui.update_image_display(result)
        