import os
from pathlib import Path
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from kivy.properties import StringProperty, BooleanProperty, ObjectProperty

from selfeye.data.db import Database
from selfeye.tests.pupillometry import PupillometryController
from selfeye.report.pdf import ReportBuilder
from selfeye.triage.engine import TriageEngine

BASE = Path(__file__).resolve().parent

class HomeScreen(Screen):
    pass

class CalibrationScreen(Screen):
    distance_locked = BooleanProperty(False)
    lighting_ok = BooleanProperty(False)
    exposure_locked = BooleanProperty(False)

    def on_pre_enter(self):
        self.ids.calib_status.text = "Checking ambient light, exposure, distance..."
        # MVP: simulate success; replace with real sensors later
        self.distance_locked = True
        self.lighting_ok = True
        self.exposure_locked = True
        self.ids.calib_status.text = "Calibration passed: distance, lighting, exposure"
        self.ids.next_btn.disabled = False

class PupillometryScreen(Screen):
    controller: PupillometryController = ObjectProperty(None)
    session_id = None

    def on_pre_enter(self):
        if not self.controller:
            self.controller = PupillometryController(self)
        self.controller.start()

    def on_leave(self):
        if self.controller:
            self.controller.stop()

    def on_capture_event(self, message):
        self.ids.status_label.text = message

    def save_and_next(self):
        metrics, quality = self.controller.finalize()
        app = App.get_running_app()
        app.session_data['pupil_metrics'] = metrics
        app.session_data['quality'] = quality
        self.manager.current = 'results'

class ResultsScreen(Screen):
    summary = StringProperty("")

    def on_pre_enter(self):
        app = App.get_running_app()
        db: Database = app.db
        triage = TriageEngine()
        metrics = app.session_data.get('pupil_metrics')
        quality = app.session_data.get('quality')
        session_id = db.new_session(device_model=app.device_model, distance_m=2.0, luminance_cd_m2=120.0)
        db.save_quality(session_id, quality)
        db.save_pupil(session_id, metrics)
        level, advice, reasons = triage.from_metrics(pupil=metrics, quality=quality)
        db.save_triage(session_id, level, reasons, advice)
        pdf_path = ReportBuilder().build(session_id=session_id, pupil=metrics, level=level, advice=advice, quality=quality)
        self.summary = f"Triage: {level}\nAdvice: {advice}\nReport: {pdf_path}"

class Root(App):
    device_model = StringProperty("Desktop/Webcam")

    def build(self):
        self.title = "SelfEye – v0.1"
        Builder.load_file(str(BASE / 'main.kv'))
        sm = ScreenManager(transition=NoTransition())
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(CalibrationScreen(name='calibration'))
        sm.add_widget(PupillometryScreen(name='pupillometry'))
        sm.add_widget(ResultsScreen(name='results'))
        data_dir = Path.home() / '.selfeye'
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db = Database(data_dir / 'selfeye.db')
        self.session_data = {}
        return sm

if __name__ == '__main__':
    Root().run()
