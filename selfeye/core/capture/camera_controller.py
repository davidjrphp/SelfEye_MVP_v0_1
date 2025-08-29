import numpy as np
from kivy.graphics.texture import Texture
from kivy.uix.image import Image
from kivy.clock import Clock

try:
    import cv2
except Exception:  # pragma: no cover
    cv2 = None

class CameraWidget(Image):
    """Simple OpenCV-based preview for desktop; replace with Android provider later."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cap = None
        self._event = None
        self._last_rgba = None

    def start(self, index=0):
        global cv2
        if cv2 is None:
            raise RuntimeError("OpenCV not available. Install opencv-python.")
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError("Cannot open camera")
        self._event = Clock.schedule_interval(self._update, 1/30)

    def _update(self, dt):
        ret, frame = self.cap.read()
        if not ret:
            return
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
        self._last_rgba = frame  # store for analysis
        buf = frame.flatten()
        texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='rgba')
        texture.blit_buffer(buf, colorfmt='rgba', bufferfmt='ubyte')
        self.texture = texture

    def read_rgba(self):
        return None if self._last_rgba is None else self._last_rgba.copy()

    def stop(self):
        if self._event:
            self._event.cancel()
            self._event = None
        if self.cap is not None:
            self.cap.release()
            self.cap = None

class CameraController:
    def __init__(self, preview_parent):
        self.preview = CameraWidget()
        preview_parent.add_widget(self.preview)
        self.preview.start(0)

    def get_frame(self):
        arr = self.preview.read_rgba()
        if arr is None:
            return None
        return arr

    def stop(self):
        self.preview.stop()
