import cv2
from PIL import Image
import tkinter.messagebox as messagebox

class CameraSystem:
    """نظام الكاميرا باستخدام OpenCV. يعرض الإطارات عبر GUI عبر callback."""
    def __init__(self, gui):
        self.gui = gui
        self.cam = None
        self.active = False

    def start_camera(self):
        try:
            if self.active:
                return
            self.cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # محاولة استخدام DirectShow على ويندوز
            if not self.cam or not self.cam.isOpened():
                messagebox.showerror("خطأ", "لا يمكن الوصول إلى الكاميرا")
                return
            self.active = True
            self.gui.set_status("كاميرا تعمل")
            self._update_loop()
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل تشغيل الكاميرا: {e}")

    def stop_camera(self):
        if self.cam:
            try:
                self.cam.release()
            except Exception:
                pass
        self.active = False
        self.gui.set_status("الكاميرا متوقفة")

    def _update_loop(self):
        if not self.active or not self.cam:
            return
        ret, frame = self.cam.read()
        if ret:
            # تحويل BGR -> RGB -> PIL
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(frame)
            # نعرض الصورة المؤقتة (لن ننقلها للأصل حتى المستخدم يضغط التقاط)
            try:
                self.gui.update_image_display(pil)
            except Exception:
                pass
        # استدعاء تكراري عبر after
        if self.active:
            self.gui.root.after(30, self._update_loop)

    def capture_image(self):
        if not self.active or not self.cam:
            messagebox.showwarning("تحذير", "الكاميرا غير شغالة")
            return False
        ret, frame = self.cam.read()
        if not ret:
            messagebox.showerror("خطأ", "فشل التقاط الصورة")
            return False
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(frame)
        # نحفظها كالأصل ونوقف الكاميرا
        self.gui.set_original_image(pil)
        self.gui.set_current_image(pil.copy())
        self.gui.update_image_display(pil)
        self.stop_camera()
        self.gui.set_status("تم التقاط الصورة")
        messagebox.showinfo("تم", "تم التقاط الصورة بنجاح")
        return True




class CameraSystemLive:
    def __init__(self, gui=None):
        self.gui = gui
        # تحميل مصنفات الوجه والعين
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

    def start_live_detection(self):
        """فتح الكاميرا وكشف الوجه والعيون في الوقت الحقيقي."""
        cap = cv2.VideoCapture(0)  # 0 يعني الكاميرا الافتراضية

        if not cap.isOpened():
            print("❌ لا يمكن فتح الكاميرا")
            return

        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ فشل قراءة الكاميرا")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                roi_gray = gray[y:y + h, x:x + w]
                roi_color = frame[y:y + h, x:x + w]

                eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.3, 5)
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (255, 0, 0), 2)

            cv2.imshow("Face & Eye Detection - Live", frame)

            # اضغط q للخروج
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
