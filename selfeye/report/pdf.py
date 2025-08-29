from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from datetime import datetime

from selfeye.metrics.datatypes import PupilMetrics, Quality

class ReportBuilder:
    def build(self, *, session_id: int, pupil: PupilMetrics, level: str, advice: str, quality: Quality) -> str:
        out_dir = Path.home() / '.selfeye' / 'exports'
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f'selfeye_report_{session_id}.pdf'
        c = canvas.Canvas(str(path), pagesize=A4)
        w, h = A4
        y = h - 20*mm
        c.setFont("Helvetica-Bold", 16)
        c.drawString(20*mm, y, "SelfEye Screening Report")
        y -= 10*mm
        c.setFont("Helvetica", 10)
        c.drawString(20*mm, y, f"Session: {session_id}  Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        y -= 8*mm
        c.drawString(20*mm, y, f"Triage: {level}")
        y -= 6*mm
        c.drawString(20*mm, y, f"Advice: {advice}")
        y -= 10*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(20*mm, y, "Pupillometry")
        y -= 6*mm
        c.setFont("Helvetica", 10)
        c.drawString(20*mm, y, f"Photopic: {pupil.photopic_mm:.2f} mm; Scotopic: {pupil.scotopic_mm:.2f} mm; Anisocoria: {pupil.anisocoria_mm:.2f} mm")
        y -= 6*mm
        c.drawString(20*mm, y, f"Latency: {pupil.latency_ms:.0f} ms; %Constriction: {pupil.constrict_pct*100:.0f}% ; Vmax: {pupil.vmax_mm_s:.2f} mm/s; Redilation: {pupil.redilation_s:.2f} s")
        y -= 10*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(20*mm, y, "Quality")
        y -= 6*mm
        c.setFont("Helvetica", 10)
        c.drawString(20*mm, y, f"Lighting OK: {quality.lighting_ok}; Distance Locked: {quality.distance_locked}; Exposure Locked: {quality.exposure_locked}; Blur OK: {quality.blur_ok}")
        y -= 20*mm
        c.setFont("Helvetica-Oblique", 8)
        c.drawString(20*mm, y, "Screening only. Not a diagnosis. If urgent symptoms present, seek emergency eye care.")
        c.showPage(); c.save()
        return str(path)
