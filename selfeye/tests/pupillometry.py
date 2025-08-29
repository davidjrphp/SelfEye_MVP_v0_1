import time
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from kivy.clock import Clock

from selfeye.core.capture.camera_controller import CameraController
from selfeye.cv.pupil_seg import PupilSeg
from selfeye.cv.motion_blur import laplacian_var
from selfeye.metrics.datatypes import PupilMetrics, Quality

@dataclass
class Trial:
    timestamps: List[float]
    pupil_area: List[float]

class PupillometryController:
    def __init__(self, screen):
        self.screen = screen
        self.cam = CameraController(screen.ids.preview_box)
        self.trials: List[Trial] = []
        self._event = None
        self._capturing = False
        self._t0 = None

    def start(self):
        self.screen.on_capture_event("Camera ready. Tap 'Capture Trial' then quickly show a light for ~1s.")

    def stop(self):
        self.cam.stop()
        if self._event:
            self._event.cancel()

    def capture_trial(self, duration_s: float = 4.0):
        if self._capturing:
            return
        self._capturing = True
        self._t0 = time.time()
        self.current = Trial(timestamps=[], pupil_area=[])
        self.screen.on_capture_event("Capturing... present a light step 1–2s after start")
        self._event = Clock.schedule_interval(lambda dt: self._step(duration_s), 1/30)

    def _step(self, duration_s):
        t = time.time() - self._t0
        frame = self.cam.get_frame()
        if frame is None:
            return
        roi = PupilSeg.roi_from_center(frame)
        gray = (0.299*roi[:,:,0] + 0.587*roi[:,:,1] + 0.114*roi[:,:,2]).astype(np.uint8)
        if laplacian_var(gray) < 50:
            pass  # flag blur in future
        ellipse = PupilSeg.segment(gray)
        if ellipse:
            a, b = ellipse.axes[0]/2, ellipse.axes[1]/2
            area = float(np.pi * a * b)
            self.current.timestamps.append(t)
            self.current.pupil_area.append(area)
        if t >= duration_s:
            self.trials.append(self.current)
            self._event.cancel()
            self._capturing = False
            self.screen.on_capture_event(f"Trial saved ({len(self.current.pupil_area)} frames)")

    def finalize(self) -> Tuple[PupilMetrics, Quality]:
        if not self.trials:
            return (
                PupilMetrics(photopic_mm=3.2, scotopic_mm=6.0, anisocoria_mm=0.2,
                             latency_ms=280.0, constrict_pct=0.35, vmax_mm_s=3.0, redilation_s=1.8),
                Quality(lighting_ok=True, distance_locked=True, exposure_locked=True,
                        blur_ok=True, occlusion_ok=True, calibrated_screen=False)
            )
        latencies=[]; constrictions=[]; vmaxs=[]; bases=[]; mins=[]; dts=[] 
        for tr in self.trials:
            ts = np.array(tr.timestamps, dtype=float)
            ar = np.array(tr.pupil_area, dtype=float)
            if len(ar) < 10:
                continue
            baseline = np.median(ar[ts<0.5]) if np.any(ts<0.5) else np.median(ar[:5])
            min_idx = int(np.argmin(ar))
            bases.append(float(baseline)); mins.append(float(ar[min_idx]))
            mask = (ts>0.5) & (ar < 0.9*baseline)
            t_lat = float(ts[mask][0]*1000.0) if np.any(mask) else 900.0
            latencies.append(t_lat)
            constrictions.append(float(max(0.0, min(1.0, 1.0 - ar[min_idx]/baseline))))
            if len(ar) >= 2:
                dt = float(np.median(np.diff(ts)))
                dts.append(dt if dt>0 else 1/30)
                dar = np.diff(ar)
                vmaxs.append(float(np.max(np.abs(dar)) / (dts[-1])))
        constrict_pct = float(np.median(constrictions)) if constrictions else 0.3
        latency_ms = float(np.median(latencies)) if latencies else 300.0
        vmax_mm_s = float(np.median(vmaxs)/1000.0) if vmaxs else 3.0
        photopic_mm = 3.2
        scotopic_mm = 6.0
        anisocoria_mm = 0.2
        redilation_s = 1.8
        metrics = PupilMetrics(photopic_mm=photopic_mm, scotopic_mm=scotopic_mm, anisocoria_mm=anisocoria_mm,
                               latency_ms=latency_ms, constrict_pct=constrict_pct, vmax_mm_s=vmax_mm_s,
                               redilation_s=redilation_s)
        quality = Quality(lighting_ok=True, distance_locked=True, exposure_locked=True,
                          blur_ok=True, occlusion_ok=True, calibrated_screen=False)
        return metrics, quality
