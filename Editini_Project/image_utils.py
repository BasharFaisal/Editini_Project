from PIL import Image, ImageEnhance, ImageTk
import tkinter.messagebox as messagebox
from tkinter import filedialog

class ImageUtils:
    """فتح/حفظ/عرض/تعديل سطوع/إعادة الصورة الأصلية - مخصص للعمل مع GUI (ImageEditorGUI)."""

    def __init__(self, gui):
        self.gui = gui

    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("ملفات الصور", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if not file_path:
            return
        try:
            img = Image.open(file_path).convert("RGB")
            self.gui.set_original_image(img)
            self.gui.set_current_image(img.copy())
            self.gui.update_image_display(img)
            # ضبط السطوع إلى الافتراضي
            try:
                self.gui.get_brightness_var().set(1.0)
                self.gui.get_brightness_label().config(text="1.0")
            except Exception:
                pass
            self.gui.set_status("تم فتح الصورة")
        except Exception as e:
            messagebox.showerror("خطأ", f"لا يمكن فتح الصورة: {e}")

    def save_image(self):
        img = self.gui.get_current_image()
        if img is None:
            messagebox.showwarning("تحذير", "لا توجد صورة للحفظ")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("جميع الملفات", "*.*")]
        )
        if not path:
            return
        try:
            img.save(path)
            messagebox.showinfo("تم", "تم حفظ الصورة بنجاح")
            self.gui.set_status("تم حفظ الصورة")
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل حفظ الصورة: {e}")

    def apply_brightness(self, event=None):
        """يطبق السطوع على الصورة الأصلية ثم يعرضها (ولا يخسر الأصل)."""
        val = self.gui.get_brightness_var().get()
        try:
            self.gui.get_brightness_label().config(text=f"{val:.1f}")
        except Exception:
            pass

        original = self.gui.get_original_image()
        if original is None:
            return

        try:
            enhancer = ImageEnhance.Brightness(original)
            result = enhancer.enhance(val)
            self.gui.set_current_image(result)
            self.gui.update_image_display(result)
            self.gui.set_status(f"سطوع {val:.1f}")

        # current = self.gui.get_current_image()
        # if current is None:
        #      return

        # try:
        #     enhancer = ImageEnhance.Brightness(current)
        #     result = enhancer.enhance(val)
        #     self.gui.set_current_image(result)
        #     self.gui.update_image_display(result)
        #     self.gui.set_status(f"سطوع {val:.1f}")
        except Exception as e:
            messagebox.showerror("خطأ", f"خطأ تطبيق السطوع: {e}")

    def reset_image(self):
        """يعيد الصورة الأصلية كما كانت عند الفتح أول مرة."""
        orig = self.gui.get_original_image()
        if orig:
            self.gui.set_current_image(orig.copy())
            self.gui.update_image_display(orig)
            try:
                self.gui.get_brightness_var().set(1.0)
                self.gui.get_brightness_label().config(text="1.0")
            except Exception:
                pass
            self.gui.set_status("تم الاستعادة للصورة الأصلية")
