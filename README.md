# SelfEye – v0.1 MVP

A Python/Kivy mobile app that runs a **Pupillometry** screening with camera preview, computes light-reflex metrics, applies a simple **triage**, saves to **SQLite**, and generates a **PDF** report.

## Quick start (desktop)
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
> Use a webcam. In Pupillometry, click **Capture Trial** and briefly shine a light toward the eye between 1–2s after capture starts.

## Android build (Buildozer / python-for-android)
1. Install Buildozer on Linux (or WSL2). Ensure Android SDK/NDK via `buildozer android debug`.
2. OpenCV increases build time. Start with this MVP (pupillometry only). If OpenCV build is heavy, consider a prebuilt recipe.
3. Run:
```bash
buildozer android debug
```
APK is under `bin/`.

## Implemented
- App shell with Kivy Screens
- Calibration screen (MVP: simulated pass)
- **Pupillometry**: capture (OpenCV), simple pupil segmentation, metrics aggregation
- Triage engine (Green/Amber/Red for light-reflex subset)
- SQLite storage of session, quality, pupil metrics, triage
- PDF report

## Safety & scope
Screening only. Not diagnosis or prescriptions. Urgent symptoms → emergency care.
