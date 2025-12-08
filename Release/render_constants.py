"""
Render Constants - Centralized configuration for rendering
Thay thế các magic numbers scattered trong code
"""

class RenderConstants:
    """Constants cho rendering và UI"""
    
    # === CELL RENDERING ===
    CELL_GRID_RATIO = 0.56  # Grid takes 56% of cell size
    IMAGE_TO_CELL_RATIO = 0.55  # Image size relative to cell
    
    # Cell size limits (adaptive sizing)
    MIN_CELL_SIZE = 30  # Minimum cell size in pixels
    MAX_CELL_SIZE = 80  # Maximum cell size in pixels
    
    # === UI DIMENSIONS ===
    UI_TOP_BAR = 100  # Top banner height
    UI_BOTTOM_BAR = 50  # Bottom hint bar height
    UI_FRAME_PADDING = 15  # Wooden frame border
    
    # === SCROLLBAR ===
    SCROLLBAR_WIDTH = 16
    SCROLLBAR_MARGIN = 4
    SCROLL_SPEED = 30  # Pixels per mouse wheel tick
    
    # === SCREEN LIMITS ===
    SCREEN_WIDTH_RATIO = 0.95  # Use 95% of screen width max
    SCREEN_HEIGHT_RATIO = 0.90  # Use 90% of screen height max
    VIEWPORT_HEIGHT_RATIO = 0.85  # Available height for game board
    
    # === ICONS & IMAGES ===
    FACE_SIZE = (64, 64)  # Face emoji size
    ICON_SIZE = (28, 28)  # Standard icon size (boom, timer, save)
    SMALL_ICON_SIZE = (24, 24)  # Small icon size (delete)
    LARGE_ICON_SIZE = (32, 32)  # Large icon size (sound)
    REFRESH_ICON_SIZE = (30, 30)
    
    # === ANIMATIONS ===
    BLINK_DURATION = 0.5  # Seconds per blink
    BLINK_COUNT = 3  # Number of blinks
    
    SCREEN_SHAKE_DURATION = 1000  # Milliseconds
    SCREEN_SHAKE_INTENSITY = 10  # Pixels
    
    SHOCKWAVE_DURATION = 1000  # Milliseconds
    SHOCKWAVE_RINGS = 3  # Number of expanding rings
    SHOCKWAVE_RING_SPACING = 20  # Pixels between rings
    
    HINT_BLINK_SPEED = 0.5  # Seconds per blink for hints
    
    # === NOTIFICATION ===
    NOTIFICATION_DURATION = 2.0  # Seconds to show notification
    NOTIFICATION_FADE_DURATION = 0.5  # Fade out duration
    
    # === BUTTON DIMENSIONS ===
    BUTTON_WIDTH = 100
    BUTTON_HEIGHT = 40
    BUTTON_SPACING = 10
    BUTTON_BORDER_RADIUS = 8
    
    # === COLORS (basic - detailed colors in gui_colors.py) ===
    BACKGROUND_ALPHA = 180  # Semi-transparent overlays
    SHOCKWAVE_ALPHA_BASE = 255  # Starting alpha for shockwave
    
    # === PERFORMANCE ===
    TARGET_FPS = 30  # Target frames per second
    DRAW_DELAY_SOLVER = 0.05  # Delay between draws in solver mode (seconds)
    
    # === FONT SIZES ===
    FONT_SIZE_SMALL = 20
    FONT_SIZE_MEDIUM = 28
    FONT_SIZE_LARGE = 32
    FONT_SIZE_TITLE = 48
    
    # === SAVE SYSTEM ===
    MAX_SAVES = 10  # Maximum number of saved games to keep


class GameConstants:
    """Constants cho game logic"""
    
    # === DEFAULT BOARD SIZES ===
    DEFAULT_ROWS = 25
    DEFAULT_COLS = 40
    DEFAULT_MINE_SPAWN = 0.15
    
    # === DIFFICULTY PRESETS ===
    EASY = {
        'rows': 9,
        'cols': 9,
        'mines': 0.12,  # ~10 mines
        'key': 'easy'
    }
    
    MEDIUM = {
        'rows': 16,
        'cols': 16,
        'mines': 0.15,  # ~40 mines
        'key': 'medium'
    }
    
    HARD = {
        'rows': 16,
        'cols': 30,
        'mines': 0.20,  # ~99 mines
        'key': 'hard'
    }
    
    # === AI SOLVER ===
    MAX_SOLVER_GUESSES = 50  # Max guesses before giving up
    SOLVER_GUESS_DELAY = 0.8  # Seconds to highlight guess
    SOLVER_START_DELAY = 2.0  # Seconds before solver starts
    
    # === WIN CONDITIONS ===
    # Win by revealing all non-mines OR flagging all mines correctly


class PathConstants:
    """Constants cho file paths"""
    
    # === DIRECTORIES ===
    FONT_DIR = 'Font'
    ICON_DIR = 'icon'
    IMAGE_DIR = 'images'
    SOUND_DIR = 'sounds'
    SAVE_DIR = 'saves'
    UI_ELEMENTS_DIR = 'ui_elements'
    
    # === SPECIFIC PATHS ===
    FONT_NAME = 'Fz-Donsky.ttf'
    BACKGROUND_MUSIC = 'background.wav'
    BOOM_SOUND = 'boom.mp3'
    REVEAL_SOUND = 'reveal.wav'
    WIN_SOUND = 'win.wav'
    LOSE_SOUND = 'lose.wav'
    
    # === SAVE FILES ===
    SAVES_FILE = 'saves.json'
    RANKINGS_FILE = 'rankings.json'


# === CONVENIENCE FUNCTIONS ===

def get_adaptive_cell_size(rows, cols, screen_width, screen_height):
    """Calculate optimal cell size based on screen and board dimensions"""
    available_height = int(screen_height * RenderConstants.VIEWPORT_HEIGHT_RATIO)
    available_width = int(screen_width * RenderConstants.SCREEN_WIDTH_RATIO)
    
    cell_from_height = available_height // rows
    cell_from_width = available_width // cols
    
    raw_cell_size = min(cell_from_height, cell_from_width)
    return max(RenderConstants.MIN_CELL_SIZE, 
               min(RenderConstants.MAX_CELL_SIZE, raw_cell_size))


def get_difficulty_preset(difficulty_key):
    """Get difficulty preset by key"""
    presets = {
        'easy': GameConstants.EASY,
        'medium': GameConstants.MEDIUM,
        'hard': GameConstants.HARD
    }
    return presets.get(difficulty_key, GameConstants.MEDIUM)
