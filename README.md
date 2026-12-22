# Habit Flow

A habit tracker for Windows and Android that I built with Python and Kivy. You add the habits you want to keep, tick them off each day, and it keeps track of your streaks, shows a weekly chart and unlocks achievements as you go.

![Habit Flow](https://img.shields.io/badge/Version-2.0.0-purple)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Kivy](https://img.shields.io/badge/Kivy-2.3.1-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Android-orange)

## ✨ Features

### 🏠 Home Screen

- Dark theme with a frosted-glass look
- Add, edit, and delete habits
- Mark habits as complete with animations
- Track daily progress and streaks
- Motivational quotes

### 📊 Statistics

- Total habits and completions tracking
- Weekly activity chart
- Current and best streak display
- Completion rate percentage

### 🏆 Achievements

- 10 unlockable achievements with tier system
- Bronze, Silver, Gold, Platinum, and Diamond tiers
- Progress tracking for each achievement
- Animated unlock effects

### ⚙️ Settings

- **Theme Selection**: Dark Purple, AMOLED Black, Ocean Blue, Forest Green
- **Notifications**: Toggle reminders and set reminder time
- **Data & Backup**: Export and import your data
- **About**: View your stats and app info
- **Reset**: Clear all data (with confirmation)

## 📦 Download

### Windows

Download the pre-built executable from the `dist/` folder:

- **HabitFlow.exe** (~20 MB) - No installation required, just run!

User data is stored in: `C:\Users\<username>\.habitflow\habits.json`

## 🚀 Development Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or download the repository**

```bash
cd kv-Habit-Tracker
```

2. **Create a virtual environment** (recommended)

```bash
python -m venv .venv
```

3. **Activate the virtual environment**

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

4. **Install dependencies**

```bash
pip install -r requirements.txt
```

5. **Run the application**

```bash
python main.py
```

## 📱 Building for Mobile (Android)

### Using Buildozer

1. **Install Buildozer** (Linux/macOS or WSL on Windows)

```bash
pip install buildozer
```

2. **Initialize Buildozer** (already done - buildozer.spec exists)

```bash
buildozer init
```

3. **Build APK**

```bash
buildozer android debug
```

4. **Build Release APK**

```bash
buildozer android release
```

The APK will be in the `bin/` folder.

## 💻 Building for Desktop (Windows EXE)

### Using PyInstaller

1. **Install PyInstaller**

```bash
pip install pyinstaller
```

2. **Build executable**

```bash
pyinstaller --onefile --windowed --icon=icon.ico --add-data "habit.kv;." --name "HabitFlow" main.py
```

Or use the provided spec file:

```bash
pyinstaller HabitFlow.spec
```

The executable will be in the `dist/` folder.

## 📁 Project Structure

```
kv-Habit-Tracker/
├── main.py              # Main application code
├── habit.kv             # Kivy UI layout file
├── habits.json          # User data storage
├── requirements.txt     # Python dependencies
├── buildozer.spec       # Android build configuration
├── HabitFlow.spec       # Windows build configuration
├── deploy/              # Deployment scripts
│   ├── build_windows.py # Windows build script
│   └── README.md        # Deployment guide
├── dist/                # Built executables
│   └── HabitFlow.exe    # Windows executable
└── README.md            # This file
```

## 🔨 Building from Source

### Windows (PyInstaller)

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run the build script
python deploy\build_windows.py
```

The executable will be created at `dist/HabitFlow.exe`

### Android (Buildozer)

```bash
# Install buildozer
pip install buildozer

# Build APK (Linux/WSL required)
buildozer android debug
```

## 🎮 How to Use

1. **Add a Habit**: Tap the purple `+` button on the home screen
2. **Complete a Habit**: Tap on any habit card to mark it done for today
3. **Edit a Habit**: Long-press on a habit card to edit or delete
4. **View Stats**: Navigate to the Stats tab to see your progress
5. **Earn Achievements**: Complete habits consistently to unlock achievements
6. **Backup Data**: Go to Settings > Data & Backup to export your progress

## 🏆 Achievement List

| Achievement      | Description                    | Tier     |
| ---------------- | ------------------------------ | -------- |
| 🌱 First Step    | Complete your first habit      | Bronze   |
| 🔥 Fire Starter  | Achieve a 3-day streak         | Bronze   |
| ⚔️ Week Warrior  | Achieve a 7-day streak         | Silver   |
| 📦 Collector     | Track 5 habits                 | Silver   |
| 📊 Consistent    | 50 total completions           | Silver   |
| ✨ Perfectionist | Complete all habits in one day | Silver   |
| 💎 Dedicated     | Achieve a 14-day streak        | Gold     |
| 💯 Centurion     | 100 total completions          | Gold     |
| 👑 Month Master  | Achieve a 30-day streak        | Platinum |
| 🚀 Unstoppable   | Achieve a 60-day streak        | Diamond  |

## 🎨 Themes

- **Dark Purple** (Default) - Deep purple accents on dark background
- **AMOLED Black** - Pure black for OLED screens
- **Ocean Blue** - Calm blue tones
- **Forest Green** - Nature-inspired green palette

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues and pull requests.

---

**Built with ❤️ using Kivy and Python**
