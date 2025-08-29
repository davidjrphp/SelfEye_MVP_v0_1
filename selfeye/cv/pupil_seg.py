from dataclasses import dataclass
from typing import Optional, Tuple
import numpy as np

try:
    import cv2
except Exception:  # pragma: no cover
    cv2 = None

@dataclass
class PupilEllipse:
    center: Tuple[float, float]
    axes: Tuple[float, float]
    angle: float

class PupilSeg:
    @staticmethod
    def segment(gray: np.ndarray) -> Optional[PupilEllipse]:
        """Simple ellipse fit around darkest region; assumes eye ROI."""
        if cv2 is None:
            raise RuntimeError("OpenCV required for pupil segmentation")
        g = cv2.GaussianBlur(gray, (7,7), 1.5)
        thr = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 21, 5)
        thr = cv2.morphologyEx(thr, cv2.MORPH_OPEN, np.ones((3,3), np.uint8), iterations=2)
        contours, _ = cv2.findContours(thr, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None
        h, w = gray.shape[:2]
        cx, cy = w/2, h/2
        best = None; best_score = -1
        for c in contours:
            area = cv2.contourArea(c)
            if area < (w*h)*0.005:
                continue
            (x,y), (MA,ma), angle = cv2.fitEllipse(c)
            dist = ((x-cx)**2 + (y-cy)**2) ** 0.5
            score = area - 2*dist
            if score > best_score:
                best_score = score
                best = ((x,y),(MA,ma),angle)
        if best is None:
            return None
        (x,y),(MA,ma),angle = best
        return PupilEllipse(center=(x,y), axes=(MA,ma), angle=angle)

    @staticmethod
    def roi_from_center(frame_rgba: np.ndarray) -> np.ndarray:
        """MVP: center crop as eye ROI; replace with proper landmarks later."""
        h, w, _ = frame_rgba.shape
        x0 = int(w*0.3); x1 = int(w*0.7)
        y0 = int(h*0.3); y1 = int(h*0.7)
        return frame_rgba[y0:y1, x0:x1, :]
