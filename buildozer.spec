[app]
title = SelfEye
package.name = selfeye
package.domain = org.selfeye
source.dir = .
source.include_exts = py,kv,yaml,txt,md
version = 0.1
requirements = python3,kivy,pyyaml,reportlab,opencv
android.archs = armeabi-v7a, arm64-v8a
orientation = portrait
fullscreen = 0
android.permissions = CAMERA, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, VIBRATE

[buildozer]
log_level = 2
warn_on_root = 0
