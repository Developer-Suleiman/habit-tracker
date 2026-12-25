[app]
# Habit Flow - Android Build Configuration

title = Habit Flow
package.name = habitflow
package.domain = org.habitflow

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
source.include_patterns = assets/*,images/*,*.json
source.exclude_dirs = .venv,bin,build,.git,.qodo,__pycache__

version = 2.0.0
requirements = python3,kivy==2.3.1,pillow

# Android specific
orientation = portrait
fullscreen = 0

# Permissions (none required for basic functionality)
android.permissions = 

# Android API versions
android.minapi = 21
android.ndk_api = 21
android.sdk = 31
android.ndk = 25b

# Architecture (arm64-v8a for modern devices, armeabi-v7a for older)
android.archs = arm64-v8a,armeabi-v7a

# Presplash and icon
# presplash.filename = %(source.dir)s/data/presplash.png
# icon.filename = %(source.dir)s/data/icon.png

# App theme
android.presplash_color = #0a0a0f

# Accept SDK license automatically
android.accept_sdk_license = True

# Copy mode for build
android.copy_libs = 1

# Gradle settings
android.gradle_dependencies = 
android.enable_androidx = True

# Release build settings
android.release_artifact = apk

# Log level
log_level = 2

# Buildozer settings
warn_on_root = 1

[buildozer]
log_level = 2
warn_on_root = 1
