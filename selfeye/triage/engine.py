from typing import Tuple
from selfeye.metrics.datatypes import PupilMetrics, Quality

class TriageEngine:
    def from_metrics(self, *, pupil: PupilMetrics, quality: Quality) -> Tuple[str, str, str]:
        if pupil.anisocoria_mm >= 1.0:
            return ("RED", "Marked anisocoria — seek emergency eye care today.", "anisocoria >= 1mm")
        if pupil.latency_ms > 600 or pupil.constrict_pct < 0.15:
            return ("AMBER", "Abnormal light reflex metrics — please book an eye exam within 1–2 weeks.", "sluggish reflex")
        return ("GREEN", "Metrics are within expected screening ranges. Routine exam schedule; continue home care.", "normal")
