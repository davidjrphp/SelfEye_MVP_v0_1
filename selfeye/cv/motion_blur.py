import numpy as np
try:
    import cv2
except Exception:
    cv2 = None

def laplacian_var(gray: np.ndarray) -> float:
    if cv2 is None:
        return 100.0
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())
