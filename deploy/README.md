# Habit Flow - Deployment Guide

## 🖥️ Windows Deployment

### Quick Build (Recommended)

```powershell
cd c:\Users\sulei\Desktop\kv-Habit-Tracker
.\.venv\Scripts\python.exe deploy\build_windows.py
```

### Manual Build with PyInstaller

```powershell
cd c:\Users\sulei\Desktop\kv-Habit-Tracker
.\.venv\Scripts\pyinstaller.exe --name=HabitFlow --onefile --windowed --add-data "habit.kv;." --collect-all=kivy main.py
```

### Output

- Executable: `dist/HabitFlow.exe`
- Portable - no installation required
- Works on any Windows 10/11 computer

---

## 📱 Android Deployment

### Prerequisites

1. Install Buildozer (Linux/WSL required):

```bash
pip install buildozer
```

2. Install Android SDK dependencies:

```bash
sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
```

### Build APK

```bash
cd /path/to/kv-Habit-Tracker
buildozer android debug
```

### Output

- APK: `bin/habitflow-0.1-debug.apk`
- Install on Android device via USB or file transfer

---

## 🍎 iOS Deployment (macOS required)

### Prerequisites

- macOS with Xcode installed
- Apple Developer Account ($99/year for App Store)
- Kivy-ios toolchain

### Build

```bash
pip install kivy-ios
toolchain build python3 kivy
toolchain create HabitFlow /path/to/kv-Habit-Tracker
```

---

## 📋 Pre-Deployment Checklist

- [ ] Test all features work correctly
- [ ] Remove debug prints/logs
- [ ] Verify habits.json loads/saves properly
- [ ] Test on clean system without Python
- [ ] Check file paths work in packaged version

---

## 🔧 Troubleshooting

### Windows .exe won't start

- Run from command line to see errors
- Ensure habit.kv is included in the build
- Check Windows Defender isn't blocking it

### Android build fails

- Use WSL2 or native Linux
- Ensure all Android SDK tools are installed
- Check buildozer.spec for correct settings

### Missing KV file error

- Verify `--add-data "habit.kv;."` is in build command
- Check file exists in same directory as main.py
