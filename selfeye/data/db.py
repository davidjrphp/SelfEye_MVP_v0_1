from pathlib import Path
import sqlite3

from selfeye.metrics.datatypes import Quality, PupilMetrics

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  device_model TEXT,
  distance_m REAL,
  luminance_cd_m2 REAL,
  notes TEXT
);
CREATE TABLE IF NOT EXISTS quality (
  session_id INTEGER,
  lighting_ok INTEGER, distance_locked INTEGER, exposure_locked INTEGER,
  blur_ok INTEGER, occlusion_ok INTEGER, calibrated_screen INTEGER
);
CREATE TABLE IF NOT EXISTS pupil (
  session_id INTEGER,
  photopic_mm REAL, scotopic_mm REAL, anisocoria_mm REAL,
  latency_ms REAL, constrict_pct REAL, vmax_mm_s REAL, redilation_s REAL
);
CREATE TABLE IF NOT EXISTS triage (
  session_id INTEGER, level TEXT, reasons_json TEXT, advice_md TEXT
);
"""

class Database:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path))
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def new_session(self, device_model: str, distance_m: float, luminance_cd_m2: float) -> int:
        cur = self.conn.cursor()
        cur.execute("INSERT INTO sessions(device_model, distance_m, luminance_cd_m2) VALUES (?,?,?)",
                    (device_model, distance_m, luminance_cd_m2))
        self.conn.commit()
        return int(cur.lastrowid)

    def save_quality(self, session_id: int, q: Quality):
        self.conn.execute(
            "INSERT INTO quality VALUES (?,?,?,?,?,?,?)",
            (session_id, int(q.lighting_ok), int(q.distance_locked), int(q.exposure_locked),
             int(q.blur_ok), int(q.occlusion_ok), int(q.calibrated_screen))
        ); self.conn.commit()

    def save_pupil(self, session_id: int, p: PupilMetrics):
        self.conn.execute(
            "INSERT INTO pupil VALUES (?,?,?,?,?,?,?,?)",
            (session_id, p.photopic_mm, p.scotopic_mm, p.anisocoria_mm, p.latency_ms, p.constrict_pct, p.vmax_mm_s, p.redilation_s)
        ); self.conn.commit()

    def save_triage(self, session_id: int, level: str, reasons: str, advice: str):
        self.conn.execute("INSERT INTO triage VALUES (?,?,?,?)", (session_id, level, reasons, advice)); self.conn.commit()
