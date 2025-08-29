from dataclasses import dataclass

@dataclass
class Quality:
    lighting_ok: bool
    distance_locked: bool
    exposure_locked: bool
    blur_ok: bool
    occlusion_ok: bool
    calibrated_screen: bool

@dataclass
class PupilMetrics:
    photopic_mm: float
    scotopic_mm: float
    anisocoria_mm: float
    latency_ms: float
    constrict_pct: float
    vmax_mm_s: float
    redilation_s: float
