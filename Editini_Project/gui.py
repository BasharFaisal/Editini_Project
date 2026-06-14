import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

# ملاحظة: هذا الملف مخصص للواجهة فقط.
# جميع عمليات الصورة والفلاتر والكاميرا والتحويلات الهندسية يجب أن تكون في ملفاتهم الخاصة
# (image_utils.py, filters.py, camera.py, geometry.py). هذه الواجهة تستدعيهم فقط.

class ImageEditorGUI:
    """واجهة محرر الصور - احترافي حديث مع شريط جانبي.

    متطلبات: image_utils.ImageUtils, filters.ImageFilters, camera.CameraSystem, geometry.GeometryOperations
    كل كلاس يجب أن يستقبل مرجع gui في المُنشئ ليتعامل مع الواجهة.
    """

    def __init__(self, root,
                 utils_module=None,
                 filters_module=None,
                 camera_module=None,
                 geometry_module=None,
                 camera_live_module=None):
        self.root = root
        self.root.title("Editini")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # روابط للأنظمة (سيتم تمريرها من main.py أو سيقوم gui باستيرادها)
        # نسمح بتمريرها لاختبارات أسهل. إذا كانت None، يتوقع أن يقوم main باستكمال الربط.
        self.utils = utils_module(self) if utils_module else None
        self.filters = filters_module(self) if filters_module else None
        self.camera = camera_module(self) if camera_module else None
        self.camera_live = None

        self.geometry = geometry_module(self) if geometry_module else None

        # حالة الصور
        self.original_image = None
        self.current_image = None
        self._display_photo = None  # PhotoImage المرجعي لمنع جمع القمامة

        # إعداد الثيم البسيط (ألوان هادئة، فاتح)
        self.bg_color = "#f7fbff"
        self.panel_bg = "#ffffff"
        self.accent = "#2b6fb3"  # أزرق فاتح

        self._build_ui()

    # ----------------- بناء الواجهة -----------------
    def _build_ui(self):
            self.root.configure(bg=self.bg_color)
            
            self.container = tk.Frame(self.root, bg=self.bg_color)
            self.container.pack(fill=tk.BOTH, expand=True)
        
            # ----- Sidebar مع Scrollbar -----
            sidebar_frame = tk.Frame(self.container, bg=self.panel_bg, bd=1, relief=tk.FLAT)
            sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(12,8), pady=12)
        
            self.sidebar_canvas = tk.Canvas(sidebar_frame, bg=self.panel_bg, width=220)
            self.sidebar_canvas.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        
            scrollbar = tk.Scrollbar(sidebar_frame, orient=tk.VERTICAL, command=self.sidebar_canvas.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
            self.sidebar_canvas.configure(yscrollcommand=scrollbar.set)
            self.sidebar_canvas.bind(
                "<Configure>",
                lambda e: self.sidebar_canvas.configure(scrollregion=self.sidebar_canvas.bbox("all"))
            )
        
            self.sidebar = tk.Frame(self.sidebar_canvas, bg=self.panel_bg)
            self.sidebar_canvas.create_window((0,0), window=self.sidebar, anchor="nw")
        
            # ----- Main Area -----
            self.main_area = tk.Frame(self.container, bg=self.bg_color)
            self.main_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,12), pady=12)
        
            self.status_bar = tk.Label(self.root, text="جاهز", anchor=tk.W, bg=self.panel_bg, fg="#333333")
            self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
            self._build_sidebar()
            self._build_main_area()

    def _build_sidebar(self):
        # عنوان
        title = tk.Label(self.sidebar, text="Editini", font=("Helvetica", 16, "bold"), bg=self.panel_bg, fg=self.accent)
        title.pack(pady=(12, 6))

        # أزرار رئيسية (فتح - حفظ)
        btn_frame = tk.Frame(self.sidebar, bg=self.panel_bg)
        btn_frame.pack(fill=tk.X, padx=12, pady=6)

        open_btn = ttk.Button(btn_frame, text="📁 فتح صورة", command=self._on_open_image)
        open_btn.pack(fill=tk.X, pady=4)

        save_btn = ttk.Button(btn_frame, text="💾 حفظ الصورة", command=self._on_save_image)
        save_btn.pack(fill=tk.X, pady=4)
        reset_btn = ttk.Button(
            self.sidebar,
            text="🔄 الصورة الاصلية",
            command=lambda: self.utils.reset_image() if self.utils else None
        )
        reset_btn.pack(fill=tk.X, pady=4)

        # فصل
        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)

        # الكاميرا
        cam_frame = tk.Frame(self.sidebar, bg=self.panel_bg)
        cam_frame.pack(fill=tk.X, padx=12, pady=6)
        cam_label = tk.Label(cam_frame, text="كاميرا", bg=self.panel_bg)
        cam_label.pack(anchor=tk.W)

        cam_start = ttk.Button(cam_frame, text="▶ تشغيل الكاميرا", command=self._on_start_camera)
        cam_start.pack(fill=tk.X, pady=4)
        cam_stop = ttk.Button(cam_frame, text="■ إيقاف الكاميرا", command=self._on_stop_camera)
        cam_stop.pack(fill=tk.X, pady=4)
        cam_capture = ttk.Button(cam_frame, text="📸 التقاط صورة", command=self._on_capture_camera)
        cam_capture.pack(fill=tk.X, pady=4)

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)
        detect_btn = ttk.Button(
            self.sidebar,
            text="👁️ اكتشاف الوجه",
            command=lambda: self.detection.detect_faces_and_eyes() if hasattr(self, 'detection') else None
        )
        detect_btn.pack(fill=tk.X, pady=4)
        
        live_btn = ttk.Button(
        self.sidebar, 
        text="📹 Live Face Detection", 
        command=lambda: self.camera_live.start_live_detection() if self.camera else None
        )
        live_btn.pack(fill="x", pady=5)

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)

        # الفلاتر
        filt_label = tk.Label(self.sidebar, text="فلاتر", bg=self.panel_bg)
        filt_label.pack(anchor=tk.W, padx=12)

        self.filter_var = tk.StringVar()
        self.filter_combo = ttk.Combobox(self.sidebar, textvariable=self.filter_var, state="readonly")
        # سيتم تعيين القيم إن وُجدت وحدة الفلاتر
        self.filter_combo.pack(fill=tk.X, padx=12, pady=6)
        apply_filter_btn = ttk.Button(self.sidebar, text="تطبيق الفلتر", command=self._on_apply_filter)
        apply_filter_btn.pack(fill=tk.X, padx=12)

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)

        # السطوع (يتحكم به image_utils)
        bright_label = tk.Label(self.sidebar, text="سطوع", bg=self.panel_bg)
        bright_label.pack(anchor=tk.W, padx=12)

        self.brightness_var = tk.DoubleVar(value=1.0)
        self.brightness_scale = ttk.Scale(self.sidebar, from_=0.1, to=3.0, variable=self.brightness_var, command=self._on_brightness_change)
        self.brightness_scale.pack(fill=tk.X, padx=12, pady=6)

        self.brightness_value_label = tk.Label(self.sidebar, text="1.0", bg=self.panel_bg)
        self.brightness_value_label.pack(anchor=tk.E, padx=12)

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)

        # أدوات هندسية (روتيت - قلب - تغيير حجم)
        geo_label = tk.Label(self.sidebar, text="تحويلات هندسية", bg=self.panel_bg)
        geo_label.pack(anchor=tk.W, padx=12)

        geo_frame = tk.Frame(self.sidebar, bg=self.panel_bg)
        geo_frame.pack(fill=tk.X, padx=12, pady=6)

        ttk.Button(geo_frame, text="🔄 90°", command=lambda: self._on_rotate(90)).pack(fill=tk.X, pady=3)
        ttk.Button(geo_frame, text="🔄 -90°", command=lambda: self._on_rotate(-90)).pack(fill=tk.X, pady=3)
        ttk.Button(geo_frame, text="↔️ قلب أفقي", command=self._on_flip_horizontal).pack(fill=tk.X, pady=3)
        ttk.Button(geo_frame, text="↕️ قلب عمودي", command=self._on_flip_vertical).pack(fill=tk.X, pady=3)
        ttk.Button(geo_frame, text="📐 تغيير الحجم", command=self._on_resize_dialog).pack(fill=tk.X, pady=6)

        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8, padx=8)
        crop_btn = ttk.Button(
            self.sidebar,
            text="✂️ قص",
            command=lambda: self.geometry.crop_with_mouse() if self.geometry else None
        )
        crop_btn.pack(fill=tk.X, pady=4)
        
                # --- أزرار النقل (Translation) --- 
        ttk.Label(self.sidebar, text="تحريك الصورة", background=self.panel_bg).pack(anchor=tk.W, padx=12, pady=(8,0))
        
        trans_frame = tk.Frame(self.sidebar, bg=self.panel_bg)
        trans_frame.pack(fill=tk.X, padx=12, pady=4)
        
        # الصف الأول
        ttk.Button(trans_frame, text="⬇️", command=lambda: self.geometry.translate(0, 50)).grid(row=0, column=0, padx=2, pady=2)
        ttk.Button(trans_frame, text="⬆️", command=lambda: self.geometry.translate(0, -50)).grid(row=0, column=1, padx=2, pady=2)
        
        # الصف الثاني
        ttk.Button(trans_frame, text="➡️", command=lambda: self.geometry.translate(50, 0)).grid(row=1, column=0, padx=2, pady=2)
        ttk.Button(trans_frame, text="⬅️", command=lambda: self.geometry.translate(-50, 0)).grid(row=1, column=1, padx=2, pady=2)

        
        # مساعدة وخيارات
        help_btn = ttk.Button(self.sidebar, text="❔ المساعدة", command=lambda: messagebox.showinfo("مساعدة", "Editini - محرر صور بسيط وحديث"))
        help_btn.pack(fill=tk.X, padx=12, pady=(6, 12))

    def _build_main_area(self):
        # منطقة العرض مع إطار أبيض
        self.display_frame = tk.Frame(self.main_area, bg=self.panel_bg, bd=1, relief=tk.SUNKEN)
        self.display_frame.pack(fill=tk.BOTH, expand=True)

        # قناتان: عرض الصورة (وسط) + لوحة مصغرات (أسفل)
        self.canvas = tk.Label(self.display_frame, text="اختر صورة لبدء التحرير", bg=self.panel_bg, fg="#888888", font=("Arial", 14))
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # شريط الحالة الخاص بالصورة
        self.info_label = tk.Label(self.main_area, text="لا توجد صورة", anchor=tk.W, bg=self.bg_color)
        self.info_label.pack(fill=tk.X, pady=(6, 0))

    # ----------------- أحداث التفاعل (تستدعي وحدات أخرى) -----------------
    def _on_open_image(self):
        if not self.utils:
            messagebox.showwarning("خطأ تكوين", "وحدة أدوات الصورة غير مُرتبطة.")
            return
        self.utils.open_image()
        # بعد فتح الصورة، نُظهر أدوات هندسية وفلاتر إن وُجدت
        self._refresh_after_image_load()

    def _on_save_image(self):
        if not self.utils:
            messagebox.showwarning("خطأ تكوين", "وحدة أدوات الصورة غير مُرتبطة.")
            return
        self.utils.save_image()

    def _on_start_camera(self):
        if not self.camera:
            messagebox.showwarning("خطأ تكوين", "وحدة الكاميرا غير مُرتبطة.")
            return
        self.camera.start_camera()
        self.set_status("كاميرا تعمل")

    def _on_stop_camera(self):
        if not self.camera:
            return
        self.camera.stop_camera()
        self.set_status("كاميرا متوقفة")

    def _on_capture_camera(self):
        if not self.camera:
            messagebox.showwarning("خطأ تكوين", "وحدة الكاميرا غير مُرتبطة.")
            return
        ok = self.camera.capture_image()
        if ok:
            self.set_status("تم التقاط الصورة")
            self._refresh_after_image_load()

    def _on_apply_filter(self):
        if not self.filters:
            messagebox.showwarning("خطأ تكوين", "وحدة الفلاتر غير مُرتبطة.")
            return
        filt = self.filter_var.get()
        if not filt:
            messagebox.showwarning("تحذير", "اختر فلترًا من القائمة أولاً")
            return
        self.filters.apply_filter(filt)
        self.set_status(f"تطبيق الفلتر: {filt}")

    def _on_brightness_change(self, _=None):
        # تُحدث قيمة اللابل وتستدعي وحدة أدوات الصور لتطبيق السطوع
        val = self.brightness_var.get()
        self.brightness_value_label.config(text=f"{val:.1f}")
        if self.utils:
            # نمرّر الحدث بنفس واجهة image_utils (التي تقبل event=None)
            self.utils.apply_brightness()
            self.set_status(f"سطوع {val:.1f}")

    # التحويلات الهندسية تستدعي وحدة geometry إن وُجدت
    def _on_rotate(self, angle):
        if not self.geometry:
            messagebox.showwarning("خطأ تكوين", "وحدة التحويلات الهندسية غير مُرتبطة.")
            return
        self.geometry.rotate(angle)
        self.set_status(f"تدوير {angle}°")

    def _on_flip_horizontal(self):
        if not self.geometry:
            messagebox.showwarning("خطأ تكوين", "وحدة التحويلات الهندسية غير مُرتبطة.")
            return
        self.geometry.flip_horizontal()
        self.set_status("عكس أفقي")

    def _on_flip_vertical(self):
        if not self.geometry:
            messagebox.showwarning("خطأ تكوين", "وحدة التحويلات الهندسية غير مُرتبطة.")
            return
        self.geometry.flip_vertical()
        self.set_status("عكس عمودي")

    def _on_resize_dialog(self):
        if not self.current_image:
            return
        resize_window = tk.Toplevel(self.root)
        resize_window.title("تغيير حجم الصورة")
        resize_window.geometry("320x170")
        resize_window.transient(self.root)

        tk.Label(resize_window, text="العرض: ").pack(pady=6)
        w_entry = tk.Entry(resize_window)
        w_entry.pack()
        w_entry.insert(0, str(self.current_image.size[0]))

        tk.Label(resize_window, text="الارتفاع: ").pack(pady=6)
        h_entry = tk.Entry(resize_window)
        h_entry.pack()
        h_entry.insert(0, str(self.current_image.size[1]))

        def apply_resize():
            try:
                w = int(w_entry.get())
                h = int(h_entry.get())
                if not self.geometry:
                    messagebox.showwarning("خطأ تكوين", "وحدة التحويلات الهندسية غير مُرتبطة.")
                    return
                self.geometry.resize(w, h)
                resize_window.destroy()
                self.set_status(f"تغيير الحجم {w}x{h}")
            except ValueError:
                messagebox.showerror("خطأ", "أدخل أرقامًا صحيحة.")

        ttk.Button(resize_window, text="تطبيق", command=apply_resize).pack(pady=10)

    # ----------------- تحديث العرض والحالة -----------------
    def update_image_display(self, image):
        """تعرض الصورة مقيّدة بالحجم مع الحفاظ على الصورة الأصلية في self.current_image.
        يستدعيه أي من وحدات المعالجة بعد تعيين current_image.
        """
        if image is None:
            self.canvas.config(image="", text="اختر صورة لبدء التحرير")
            self._display_photo = None
            self.info_label.config(text="لا توجد صورة")
            return

        # تحويل للصيغة المناسبة وعرض مقياس مناسب
        max_w, max_h = 920, 720
        w, h = image.size
        ratio = min(max_w / w, max_h / h, 1.0)
        new_size = (int(w * ratio), int(h * ratio))
        display_img = image.resize(new_size, Image.Resampling.LANCZOS)

        self._display_photo = ImageTk.PhotoImage(display_img)
        self.canvas.config(image=self._display_photo, text="")

        self.info_label.config(text=f"الحجم: {w}x{h} — العرض: {new_size[0]}x{new_size[1]}")

        # إظهار الشريط الجانبي أو تمكين عناصر بعد تحميل الصورة
        self._enable_sidebar_widgets(True)

    def set_current_image(self, image):
        self.current_image = image

    def get_current_image(self):
        return self.current_image

    def set_original_image(self, image):
        self.original_image = image

    def get_original_image(self):
        return self.original_image

    def get_brightness_var(self):
        return self.brightness_var

    def get_brightness_label(self):
        return self.brightness_value_label

    # مساعدة داخلية: تفعيل/تعطيل عناصر الشريط الجانبي
    def _enable_sidebar_widgets(self, enable: bool):
        state = "!disabled" if enable else "disabled"
        # combobox
        try:
            self.filter_combo.config(state="readonly" if enable else "disabled")
        except Exception:
            pass
        # أزرار يمكن توسعها لاحقاً

    def set_status(self, text: str):
        self.status_bar.config(text=text)

    def _refresh_after_image_load(self):
        # عند فتح/التقاط صورة يجب تحديث واجهة المستخدم
        if self.original_image:
            # تعيين current_image إن لم يكن موجود
            if not self.current_image:
                self.current_image = self.original_image.copy()
            # عرض الأصل
            self.update_image_display(self.current_image)

            # تحميل قائمة الفلاتر إن وُجدت وحدة الفلاتر
            if self.filters:
                try:
                    values = self.filters.get_filter_list()
                    self.filter_combo['values'] = values
                    if values:
                        self.filter_combo.set(values[0])
                except Exception:
                    pass

            # ضبط السطوع
            try:
                self.brightness_var.set(1.0)
                self.brightness_value_label.config(text="1.0")
            except Exception:
                pass

    # دالة مساعدة لتوصيل الوحدات بعد إنشاء GUI إذا لزم
    def attach_modules(self, utils_module=None, filters_module=None, camera_module=None,camera_live_module=None, geometry_module=None):
        if utils_module:
            self.utils = utils_module(self)
        if filters_module:
            self.filters = filters_module(self)
        if camera_module:
            self.camera = camera_module(self)
        if camera_live_module:
            self.camera_live = camera_live_module(self)
        if geometry_module:
            self.geometry = geometry_module(self)

        # قم بتحديث واجهة الفلاتر لو وُجدت
        if self.filters and hasattr(self.filters, 'get_filter_list'):
            try:
                self.filter_combo['values'] = self.filters.get_filter_list()
            except Exception:
                pass

# if __name__ == '__main__':
#     # حالة اختبار سريعة دون ربط الوحدات الحقيقية
#     root = tk.Tk()
#     app = ImageEditorGUI(root)
#     root.mainloop()
