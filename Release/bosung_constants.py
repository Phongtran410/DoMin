"""
Bosung Integration Constants
Centralized constants for Bosung-themed Minesweeper
"""

# ===== BOSUNG COLOR PALETTE =====

# Cell Colors (from Bosung CSS)
BOSUNG_COLORS = {
    'UNREVEALED_BG': (221, 221, 221),  # #ddd - light gray
    'REVEALED_BG': (204, 204, 204),     # #ccc - darker gray
    'MINE_BG': (220, 30, 30),           # BRIGHT RED for explosions
}

# UI Theme Colors (from Bosung CSS variables)
BOSUNG_UI_THEME = {
    'classic': {
        'bg_top': (92, 82, 158),      # #5c529e - Purple
        'bg_bottom': (105, 151, 172),  # #6997ac - Blue-green
        'wood_color': (195, 195, 229),  # #C3C3E5 - Light purple
        'wood_dark': (241, 240, 255),   # #F1F0FF - Very light purple
    },
    'solver': {
        'bg_top': (45, 25, 75),        # Dark purple
        'bg_bottom': (20, 15, 40),      # Almost black
        'wood_color': (180, 100, 50),   # Brown wood
        'wood_dark': (140, 75, 35),     # Dark wood
    }
}

# 3D Border Colors
BOSUNG_BORDER_COLORS = {
    'classic': {
        'highlight': (255, 255, 255),  # Pure white
        'light': (223, 223, 223),       # Light gray
        'dark': (128, 128, 128),        # Medium gray
        'shadow': (64, 64, 64),         # Very dark gray
        'flat': (187, 187, 187),        # #bbb - flat border
    },
    'solver': {
        'light': (240, 245, 250),       # Very light blue-white
        'medium': (210, 220, 230),      # Light blue-gray
        'dark': (190, 200, 210),        # Medium blue-gray
        'flat': (200, 200, 200),        # Light gray
    }
}

# ===== IMAGE SETTINGS =====

# Image scale factor (percentage of cell size)
IMAGE_SCALE_FACTOR = 0.55  # 55% of cell size for perfect fit with 3D borders

# Face animation settings
FACE_SIZE_SCALE = 0.8  # 80% of allocated space

# ===== BORDER SETTINGS =====

# Border widths
BORDER_WIDTH_CLASSIC = 4  # pixels
BORDER_WIDTH_SOLVER = 2   # pixels
BORDER_WIDTH_VS = 2       # pixels

# ===== ANIMATION SETTINGS =====

# Screen shake
SCREEN_SHAKE_DURATION = 1000  # milliseconds
SCREEN_SHAKE_INTENSITY = 15   # pixels

# Shockwave
SHOCKWAVE_DURATION = 1000     # milliseconds
SHOCKWAVE_MAX_SPEED = 0.8     # pixels per millisecond

# Shockwave colors (orange/yellow explosion theme)
SHOCKWAVE_COLORS = [
    (255, 100, 0, 180),   # Bright orange
    (255, 150, 50, 120),  # Medium orange
    (255, 200, 100, 60),  # Light orange
]

# ===== SOUND SETTINGS =====

# Volume levels
SOUND_VOLUMES = {
    'sonar': 0.4,      # 40% - Submarine ping
    'explosion': 0.8,  # 80% - Underwater boom
    'reveal': 0.3,     # 30% - Click sound
    'flag': 0.3,       # 30% - Flag sound
    'music': 0.5,      # 50% - Background music
}

# ===== DIRECTORY PATHS =====

BOSUNG_ASSETS_PATHS = {
    'faces': 'images/faces',           # Face emoji images
    'cells': 'images/cells',           # Cell images (mine, flag)
    'numbers': 'images/cells/numbers', # Number images (1-8)
    'sounds': 'sounds',                # Sound effects
}

# ===== FACE STATES =====

FACE_STATES = {
    'happy': 'happy',      # 😊 - Normal play
    'surprised': 'oh',     # 😮 - Clicking/holding
    'cool': 'cool',        # 😎 - Win
    'dead': 'dead',        # 😵 - Loss
}

# ===== MODE-SPECIFIC SETTINGS =====

MODE_SETTINGS = {
    'classic': {
        'use_bosung_graphics': True,
        'use_3d_borders': True,
        'border_style': 'gradient',
        'use_ui_theme': True,
        'use_explosion_effects': True,
        'use_face_animation': True,
    },
    'solver': {
        'use_bosung_graphics': True,
        'use_3d_borders': True,
        'border_style': 'subtle',
        'use_ui_theme': False,
        'use_explosion_effects': False,
        'use_face_animation': False,
    },
    'vs': {
        'use_bosung_graphics': True,
        'use_3d_borders': True,
        'border_style': 'simple',
        'use_ui_theme': False,
        'use_explosion_effects': False,
        'use_face_animation': False,
    }
}

# ===== DIFFICULTY SETTINGS =====

DIFFICULTY_PRESETS = {
    'easy': {
        'rows': 9,
        'cols': 9,
        'mine_spawn': 0.12,
        'display_name': 'EASY',
        'description': 'Beginner • 9×9 • ~10 mines',
    },
    'normal': {
        'rows': 16,
        'cols': 16,
        'mine_spawn': 0.16,
        'display_name': 'NORMAL',
        'description': 'Intermediate • 16×16 • ~40 mines',
    },
    'hard': {
        'rows': 20,
        'cols': 24,
        'mine_spawn': 0.18,
        'display_name': 'HARD',
        'description': 'Expert • 20×24 • ~86 mines',
    }
}

# ===== HELPER FUNCTIONS =====

def get_border_colors(mode='classic'):
    """Get border colors for specific mode"""
    return BOSUNG_BORDER_COLORS.get(mode, BOSUNG_BORDER_COLORS['classic'])

def get_ui_theme(mode='classic'):
    """Get UI theme colors for specific mode"""
    return BOSUNG_UI_THEME.get(mode, BOSUNG_UI_THEME['classic'])

def get_mode_settings(mode='classic'):
    """Get settings for specific mode"""
    return MODE_SETTINGS.get(mode, MODE_SETTINGS['classic'])

def get_difficulty_preset(difficulty='normal'):
    """Get difficulty preset configuration"""
    return DIFFICULTY_PRESETS.get(difficulty, DIFFICULTY_PRESETS['normal'])
