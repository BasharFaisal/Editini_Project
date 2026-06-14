import tkinter as tk
from gui import ImageEditorGUI
from image_utils import ImageUtils
from filters import ImageFilters
from camera import CameraSystem
from camera import CameraSystemLive
from geometry import GeometryOperations
from detection import Detection  

def main():
    root = tk.Tk()
    app = ImageEditorGUI(root)  

    app.attach_modules(
        utils_module=ImageUtils,
        filters_module=ImageFilters,
        camera_module=CameraSystem,
        camera_live_module=CameraSystemLive,
        geometry_module=GeometryOperations
    )

    app.detection = Detection(app)  

   
    root.mainloop()

if __name__ == "__main__":
    main()
