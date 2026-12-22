# PyInstaller runtime hook for kivy_deps
# This hook patches kivy_deps modules to prevent NoneType path errors

import sys
import os

class FakeKivyDepsModule:
    """Fake module that returns empty lists for problematic attributes"""
    def __init__(self, name):
        self.__name__ = name
        self.__path__ = []  # Empty list instead of None
        self.__file__ = ''
        self.__package__ = name
        
    def __getattr__(self, name):
        return None

def dep_bins(module):
    """Return empty list for dep_bins calls"""
    return []

# Pre-populate sys.modules with safe fake modules for kivy_deps
# This prevents the real broken modules from being imported
for dep_name in ['kivy_deps.angle', 'kivy_deps.glew', 'kivy_deps.sdl2', 'kivy_deps.gstreamer']:
    if dep_name not in sys.modules:
        fake_mod = FakeKivyDepsModule(dep_name)
        fake_mod.dep_bins = dep_bins
        sys.modules[dep_name] = fake_mod

# Also patch the parent kivy_deps module if needed
if 'kivy_deps' not in sys.modules:
    fake_parent = FakeKivyDepsModule('kivy_deps')
    fake_parent.dep_bins = dep_bins
    sys.modules['kivy_deps'] = fake_parent
