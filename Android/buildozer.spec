
[app]
title = WipeApp
package.name = wipeapp
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,exe
version = 0.1
orientation = portrait
requirements = python3,kivy,psutil
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.minapi = 21
android.api = 33
android.sdk = 33
android.entrypoint = org.kivy.android.PythonActivity
presplash.filename = 
icon.filename = 
garden_requirements = 
android.add_src = 
android.add_jars = 
android.add_libs_armeabi_v7a = 
android.add_libs_arm64_v8a = 
android.copy_libs = 1
android.archs = arm64-v8a,armeabi-v7a
fullscreen = 1

# ----------------- Include Vendor Tools -----------------
# Add all vendor tools and binaries you want to bundle inside APK
# Place your tools inside a 'vendor_tools' folder in your project
source.include_patterns = vendor_tools/*,sdelete64.exe,sdelete.exe

[buildozer]
log_level = 2
warn_on_root = 1
