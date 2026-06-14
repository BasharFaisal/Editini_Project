import cv2
import numpy as np
from PIL import Image
import tkinter.messagebox as messagebox

class ImageFilters:
    """فلاتر قائمة على OpenCV. تتلقى الـ GUI وتستدعي update_image_display."""
    def __init__(self, gui):
        self.gui = gui

    def get_filter_list(self):
        return [
            "تدرج رمادي", "ثنائي (أبيض وأسود)", "ضبابي",
            "حاد", "اللون المعكوس", "كشف الحواف (سوبل)",
            "كشف الحواف (لابلايسيان)", "كشف الحواف (كاني)",
            "مرشح متوسط", "مرشح وسيط", "تضخيم", "تآكل", "فتح", "غلق"
        ]

    def apply_filter(self, filter_type):
        img = self.gui.get_current_image()
        if img is None:
            messagebox.showwarning("تحذير", "افتح صورة أولاً")
            return

        try:
            cv_img = np.array(img.convert('RGB'))  # تحويل PIL -> OpenCV
            gray = cv2.cvtColor(cv_img, cv2.COLOR_RGB2GRAY)  # صورة رمادية جاهزة
            kernel = np.ones((5,5), np.uint8)  # مشتركة لبعض الفلاتر
            result = None

            if filter_type == "تدرج رمادي":
                result = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
            elif filter_type == "ثنائي (أبيض وأسود)":
                _, th = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
                result = cv2.cvtColor(th, cv2.COLOR_GRAY2RGB)
            elif filter_type == "ضبابي":
                result = cv2.GaussianBlur(cv_img, (15, 15), 0)
            elif filter_type == "حاد":
                result = cv2.filter2D(cv_img, -1, np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]]))
            elif filter_type == "اللون المعكوس":
                result = cv2.bitwise_not(cv_img)
            elif filter_type == "كشف الحواف (سوبل)":
                sx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=5)
                sy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=5)
                mag = cv2.normalize(np.sqrt(sx**2 + sy**2), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
                result = cv2.cvtColor(mag, cv2.COLOR_GRAY2RGB)
            elif filter_type == "كشف الحواف (لابلايسيان)":
                lap = cv2.Laplacian(gray, cv2.CV_64F)
                lap = cv2.normalize(lap, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
                result = cv2.cvtColor(lap, cv2.COLOR_GRAY2RGB)
            elif filter_type == "كشف الحواف (كاني)":
                edges = cv2.Canny(gray, 100, 200)
                result = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
            elif filter_type == "مرشح متوسط":
                result = cv2.blur(cv_img, (15, 15))
            elif filter_type == "مرشح وسيط":
                result = cv2.medianBlur(cv_img, 15)
            elif filter_type == "تضخيم":
                result = cv2.dilate(cv_img, kernel, iterations=1)
            elif filter_type == "تآكل":
                result = cv2.erode(cv_img, kernel, iterations=1)
            elif filter_type == "فتح":
                result = cv2.morphologyEx(cv_img, cv2.MORPH_OPEN, kernel)
            elif filter_type == "غلق":
                result = cv2.morphologyEx(cv_img, cv2.MORPH_CLOSE, kernel)
            else:
                return

            pil_result = Image.fromarray(result)
            self.gui.set_current_image(pil_result)
            self.gui.update_image_display(pil_result)
            self.gui.set_status(f"تم تطبيق الفلتر: {filter_type}")

        except Exception as e:
            messagebox.showerror("خطأ", f"خطأ في تطبيق الفلتر: {e}")
