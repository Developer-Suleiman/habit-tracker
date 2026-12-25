# main.py - Modern Habit Tracker with Glassmorphism UI
import os
import sys

# Emoji in messages must never stop the app when output can't show them
for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, 'reconfigure'):
        _stream.reconfigure(errors='replace')

# Set Kivy environment variables BEFORE importing Kivy
# Force GLEW backend instead of ANGLE (ANGLE has PyInstaller issues)
os.environ['KIVY_GL_BACKEND'] = 'glew'
os.environ['KIVY_LOG_LEVEL'] = 'error'

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.properties import (
    ListProperty, StringProperty, NumericProperty, BooleanProperty, 
    ObjectProperty, ColorProperty, DictProperty
)
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line, Ellipse
from kivy.graphics.texture import Texture
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.utils import get_color_from_hex
from datetime import date, datetime, timedelta
from collections import defaultdict
import json
import random
import math
import glob


# Helper function to get resource path (works for PyInstaller builds)
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


# Helper function to get user data path (writable location)
def get_data_path(filename):
    """Get path for user data files (habits.json, backups, etc.)"""
    # On Android, use app storage; on desktop, use current directory or user folder
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller: use user's home directory for data
        data_dir = os.path.join(os.path.expanduser('~'), '.habitflow')
        os.makedirs(data_dir, exist_ok=True)
        return os.path.join(data_dir, filename)
    else:
        # Development: use current directory
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


# Set window properties for desktop
Window.clearcolor = get_color_from_hex('#0a0a0f')
Window.size = (420, 780)

# Increase Clock max iterations to handle complex layouts
Clock.max_iteration = 100

# File paths
KV_FILE = resource_path("habit.kv")

# Kivy's default font has no emoji, so replace it with one that does
LabelBase.register(
    name="Roboto",
    fn_regular=resource_path(os.path.join("fonts", "HabitFlow-Regular.ttf")),
    fn_bold=resource_path(os.path.join("fonts", "HabitFlow-Bold.ttf")),
    fn_italic=resource_path(os.path.join("fonts", "HabitFlow-Italic.ttf")),
    fn_bolditalic=resource_path(os.path.join("fonts", "HabitFlow-BoldItalic.ttf")),
)
DATA_FILE = get_data_path("habits.json")

# Modern color palette - Dark theme with neon accents
COLORS = {
    'bg_dark': '#0a0a0f',
    'bg_card': '#12121a',
    'bg_card_light': '#1a1a28',
    'bg_elevated': '#1e1e2e',
    'accent_primary': '#7c3aed',      # Vibrant purple
    'accent_secondary': '#a78bfa',     # Light purple
    'accent_success': '#10b981',       # Emerald green
    'accent_warning': '#f59e0b',       # Amber
    'accent_danger': '#ef4444',        # Red
    'accent_pink': '#ec4899',          # Pink
    'accent_cyan': '#06b6d4',          # Cyan
    'accent_blue': '#3b82f6',          # Blue
    'text_primary': '#ffffff',
    'text_secondary': '#94a3b8',
    'text_muted': '#64748b',
    'border_subtle': '#27273a',
    'gradient_start': '#7c3aed',
    'gradient_end': '#ec4899',
    'streak_fire': '#f97316',
    'streak_gold': '#eab308',
    'glow_purple': '#7c3aed40',
}

# Category icons and colors
CATEGORY_STYLES = {
    'health': {'icon': '💪', 'color': '#10b981', 'gradient': ['#10b981', '#34d399']},
    'fitness': {'icon': '🏃', 'color': '#06b6d4', 'gradient': ['#06b6d4', '#22d3ee']},
    'mindfulness': {'icon': '🧘', 'color': '#8b5cf6', 'gradient': ['#8b5cf6', '#a78bfa']},
    'meditation': {'icon': '🧠', 'color': '#a78bfa', 'gradient': ['#a78bfa', '#c4b5fd']},
    'productivity': {'icon': '📈', 'color': '#f59e0b', 'gradient': ['#f59e0b', '#fbbf24']},
    'learning': {'icon': '📚', 'color': '#3b82f6', 'gradient': ['#3b82f6', '#60a5fa']},
    'reading': {'icon': '📖', 'color': '#6366f1', 'gradient': ['#6366f1', '#818cf8']},
    'social': {'icon': '👥', 'color': '#ec4899', 'gradient': ['#ec4899', '#f472b6']},
    'creativity': {'icon': '🎨', 'color': '#f97316', 'gradient': ['#f97316', '#fb923c']},
    'finance': {'icon': '💰', 'color': '#22c55e', 'gradient': ['#22c55e', '#4ade80']},
    'self-care': {'icon': '✨', 'color': '#eab308', 'gradient': ['#eab308', '#facc15']},
    'sleep': {'icon': '😴', 'color': '#6366f1', 'gradient': ['#6366f1', '#818cf8']},
    'nutrition': {'icon': '🥗', 'color': '#84cc16', 'gradient': ['#84cc16', '#a3e635']},
    'hydration': {'icon': '💧', 'color': '#0ea5e9', 'gradient': ['#0ea5e9', '#38bdf8']},
    'exercise': {'icon': '🏋️', 'color': '#ef4444', 'gradient': ['#ef4444', '#f87171']},
    'work': {'icon': '💼', 'color': '#64748b', 'gradient': ['#64748b', '#94a3b8']},
    'hobby': {'icon': '🎯', 'color': '#f472b6', 'gradient': ['#f472b6', '#f9a8d4']},
    'music': {'icon': '🎵', 'color': '#a855f7', 'gradient': ['#a855f7', '#c084fc']},
    'coding': {'icon': '💻', 'color': '#22d3ee', 'gradient': ['#22d3ee', '#67e8f9']},
    'writing': {'icon': '✍️', 'color': '#fb7185', 'gradient': ['#fb7185', '#fda4af']},
    'default': {'icon': '⭐', 'color': '#7c3aed', 'gradient': ['#7c3aed', '#a78bfa']},
}

# Motivational quotes
MOTIVATIONAL_QUOTES = [
    ("The secret of getting ahead is getting started.", "Mark Twain"),
    ("Small daily improvements lead to stunning results.", "Robin Sharma"),
    ("We are what we repeatedly do. Excellence is a habit.", "Aristotle"),
    ("Success is the sum of small efforts, repeated.", "Robert Collier"),
    ("Your habits shape your identity.", "James Clear"),
    ("Discipline is choosing what you want most.", "Abraham Lincoln"),
    ("The chains of habit are too light to be felt until they are too heavy.", "Warren Buffett"),
    ("Motivation gets you started. Habit keeps you going.", "Jim Rohn"),
    ("Every action is a vote for who you want to become.", "James Clear"),
    ("Progress, not perfection.", "Unknown"),
    ("Start where you are. Use what you have. Do what you can.", "Arthur Ashe"),
    ("The best time to plant a tree was 20 years ago. The second best is now.", "Chinese Proverb"),
]

# Achievement definitions with tiers and targets
ACHIEVEMENTS = {
    'first_step': {
        'name': 'First Step', 'icon': '🌱', 'desc': 'Complete your first habit',
        'condition': lambda s: s['total_completions'] >= 1,
        'tier': 'bronze', 'target': 1, 'stat': 'total_completions'
    },
    'fire_starter': {
        'name': 'Fire Starter', 'icon': '🔥', 'desc': '3-day streak',
        'condition': lambda s: s['max_streak'] >= 3,
        'tier': 'bronze', 'target': 3, 'stat': 'max_streak'
    },
    'week_warrior': {
        'name': 'Week Warrior', 'icon': '⚔️', 'desc': '7-day streak',
        'condition': lambda s: s['max_streak'] >= 7,
        'tier': 'silver', 'target': 7, 'stat': 'max_streak'
    },
    'dedicated': {
        'name': 'Dedicated', 'icon': '💎', 'desc': '14-day streak',
        'condition': lambda s: s['max_streak'] >= 14,
        'tier': 'gold', 'target': 14, 'stat': 'max_streak'
    },
    'month_master': {
        'name': 'Month Master', 'icon': '👑', 'desc': '30-day streak',
        'condition': lambda s: s['max_streak'] >= 30,
        'tier': 'platinum', 'target': 30, 'stat': 'max_streak'
    },
    'habit_collector': {
        'name': 'Collector', 'icon': '📦', 'desc': 'Track 5 habits',
        'condition': lambda s: s['total_habits'] >= 5,
        'tier': 'silver', 'target': 5, 'stat': 'total_habits'
    },
    'centurion': {
        'name': 'Centurion', 'icon': '💯', 'desc': '100 completions',
        'condition': lambda s: s['total_completions'] >= 100,
        'tier': 'gold', 'target': 100, 'stat': 'total_completions'
    },
    'perfectionist': {
        'name': 'Perfectionist', 'icon': '✨', 'desc': 'All habits in one day',
        'condition': lambda s: s['perfect_days'] >= 1,
        'tier': 'silver', 'target': 1, 'stat': 'perfect_days'
    },
    'consistent': {
        'name': 'Consistent', 'icon': '📊', 'desc': '50 completions',
        'condition': lambda s: s['total_completions'] >= 50,
        'tier': 'silver', 'target': 50, 'stat': 'total_completions'
    },
    'unstoppable': {
        'name': 'Unstoppable', 'icon': '🚀', 'desc': '60-day streak',
        'condition': lambda s: s['max_streak'] >= 60,
        'tier': 'diamond', 'target': 60, 'stat': 'max_streak'
    },
}

# KV file will be loaded automatically by Kivy (habit.kv for HabitApp)


# ---------------- Utility functions ----------------
def today_date():
    return date.today()


def parse_iso(d):
    if not d:
        return None
    try:
        return datetime.strptime(d, "%Y-%m-%d").date()
    except Exception:
        return None


def get_category_style(category):
    cat_lower = category.lower().strip() if category else 'default'
    return CATEGORY_STYLES.get(cat_lower, CATEGORY_STYLES['default'])


def interpolate_color(color1, color2, t):
    """Interpolate between two hex colors"""
    c1 = get_color_from_hex(color1)
    c2 = get_color_from_hex(color2)
    return [c1[i] + (c2[i] - c1[i]) * t for i in range(4)]


def format_streak_text(streak):
    """Format streak with fire emoji for longer streaks"""
    if streak >= 30:
        return f"🔥 {streak} days"
    elif streak >= 7:
        return f"⚡ {streak} days"
    elif streak > 0:
        return f"{streak} day{'s' if streak > 1 else ''}"
    return "Start today!"


# ---------------- Custom Widgets ----------------
class ModernTextInput(TextInput):
    """Custom TextInput with white text on dark background"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Force colors
        self.foreground_color = [1, 1, 1, 1]  # White text
        self.cursor_color = [1, 1, 1, 1]  # White cursor
        self.hint_text_color = [0.55, 0.55, 0.65, 1]  # Gray hints
        self.selection_color = [0.49, 0.23, 0.93, 0.4]  # Purple selection
        # Dark background
        self.background_color = [0.1, 0.1, 0.15, 1]
        self.background_normal = ''
        self.background_active = ''
        
        # Draw custom border
        self.bind(pos=self._update_border, size=self._update_border, focus=self._update_border)
        Clock.schedule_once(self._update_border, 0)
    
    def _update_border(self, *args):
        self.canvas.after.clear()
        with self.canvas.after:
            if self.focus:
                Color(0.49, 0.23, 0.93, 1)  # Purple when focused
            else:
                Color(0.35, 0.35, 0.45, 1)  # Gray when not focused
            Line(
                rounded_rectangle=[self.x, self.y, self.width, self.height, dp(12)],
                width=2 if self.focus else 1.2
            )


class CircularProgressBar(Widget):
    progress = NumericProperty(0)  # 0 to 1
    line_width = NumericProperty(dp(4))
    bg_color = ColorProperty(get_color_from_hex('#1e1e2e'))
    progress_color = ColorProperty(get_color_from_hex('#7c3aed'))
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(progress=self.update_canvas, pos=self.update_canvas, size=self.update_canvas)
        Clock.schedule_once(self.update_canvas, 0)
    
    def update_canvas(self, *args):
        self.canvas.after.clear()
        with self.canvas.after:
            # Background circle
            Color(*self.bg_color)
            Line(
                circle=(self.center_x, self.center_y, min(self.width, self.height) / 2 - self.line_width),
                width=self.line_width,
                cap='round'
            )
            # Progress arc
            if self.progress > 0:
                Color(*self.progress_color)
                Line(
                    circle=(
                        self.center_x, self.center_y,
                        min(self.width, self.height) / 2 - self.line_width,
                        0, self.progress * 360
                    ),
                    width=self.line_width,
                    cap='round'
                )


class GlowButton(Button):
    glow_color = ColorProperty(get_color_from_hex('#7c3aed'))
    glow_intensity = NumericProperty(0)


class AnimatedCard(BoxLayout):
    elevation = NumericProperty(0)
    bg_color = ColorProperty(get_color_from_hex('#12121a'))
    border_color = ColorProperty([0.2, 0.2, 0.3, 0.5])
    corner_radius = NumericProperty(dp(20))


class RippleButton(Button):
    """Button with ripple effect on press"""
    ripple_color = ColorProperty(get_color_from_hex('#7c3aed'))
    ripple_alpha = NumericProperty(0)


# ---------------- Popups ----------------
class ConfirmPopup(Popup):
    callback = ObjectProperty(None)
    payload = ObjectProperty(None)
    message = StringProperty("Are you sure?")

    def confirm(self):
        if callable(self.callback):
            self.callback(self.payload)
        self.dismiss()


class EditPopup(Popup):
    habit_data = ObjectProperty(None)
    name_input = ObjectProperty(None)
    category_input = ObjectProperty(None)

    def save(self):
        name = self.name_input.text.strip()
        cat = self.category_input.text.strip()
        if not name:
            return
        self.habit_data["name"] = name
        self.habit_data["category"] = cat
        App.get_running_app().save_habits()
        App.get_running_app().root.get_screen("home").refresh_list()
        self.dismiss()


class AddHabitPopup(Popup):
    name_input = ObjectProperty(None)
    category_input = ObjectProperty(None)
    selected_category = StringProperty("")
    
    def select_category(self, cat_name):
        self.selected_category = cat_name
        if self.category_input:
            self.category_input.text = cat_name
    
    def save(self):
        name = self.name_input.text.strip() if self.name_input else ""
        cat = self.category_input.text.strip() if self.category_input else self.selected_category
        if not name:
            # Shake animation for validation
            return
        App.get_running_app().add_habit(name, cat)
        self.dismiss()


# ---------------- Habit Card Widget ----------------
class HabitCard(AnimatedCard):
    habit_name = StringProperty("")
    streak = NumericProperty(0)
    last_done = StringProperty("")
    category = StringProperty("")
    glow = NumericProperty(0)
    is_done_today = BooleanProperty(False)
    progress_value = NumericProperty(0)
    category_icon = StringProperty("⭐")
    category_color = ColorProperty(get_color_from_hex('#7c3aed'))
    streak_text = StringProperty("Start today!")
    longpress_ev = ObjectProperty(None, allownone=True)
    habit_data = DictProperty({})
    scale_x = NumericProperty(1)
    scale_y = NumericProperty(1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.update_done_status()
        self.update_category_style()
    
    def update_done_status(self):
        today = today_date()
        last = parse_iso(self.last_done)
        self.is_done_today = last == today
        self.streak_text = format_streak_text(self.streak)
        # Animate progress ring
        target = 1.0 if self.is_done_today else 0.0
        Animation(progress_value=target, d=0.6, t='out_cubic').start(self)
    
    def update_category_style(self):
        style = get_category_style(self.category)
        self.category_icon = style['icon']
        self.category_color = get_color_from_hex(style['color'])

    def on_category(self, *args):
        self.update_category_style()
    
    def on_last_done(self, *args):
        self.update_done_status()
    
    def on_streak(self, *args):
        self.streak_text = format_streak_text(self.streak)

    def mark_done(self):
        app = App.get_running_app()
        today = today_date()
        yesterday = today - timedelta(days=1)

        for h in app.habits:
            if h.get("name") == self.habit_name and h.get("category", "") == self.category:
                last = parse_iso(h.get("last_done", ""))
                if last == today:
                    return  # already done today

                if last == yesterday:
                    h["streak"] = h.get("streak", 0) + 1
                else:
                    h["streak"] = 1

                # Remember the longest streak ever, so it isn't lost when a day is missed
                h["best_streak"] = max(h.get("best_streak", 0), h["streak"])

                h["last_done"] = today.isoformat()
                
                # Track completion history
                if "history" not in h:
                    h["history"] = []
                h["history"].append(today.isoformat())
                
                # Update total completions
                h["total_completions"] = h.get("total_completions", 0) + 1
                
                app.save_habits()
                app.check_achievements()

                # Celebratory animation
                self.celebrate_completion()
                
                # Refresh UI after animation
                Clock.schedule_once(lambda dt: app.root.get_screen("home").refresh_list(), 0.4)
                return

    def celebrate_completion(self):
        # Multi-stage glow pulse animation
        anim = (
            Animation(glow=1.0, d=0.12, t="out_quad") +
            Animation(glow=0.6, d=0.08, t="in_out_quad") +
            Animation(glow=0.9, d=0.1, t="out_quad") +
            Animation(glow=0.0, d=0.5, t="out_cubic")
        )
        anim.start(self)
        
        # Scale bounce effect
        scale_anim = (
            Animation(scale_x=1.03, scale_y=1.03, d=0.1, t="out_quad") +
            Animation(scale_x=1.0, scale_y=1.0, d=0.3, t="out_elastic")
        )
        scale_anim.start(self)

    def request_delete(self):
        popup = ConfirmPopup(
            title="Delete Habit",
            message=f"Delete '{self.habit_name}'?",
            size_hint=(0.88, None),
            height=dp(220),
            callback=App.get_running_app().delete_habit_by_ref,
            payload={"name": self.habit_name, "category": self.category},
        )
        popup.open()

    def start_longpress(self):
        self.longpress_ev = Clock.schedule_once(self.open_edit_popup, 0.5)
        # Visual feedback for long press
        Animation(scale_x=0.97, scale_y=0.97, d=0.2).start(self)

    def cancel_longpress(self):
        if self.longpress_ev:
            self.longpress_ev.cancel()
            self.longpress_ev = None
        Animation(scale_x=1.0, scale_y=1.0, d=0.15).start(self)

    def open_edit_popup(self, dt=None):
        Animation(scale_x=1.0, scale_y=1.0, d=0.15).start(self)
        app = App.get_running_app()
        for h in app.habits:
            if h.get("name") == self.habit_name and h.get("category", "") == self.category:
                popup = EditPopup(title="Edit Habit", size_hint=(0.92, None), height=dp(340))
                popup.habit_data = h
                def fill(dt):
                    if popup.name_input:
                        popup.name_input.text = h.get("name", "")
                    if popup.category_input:
                        popup.category_input.text = h.get("category", "")
                popup.open()
                Clock.schedule_once(fill, 0.02)
                return


# ---------------- Stats Widgets ----------------
class StatCard(BoxLayout):
    title = StringProperty("")
    value = StringProperty("0")
    icon = StringProperty("📊")
    accent_color = ColorProperty(get_color_from_hex('#7c3aed'))


class WeeklyChart(Widget):
    data = ListProperty([0, 0, 0, 0, 0, 0, 0])  # Last 7 days
    bar_color = ColorProperty(get_color_from_hex('#7c3aed'))
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(data=self.draw_chart, pos=self.draw_chart, size=self.draw_chart)
        Clock.schedule_once(self.draw_chart, 0)
    
    def draw_chart(self, *args):
        self.canvas.after.clear()
        if not self.data or self.width <= 0 or self.height <= 0:
            return
            
        max_val = max(self.data) if max(self.data) > 0 else 1
        bar_width = (self.width - dp(8) * 8) / 7
        
        with self.canvas.after:
            for i, val in enumerate(self.data):
                # Calculate bar height
                bar_height = (val / max_val) * (self.height - dp(30)) if max_val > 0 else 0
                bar_height = max(bar_height, dp(6))  # Minimum height
                
                x = self.x + dp(8) + i * (bar_width + dp(8))
                y = self.y + dp(24)
                
                # Bar with gradient effect based on value
                intensity = 0.4 + (val / max_val) * 0.6 if max_val > 0 else 0.4
                Color(self.bar_color[0], self.bar_color[1], self.bar_color[2], intensity)
                RoundedRectangle(
                    pos=(x, y),
                    size=(bar_width, bar_height),
                    radius=[dp(6), dp(6), dp(6), dp(6)]
                )


# Achievement tier colors
TIER_COLORS = {
    'bronze': [0.8, 0.5, 0.2, 1],      # Bronze - easy achievements
    'silver': [0.75, 0.75, 0.8, 1],    # Silver - medium achievements  
    'gold': [1.0, 0.84, 0.0, 1],       # Gold - hard achievements
    'platinum': [0.9, 0.4, 0.9, 1],    # Platinum - legendary achievements
    'diamond': [0.4, 0.8, 1.0, 1],     # Diamond - ultimate achievements
}


class AchievementBadge(BoxLayout):
    icon = StringProperty("🏆")
    name = StringProperty("Achievement")
    description = StringProperty("")
    unlocked = BooleanProperty(False)
    progress = NumericProperty(0)  # 0.0 to 1.0
    tier = StringProperty("bronze")  # bronze, silver, gold, platinum, diamond
    tier_color = ColorProperty([0.8, 0.5, 0.2, 1])
    
    def on_tier(self, *args):
        self.tier_color = TIER_COLORS.get(self.tier, TIER_COLORS['bronze'])


class MiniProgressRing(Widget):
    """Small progress ring for stats"""
    progress = NumericProperty(0)
    ring_color = ColorProperty(get_color_from_hex('#7c3aed'))
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(progress=self.update_ring, pos=self.update_ring, size=self.update_ring)
    
    def update_ring(self, *args):
        self.canvas.after.clear()
        radius = min(self.width, self.height) / 2 - dp(3)
        with self.canvas.after:
            # Background
            Color(0.15, 0.15, 0.2, 1)
            Line(circle=(self.center_x, self.center_y, radius), width=dp(3), cap='round')
            # Progress
            if self.progress > 0:
                Color(*self.ring_color)
                Line(
                    circle=(self.center_x, self.center_y, radius, 0, self.progress * 360),
                    width=dp(3),
                    cap='round'
                )


# ---------------- Screens ----------------
class HomeScreen(Screen):
    quote_text = StringProperty("")
    quote_author = StringProperty("")
    greeting = StringProperty("Good morning")
    total_streak = NumericProperty(0)
    habits_today = NumericProperty(0)
    habits_done = NumericProperty(0)
    completion_percent = NumericProperty(0)
    current_date = StringProperty("")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_random_quote()
        self.update_greeting()
        self.update_date()
    
    def set_random_quote(self):
        quote, author = random.choice(MOTIVATIONAL_QUOTES)
        self.quote_text = f'"{quote}"'
        self.quote_author = f"— {author}"
    
    def update_greeting(self):
        hour = datetime.now().hour
        if 5 <= hour < 12:
            self.greeting = "Good morning ☀️"
        elif 12 <= hour < 17:
            self.greeting = "Good afternoon 🌤️"
        elif 17 <= hour < 21:
            self.greeting = "Good evening 🌅"
        else:
            self.greeting = "Good night 🌙"
    
    def update_date(self):
        self.current_date = datetime.now().strftime("%A, %B %d")

    def on_enter(self, *a):
        self.refresh_list()
        self.set_random_quote()
        self.update_greeting()
        self.update_date()

    def refresh_list(self):
        if 'habit_list' not in self.ids:
            return
            
        layout = self.ids.habit_list
        layout.clear_widgets()
        app = App.get_running_app()
        
        today = today_date()
        done_count = 0
        max_streak = 0
        total_streak = 0
        
        # Sort: incomplete first (prioritize), then by streak
        sorted_habits = sorted(
            app.habits,
            key=lambda h: (
                parse_iso(h.get("last_done", "")) == today,  # Done today goes last
                -h.get("streak", 0)  # Higher streak first
            )
        )
        
        for i, h in enumerate(sorted_habits):
            card = HabitCard()
            card.habit_name = h.get("name", "")
            card.streak = h.get("streak", 0)
            card.last_done = h.get("last_done", "")
            card.category = h.get("category", "")
            card.habit_data = h
            
            # Track stats
            if parse_iso(h.get("last_done", "")) == today:
                done_count += 1
            max_streak = max(max_streak, h.get("streak", 0))
            total_streak += h.get("streak", 0)
            
            # Staggered entrance animation
            card.opacity = 0
            layout.add_widget(card)
            
            def animate_in(dt, widget=card):
                anim = Animation(opacity=1, d=0.35, t='out_cubic')
                anim.start(widget)
            
            Clock.schedule_once(animate_in, i * 0.06)
        
        # Update header stats
        self.habits_today = len(app.habits)
        self.habits_done = done_count
        self.total_streak = total_streak
        
        # Calculate completion percentage
        if self.habits_today > 0:
            self.completion_percent = int((done_count / self.habits_today) * 100)
        else:
            self.completion_percent = 0

    def open_add_popup(self):
        popup = AddHabitPopup(title="Create New Habit")
        popup.open()


class StatsScreen(Screen):
    total_habits = NumericProperty(0)
    total_completions = NumericProperty(0)
    current_streaks = NumericProperty(0)
    best_streak = NumericProperty(0)
    weekly_data = ListProperty([0, 0, 0, 0, 0, 0, 0])
    day_letters = ListProperty(["", "", "", "", "", "", ""])
    completion_rate = NumericProperty(0)
    avg_completions = NumericProperty(0)
    
    def on_enter(self, *args):
        self.calculate_stats()
    
    def calculate_stats(self):
        app = App.get_running_app()
        habits = app.habits
        
        self.total_habits = len(habits)
        
        total_comp = 0
        best_streak = 0
        current_streaks = 0
        today = today_date()
        
        # Weekly completion tracking
        week_completions = defaultdict(int)
        
        for h in habits:
            total_comp += h.get("total_completions", 0)
            streak = h.get("streak", 0)
            best_streak = max(best_streak, streak, h.get("best_streak", 0))
            current_streaks += streak
            
            # Count weekly completions from history
            history = h.get("history", [])
            for date_str in history:
                d = parse_iso(date_str)
                if d and 0 <= (today - d).days < 7:
                    day_index = (today - d).days
                    week_completions[6 - day_index] += 1
        
        self.total_completions = total_comp
        self.best_streak = best_streak
        self.current_streaks = current_streaks
        
        # Build weekly data
        self.weekly_data = [week_completions.get(i, 0) for i in range(7)]
        # The chart ends today, so name each day to match its bar
        self.day_letters = ["MTWTFSS"[(today - timedelta(days=6 - i)).weekday()] for i in range(7)]
        
        # Calculate average
        self.avg_completions = round(sum(self.weekly_data) / 7, 1) if self.weekly_data else 0
        
        # Completion rate
        if self.total_habits > 0:
            done_today = sum(1 for h in habits if parse_iso(h.get("last_done", "")) == today)
            self.completion_rate = int((done_today / self.total_habits) * 100)
        else:
            self.completion_rate = 0


class AchievementsScreen(Screen):
    unlocked_count = NumericProperty(0)
    total_count = NumericProperty(len(ACHIEVEMENTS))
    
    def on_enter(self, *args):
        self.refresh_achievements()
    
    def refresh_achievements(self):
        app = App.get_running_app()
        stats = app.get_stats()
        
        if 'achievement_list' not in self.ids:
            return
            
        layout = self.ids.achievement_list
        layout.clear_widgets()
        
        unlocked = 0
        
        # Sort by tier order, then by unlocked status
        tier_order = {'bronze': 0, 'silver': 1, 'gold': 2, 'platinum': 3, 'diamond': 4}
        sorted_achievements = sorted(
            ACHIEVEMENTS.items(),
            key=lambda x: (
                not x[1]['condition'](stats),  # Unlocked first
                tier_order.get(x[1].get('tier', 'bronze'), 0),  # Then by tier
                x[0]  # Then alphabetically
            )
        )
        
        for i, (key, ach) in enumerate(sorted_achievements):
            badge = AchievementBadge()
            badge.icon = ach['icon']
            badge.name = ach['name']
            badge.description = ach['desc']
            badge.unlocked = ach['condition'](stats)
            badge.tier = ach.get('tier', 'bronze')
            
            # Calculate progress
            target = ach.get('target', 1)
            stat_key = ach.get('stat', 'total_completions')
            current_value = stats.get(stat_key, 0)
            badge.progress = min(1.0, current_value / target) if target > 0 else 0
            
            if badge.unlocked:
                unlocked += 1
                badge.progress = 1.0  # Ensure unlocked shows 100%
            
            # Staggered animation
            badge.opacity = 0
            layout.add_widget(badge)
            Clock.schedule_once(
                lambda dt, w=badge: Animation(opacity=1, d=0.3, t='out_cubic').start(w),
                i * 0.06
            )
        
        self.unlocked_count = unlocked


class SettingsScreen(Screen):
    app_version = StringProperty("2.0.0")
    current_theme = StringProperty("dark")
    notifications_enabled = BooleanProperty(True)
    reminder_time = StringProperty("09:00")
    
    def show_theme_popup(self):
        """Show theme selection popup with actual theme options"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(16), dp(14)])
        
        # Title
        title_label = Label(
            text="🎨 Select Theme",
            font_size=sp(18),
            bold=True,
            size_hint_y=None,
            height=dp(32),
            color=(1, 1, 1, 1)
        )
        content.add_widget(title_label)
        
        # Theme options
        themes = [
            ("Dark Purple", "dark", "🌙"),
            ("AMOLED Black", "amoled", "⬛"),
            ("Ocean Blue", "ocean", "🌊"),
            ("Forest Green", "forest", "🌲"),
        ]
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.88, None),
            height=dp(340),
            separator_height=0,
            background_color=(0.07, 0.07, 0.1, 0.98)
        )
        
        for theme_name, theme_id, icon in themes:
            btn = Button(
                text=f"{icon}  {theme_name}" + (" ✓" if self.current_theme == theme_id else ""),
                size_hint_y=None,
                height=dp(48),
                background_color=(0.49, 0.23, 0.93, 0.3) if self.current_theme == theme_id else (0.15, 0.15, 0.2, 1),
                color=(1, 1, 1, 1),
                font_size=sp(14)
            )
            btn.theme_id = theme_id
            btn.bind(on_release=lambda x, tid=theme_id, p=popup: self.apply_theme(tid, p))
            content.add_widget(btn)
        
        # Close button
        close_btn = Button(
            text="Cancel",
            size_hint_y=None,
            height=dp(44),
            background_color=(0, 0, 0, 0),
            color=(0.6, 0.6, 0.7, 1)
        )
        close_btn.bind(on_release=popup.dismiss)
        content.add_widget(close_btn)
        popup.open()
    
    def apply_theme(self, theme_id, popup):
        """Apply selected theme"""
        self.current_theme = theme_id
        
        # Theme color configurations
        theme_colors = {
            'dark': {'bg': '#0a0a0f', 'accent': '#7c3aed'},
            'amoled': {'bg': '#000000', 'accent': '#7c3aed'},
            'ocean': {'bg': '#0a1628', 'accent': '#0ea5e9'},
            'forest': {'bg': '#0a1a0a', 'accent': '#22c55e'},
        }
        
        theme = theme_colors.get(theme_id, theme_colors['dark'])
        Window.clearcolor = get_color_from_hex(theme['bg'])
        
        popup.dismiss()
        self.show_toast(f"Theme applied: {theme_id.title()}")
    
    def show_notifications_popup(self):
        """Show notifications settings with toggle options"""
        content = BoxLayout(orientation='vertical', spacing=dp(12), padding=[dp(16), dp(14)])
        
        title_label = Label(
            text="🔔 Notification Settings",
            font_size=sp(18),
            bold=True,
            size_hint_y=None,
            height=dp(32),
            color=(1, 1, 1, 1)
        )
        content.add_widget(title_label)
        
        # Enable/Disable notifications row
        notif_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        notif_label = Label(
            text="Daily Reminders",
            font_size=sp(14),
            color=(0.8, 0.8, 0.9, 1),
            halign='left'
        )
        notif_label.bind(size=notif_label.setter('text_size'))
        notif_row.add_widget(notif_label)
        
        toggle_btn = Button(
            text="ON" if self.notifications_enabled else "OFF",
            size_hint_x=None,
            width=dp(70),
            background_color=(0.1, 0.73, 0.5, 1) if self.notifications_enabled else (0.4, 0.4, 0.45, 1),
            color=(1, 1, 1, 1),
            font_size=sp(12)
        )
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.88, None),
            height=dp(320),
            separator_height=0,
            background_color=(0.07, 0.07, 0.1, 0.98)
        )
        
        toggle_btn.bind(on_release=lambda x: self.toggle_notifications(toggle_btn))
        notif_row.add_widget(toggle_btn)
        content.add_widget(notif_row)
        
        # Reminder time row
        time_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        time_label = Label(
            text="Reminder Time",
            font_size=sp(14),
            color=(0.8, 0.8, 0.9, 1),
            halign='left'
        )
        time_label.bind(size=time_label.setter('text_size'))
        time_row.add_widget(time_label)
        
        time_options = ["07:00", "08:00", "09:00", "10:00", "12:00", "18:00", "20:00", "21:00"]
        current_idx = time_options.index(self.reminder_time) if self.reminder_time in time_options else 2
        
        time_btn = Button(
            text=self.reminder_time,
            size_hint_x=None,
            width=dp(70),
            background_color=(0.2, 0.2, 0.3, 1),
            color=(1, 1, 1, 1),
            font_size=sp(12)
        )
        time_btn.time_options = time_options
        time_btn.current_idx = current_idx
        time_btn.bind(on_release=lambda x: self.cycle_reminder_time(time_btn))
        time_row.add_widget(time_btn)
        content.add_widget(time_row)
        
        # Info text
        info_label = Label(
            text="Note: Notifications require system permissions.\nReminders will help you maintain streaks!",
            font_size=sp(11),
            size_hint_y=None,
            height=dp(50),
            color=(0.5, 0.5, 0.6, 1),
            halign='center'
        )
        info_label.bind(size=info_label.setter('text_size'))
        content.add_widget(info_label)
        
        # Save button
        save_btn = Button(
            text="Save Settings",
            size_hint_y=None,
            height=dp(44),
            background_color=(0.49, 0.23, 0.93, 1),
            color=(1, 1, 1, 1)
        )
        save_btn.bind(on_release=lambda x: self.save_notification_settings(popup))
        content.add_widget(save_btn)
        
        popup.open()
    
    def toggle_notifications(self, btn):
        """Toggle notifications on/off"""
        self.notifications_enabled = not self.notifications_enabled
        btn.text = "ON" if self.notifications_enabled else "OFF"
        btn.background_color = (0.1, 0.73, 0.5, 1) if self.notifications_enabled else (0.4, 0.4, 0.45, 1)
    
    def cycle_reminder_time(self, btn):
        """Cycle through reminder time options"""
        btn.current_idx = (btn.current_idx + 1) % len(btn.time_options)
        self.reminder_time = btn.time_options[btn.current_idx]
        btn.text = self.reminder_time
    
    def save_notification_settings(self, popup):
        """Save notification settings"""
        popup.dismiss()
        status = "enabled" if self.notifications_enabled else "disabled"
        self.show_toast(f"Reminders {status} at {self.reminder_time}")
    
    def export_data(self):
        """Show export/import options popup"""
        content = BoxLayout(orientation='vertical', spacing=dp(12), padding=[dp(16), dp(14)])
        
        title_label = Label(
            text="💾 Data & Backup",
            font_size=sp(18),
            bold=True,
            size_hint_y=None,
            height=dp(32),
            color=(1, 1, 1, 1)
        )
        content.add_widget(title_label)
        
        app = App.get_running_app()
        
        # Stats info
        stats_label = Label(
            text=f"Current data:\n• {len(app.habits)} habits\n• {sum(h.get('total_completions', 0) for h in app.habits)} total completions\n• {len(app.unlocked_achievements)} achievements unlocked",
            font_size=sp(12),
            size_hint_y=None,
            height=dp(70),
            color=(0.6, 0.6, 0.7, 1),
            halign='left',
            valign='top'
        )
        stats_label.bind(size=stats_label.setter('text_size'))
        content.add_widget(stats_label)
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.88, None),
            height=dp(340),
            separator_height=0,
            background_color=(0.07, 0.07, 0.1, 0.98)
        )
        
        # Export button
        export_btn = Button(
            text="📤  Export to File",
            size_hint_y=None,
            height=dp(48),
            background_color=(0.1, 0.73, 0.5, 0.8),
            color=(1, 1, 1, 1),
            font_size=sp(14)
        )
        export_btn.bind(on_release=lambda x: self.do_export(popup))
        content.add_widget(export_btn)
        
        # Import button
        import_btn = Button(
            text="📥  Import from Backup",
            size_hint_y=None,
            height=dp(48),
            background_color=(0.23, 0.51, 0.96, 0.8),
            color=(1, 1, 1, 1),
            font_size=sp(14)
        )
        import_btn.bind(on_release=lambda x: self.show_import_options(popup))
        content.add_widget(import_btn)
        
        # Close button
        close_btn = Button(
            text="Cancel",
            size_hint_y=None,
            height=dp(44),
            background_color=(0, 0, 0, 0),
            color=(0.6, 0.6, 0.7, 1)
        )
        close_btn.bind(on_release=popup.dismiss)
        content.add_widget(close_btn)
        
        popup.open()
    
    def do_export(self, popup):
        """Actually export the data"""
        app = App.get_running_app()
        popup.dismiss()
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"habits_backup_{timestamp}.json"
            
            export_data = {
                "version": self.app_version,
                "exported_at": datetime.now().isoformat(),
                "habits": app.habits,
                "achievements": app.unlocked_achievements,
                "settings": {
                    "theme": self.current_theme,
                    "notifications_enabled": self.notifications_enabled,
                    "reminder_time": self.reminder_time
                }
            }
            
            with open(backup_file, "w", encoding="utf-8") as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            self.show_toast(f"✅ Exported to {backup_file}")
            
        except Exception as e:
            self.show_toast(f"❌ Export failed: {str(e)}")
    
    def show_import_options(self, popup):
        """Show available backup files to import"""
        popup.dismiss()
        
        # Find backup files
        import glob
        backup_files = glob.glob("habits_backup_*.json")
        
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(16), dp(14)])
        
        title_label = Label(
            text="📥 Select Backup to Import",
            font_size=sp(16),
            bold=True,
            size_hint_y=None,
            height=dp(32),
            color=(1, 1, 1, 1)
        )
        content.add_widget(title_label)
        
        import_popup = Popup(
            title='',
            content=content,
            size_hint=(0.9, None),
            height=dp(350),
            separator_height=0,
            background_color=(0.07, 0.07, 0.1, 0.98)
        )
        
        if backup_files:
            # Sort by most recent
            backup_files.sort(reverse=True)
            
            scroll = ScrollView(size_hint_y=None, height=dp(180))
            file_list = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(6))
            file_list.bind(minimum_height=file_list.setter('height'))
            
            for bf in backup_files[:10]:  # Show max 10 files
                btn = Button(
                    text=bf,
                    size_hint_y=None,
                    height=dp(40),
                    background_color=(0.15, 0.15, 0.2, 1),
                    color=(0.8, 0.8, 0.9, 1),
                    font_size=sp(11)
                )
                btn.bind(on_release=lambda x, f=bf: self.do_import(f, import_popup))
                file_list.add_widget(btn)
            
            scroll.add_widget(file_list)
            content.add_widget(scroll)
        else:
            no_files_label = Label(
                text="No backup files found.\n\nExport your data first to create a backup.",
                font_size=sp(13),
                size_hint_y=None,
                height=dp(100),
                color=(0.6, 0.6, 0.7, 1),
                halign='center'
            )
            no_files_label.bind(size=no_files_label.setter('text_size'))
            content.add_widget(no_files_label)
        
        close_btn = Button(
            text="Cancel",
            size_hint_y=None,
            height=dp(44),
            background_color=(0, 0, 0, 0),
            color=(0.6, 0.6, 0.7, 1)
        )
        close_btn.bind(on_release=import_popup.dismiss)
        content.add_widget(close_btn)
        
        import_popup.open()
    
    def do_import(self, filename, popup):
        """Import data from backup file"""
        popup.dismiss()
        
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            app = App.get_running_app()
            
            # Import habits
            if "habits" in data:
                app.habits = data["habits"]
            
            # Import achievements
            if "achievements" in data:
                app.unlocked_achievements = data["achievements"]
            
            # Import settings
            if "settings" in data:
                settings = data["settings"]
                self.current_theme = settings.get("theme", "dark")
                self.notifications_enabled = settings.get("notifications_enabled", True)
                self.reminder_time = settings.get("reminder_time", "09:00")
                self.apply_theme(self.current_theme, None)
            
            app.save_habits()
            
            # Refresh home screen
            if app.root:
                app.root.get_screen("home").refresh_list()
            
            self.show_toast(f"✅ Imported {len(app.habits)} habits!")
            
        except Exception as e:
            self.show_toast(f"❌ Import failed: {str(e)}")
    
    def show_about_popup(self):
        """Show about information popup"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=[dp(16), dp(14)])
        
        # App icon/logo
        logo_label = Label(
            text="✨",
            font_size=sp(48),
            size_hint_y=None,
            height=dp(60)
        )
        content.add_widget(logo_label)
        
        title_label = Label(
            text="Habit Flow",
            font_size=sp(22),
            bold=True,
            size_hint_y=None,
            height=dp(30),
            color=(1, 1, 1, 1)
        )
        content.add_widget(title_label)
        
        version_label = Label(
            text=f"Version {self.app_version}",
            font_size=sp(12),
            size_hint_y=None,
            height=dp(20),
            color=(0.5, 0.5, 0.6, 1)
        )
        content.add_widget(version_label)
        
        app = App.get_running_app()
        
        # Stats summary
        stats_text = (
            f"\n📊 Your Stats:\n"
            f"• {len(app.habits)} habits tracked\n"
            f"• {sum(h.get('total_completions', 0) for h in app.habits)} total completions\n"
            f"• {max((h.get('streak', 0) for h in app.habits), default=0)} best streak\n"
            f"• {len(app.unlocked_achievements)}/10 achievements\n"
        )
        
        info_label = Label(
            text=stats_text,
            font_size=sp(13),
            size_hint_y=None,
            height=dp(110),
            color=(0.7, 0.7, 0.8, 1),
            halign='center',
            valign='top'
        )
        info_label.bind(size=info_label.setter('text_size'))
        content.add_widget(info_label)
        
        tagline_label = Label(
            text="Build better habits, one day at a time 💪",
            font_size=sp(11),
            size_hint_y=None,
            height=dp(24),
            color=(0.49, 0.23, 0.93, 1),
            italic=True
        )
        content.add_widget(tagline_label)
        
        close_btn = Button(
            text="Close",
            size_hint_y=None,
            height=dp(44),
            background_color=(0.49, 0.23, 0.93, 0.5),
            color=(1, 1, 1, 1)
        )
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.85, None),
            height=dp(380),
            separator_height=0,
            background_color=(0.07, 0.07, 0.1, 0.98)
        )
        
        close_btn.bind(on_release=popup.dismiss)
        content.add_widget(close_btn)
        popup.open()
    
    def show_toast(self, message):
        """Show a brief toast message"""
        content = Label(
            text=message,
            font_size=sp(13),
            color=(1, 1, 1, 1),
            halign='center'
        )
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.75, None),
            height=dp(70),
            separator_height=0,
            background_color=(0.15, 0.15, 0.2, 0.95),
            auto_dismiss=True
        )
        popup.open()
        Clock.schedule_once(lambda dt: popup.dismiss(), 2.0)
    
    def reset_all_data(self):
        popup = ConfirmPopup(
            title="Reset All Data",
            message="This will delete all habits and progress. Continue?",
            size_hint=(0.88, None),
            height=dp(220),
            callback=self.perform_reset,
            payload=None,
        )
        popup.open()
    
    def perform_reset(self, payload):
        app = App.get_running_app()
        app.habits = []
        app.unlocked_achievements = []
        app.save_habits()
        if app.root:
            app.root.get_screen("home").refresh_list()
        self.show_toast("All data has been reset!")


# ---------------- App ----------------
class HabitApp(App):
    habits = ListProperty([])
    unlocked_achievements = ListProperty([])

    def build(self):
        self.title = "Habit Flow"
        self.load_habits()
        
        sm = ScreenManager(transition=SlideTransition(duration=0.25))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(StatsScreen(name="stats"))
        sm.add_widget(AchievementsScreen(name="achievements"))
        sm.add_widget(SettingsScreen(name="settings"))
        
        Clock.schedule_once(lambda dt: sm.get_screen("home").refresh_list(), 0.1)
        return sm

    def load_habits(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = []
            
            self.habits = []
            yesterday = today_date() - timedelta(days=1)
            
            for h in loaded:
                if isinstance(h, str):
                    hdict = {
                        "name": h,
                        "category": "",
                        "streak": 0,
                        "best_streak": 0,
                        "last_done": "",
                        "history": [],
                        "total_completions": 0,
                        "created": today_date().isoformat()
                    }
                elif isinstance(h, dict):
                    hdict = {
                        "name": h.get("name", ""),
                        "category": h.get("category", ""),
                        "streak": h.get("streak", 0),
                        "best_streak": max(h.get("best_streak", 0), h.get("streak", 0)),
                        "last_done": h.get("last_done", ""),
                        "history": h.get("history", []),
                        "total_completions": h.get("total_completions", 0),
                        "created": h.get("created", today_date().isoformat())
                    }
                else:
                    continue
                
                # Reset streak if missed a day
                last = parse_iso(hdict.get("last_done", ""))
                if last and last < yesterday:
                    hdict["streak"] = 0
                
                self.habits.append(hdict)
        else:
            self.habits = []

    def save_habits(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.habits, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Error saving habits:", e)

    def save_habits_to_json(self):
        self.save_habits()

    def add_habit(self, name, category=""):
        name = name.strip()
        category = category.strip()
        if not name:
            return
        
        # Prevent duplicates (case-insensitive)
        for h in self.habits:
            if h.get("name", "").lower() == name.lower() and h.get("category", "").lower() == category.lower():
                return
        
        new = {
            "name": name,
            "category": category,
            "streak": 0,
            "best_streak": 0,
            "last_done": "",
            "history": [],
            "total_completions": 0,
            "created": today_date().isoformat()
        }
        self.habits.append(new)
        self.save_habits()
        
        if self.root:
            self.root.get_screen("home").refresh_list()

    def delete_habit_by_ref(self, payload):
        name = payload.get("name")
        cat = payload.get("category", "")
        self.habits = [h for h in self.habits if not (h.get("name") == name and h.get("category", "") == cat)]
        self.save_habits()
        if self.root:
            self.root.get_screen("home").refresh_list()

    def delete_habit(self, name):
        for h in list(self.habits):
            if h.get("name") == name:
                self.habits.remove(h)
                self.save_habits()
                if self.root:
                    self.root.get_screen("home").refresh_list()
                return

    def get_stats(self):
        """Calculate overall statistics for achievements"""
        today = today_date()
        total_completions = sum(h.get("total_completions", 0) for h in self.habits)
        max_streak = max((h.get("streak", 0) for h in self.habits), default=0)
        
        # Check for perfect days
        perfect_days = 0
        if self.habits:
            done_today = sum(1 for h in self.habits if parse_iso(h.get("last_done", "")) == today)
            if done_today == len(self.habits) and len(self.habits) > 0:
                perfect_days = 1
        
        return {
            'total_habits': len(self.habits),
            'total_completions': total_completions,
            'max_streak': max_streak,
            'perfect_days': perfect_days,
        }

    def check_achievements(self):
        """Check and notify new achievements"""
        stats = self.get_stats()
        for key, ach in ACHIEVEMENTS.items():
            if key not in self.unlocked_achievements and ach['condition'](stats):
                self.unlocked_achievements.append(key)
                print(f"🏆 Achievement Unlocked: {ach['name']}!")

    def navigate_to(self, screen_name):
        """Navigate to a screen with animation"""
        if self.root:
            current = self.root.current
            screens_order = ['home', 'stats', 'achievements', 'settings']
            
            try:
                current_idx = screens_order.index(current)
                target_idx = screens_order.index(screen_name)
                direction = 'left' if target_idx > current_idx else 'right'
            except ValueError:
                direction = 'left'
            
            self.root.transition = SlideTransition(direction=direction, duration=0.25)
            self.root.current = screen_name


if __name__ == "__main__":
    HabitApp().run()
