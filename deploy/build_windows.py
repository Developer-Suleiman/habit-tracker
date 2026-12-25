"""
Build script for Windows deployment
Creates a standalone .exe file using PyInstaller
"""
import os
import subprocess
import shutil
import sys

def build_windows():
    print("=" * 50)
    print("🚀 Building Habit Flow for Windows...")
    print("=" * 50)
    
    # Get the project root directory
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(project_root)
    
    # Clean previous builds
    for folder in ['build', 'dist']:
        if os.path.exists(folder):
            print(f"🧹 Cleaning {folder}/...")
            shutil.rmtree(folder)
    
    # Remove old spec file
    if os.path.exists('HabitFlow.spec'):
        os.remove('HabitFlow.spec')
    
    # PyInstaller command - use runtime hook to fix kivy_deps path issues
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=HabitFlow',
        '--onefile',
        '--windowed',
        '--clean',
        '--noconfirm',
        # Add custom hook directory
        '--additional-hooks-dir', project_root,
        # Add runtime hook to patch kivy_deps BEFORE Kivy loads
        '--runtime-hook', os.path.join(project_root, 'pyi_rth_kivy_deps.py'),
        # Add Kivy data files
        '--add-data', 'habit.kv;.',
        '--add-data', 'fonts;fonts',
        # Exclude problematic modules
        '--exclude-module=kivy_deps.angle',
        '--exclude-module=kivy_deps.glew',
        '--exclude-module=kivy_deps.gstreamer',
        # Core Kivy hidden imports
        '--hidden-import=kivy',
        '--hidden-import=kivy.app',
        '--hidden-import=kivy.lang',
        '--hidden-import=kivy.lang.builder',
        '--hidden-import=kivy.core.window',
        '--hidden-import=kivy.core.window.window_sdl2',
        '--hidden-import=kivy.core.text',
        '--hidden-import=kivy.core.text.text_sdl2',
        '--hidden-import=kivy.core.image',
        '--hidden-import=kivy.core.image.img_sdl2',
        '--hidden-import=kivy.core.clipboard',
        '--hidden-import=kivy.core.clipboard._clipboard_sdl2',
        '--hidden-import=kivy.graphics',
        '--hidden-import=kivy.graphics.cgl',
        '--hidden-import=kivy.graphics.cgl_backend',
        '--hidden-import=kivy.graphics.cgl_backend.cgl_glew',
        '--hidden-import=kivy.graphics.texture',
        '--hidden-import=kivy.graphics.context',
        '--hidden-import=kivy.graphics.compiler',
        '--hidden-import=kivy.uix.screenmanager',
        '--hidden-import=kivy.uix.boxlayout',
        '--hidden-import=kivy.uix.floatlayout',
        '--hidden-import=kivy.uix.relativelayout',
        '--hidden-import=kivy.uix.scrollview',
        '--hidden-import=kivy.uix.label',
        '--hidden-import=kivy.uix.button',
        '--hidden-import=kivy.uix.textinput',
        '--hidden-import=kivy.uix.widget',
        '--hidden-import=kivy.uix.popup',
        '--hidden-import=kivy.properties',
        '--hidden-import=kivy.animation',
        '--hidden-import=kivy.clock',
        '--hidden-import=kivy.metrics',
        '--hidden-import=kivy.utils',
        # Other
        '--hidden-import=win32timezone',
        # Collect data from Kivy (not kivy_deps - they have broken __path__)
        '--collect-data=kivy.data',
        # Entry point
        'main.py'
    ]
    
    print("📦 Running PyInstaller...")
    print(f"Command: {' '.join(cmd)}")
    print()
    
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode == 0:
        exe_path = os.path.join(project_root, 'dist', 'HabitFlow.exe')
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print()
            print("=" * 50)
            print("✅ BUILD SUCCESSFUL!")
            print(f"📁 Output: {exe_path}")
            print(f"📊 Size: {size_mb:.1f} MB")
            print("=" * 50)
            print()
            print("📝 Next steps:")
            print("   1. Test the .exe file in dist/HabitFlow.exe")
            print("   2. Copy it to any Windows computer")
            print("   3. Run it - no installation needed!")
            print()
            print("📂 User data will be stored in:")
            print(f"   C:\\Users\\<username>\\.habitflow\\habits.json")
            return True
    
    print()
    print("❌ Build failed. Check errors above.")
    return False

if __name__ == "__main__":
    success = build_windows()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    build_windows()
