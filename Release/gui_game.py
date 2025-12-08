# Giao diện game
# Tắt cảnh báo libpng (sRGB profile không đúng trong ảnh)
import warnings


import pygame
import ptext
from gui_colors import *
from button_manager import GameButtonManager
from button_config import ButtonConfig, InfoBarConfig, TitleConfig
from constants import *
from animation_manager import AnimationManager
from pet_companion import PetCompanion, PetState

# Cấu trúc dữ liệu
from collections import deque

# Dev tools
from pprint import PrettyPrinter
from typing import Generator, Optional, Tuple

# Các thư viện khác
import random
import os
import math
import time
import json
import sys
from datetime import datetime
from path_helper import get_base_path, get_resource_path

""" Phần xử lý input sẽ được giữ tối thiểu hoặc không có, vì đây chỉ là phần cơ học backend.
Backend chỉ đơn giản là các bánh răng hoạt động, chúng không cần xử lý các lệnh lạ,
đó là công việc của frontend trước khi gửi cho backend. """

pp = PrettyPrinter().pprint  # để debug

class Node:
    """Đối tượng đại diện cho 1 ô trong bảng Minesweeper"""

    def __init__(self, visualizer, row: int, col: int, value: bool or int):
        self.parent = visualizer  # class chứa các node này
        self.size = visualizer.cell_size  # kích thước cạnh của ô

        self.x, self.y = col * self.size, row * self.size  # tọa độ pixel trong cửa sổ pygame
        self.row, self.col = row, col  # tọa độ của node trên bảng

        self.state = self.parent.UNREVEALED  # trạng thái/màu hiện tại của node
        self.value = value  # giá trị ô dò mìn (0 đến 9 hoặc mìn)

    def get_coord(self) -> Coord:
        """Trả về tọa độ của node"""
        return (self.row, self.col)

    # TODO: cần quyết định xem có nên tự động reveal thành mine không
    def reveal(self):
        """Đặt trạng thái node thành đã mở, hoặc thành mìn nếu giá trị là mìn"""
        self.state = self.parent.REVEALED if self.value is not True else self.parent.MINE

    def unreveal(self):
        """Đặt trạng thái node về chưa mở"""
        self.state = self.parent.UNREVEALED

    def flag(self) -> bool:
        """Cắm cờ vào node"""
        self.state = self.parent.FLAG

    # LƯU Ý: để kiểm tra node chưa mở HOẶC có cờ, dùng !is_revealed()
    def is_revealed(self) -> bool:
        """Kiểm tra node đã được mở chưa (chỉ state REVEALED, không bao gồm MINE)"""
        return self.state == self.parent.REVEALED
    
    def is_opened(self) -> bool:
        """Kiểm tra node đã được mở chưa (bao gồm cả REVEALED và MINE state)
        
        Khác với is_revealed(): method này trả về True cho cả ô số đã mở
        VÀ ô bom đã được reveal. Dùng cho logic vẽ UI.
        """
        return self.state == self.parent.REVEALED or self.state == self.parent.MINE

    def is_unrevealed(self) -> bool:
        """Kiểm tra node chưa được mở"""
        return self.state == self.parent.UNREVEALED

    def is_flagged(self) -> bool:
        """Kiểm tra node có cờ không"""
        return self.state == self.parent.FLAG

    def is_empty(self) -> bool:
        """Kiểm tra node có phải ô trống (số 0) không"""
        return self.value == 0

    def is_chain(self) -> bool:
        """Kiểm tra node có phải ô chuỗi (số nguyên > 0) không"""
        return type(self.value) is int and self.value > 0

    def is_mine(self) -> bool:
        """Kiểm tra node có phải mìn không"""
        return self.value is True

    # TODO: tìm cách khác tốt hơn để làm điều này
    def is_solved(self) -> bool:
        """Kiểm tra node đã được đánh dấu là solved chưa"""
        if not hasattr(self, 'solved'):
            return None
        return self.solved is True

class Minesweeper:
    """Logic game + giao diện đồ họa, KHÔNG XỬ LÝ INPUT. Input sẽ được xử lý qua subclass (file khác)."""
    
    # Class-level font path (shared across all instances)
    CUSTOM_FONT_PATH = None
    
    @classmethod
    def init_fonts(cls):
        """Khởi tạo font tùy chỉnh cho class - Chernobyl font"""
        if cls.CUSTOM_FONT_PATH is None:
            try:
                font_path = get_resource_path(os.path.join('Font', 'Chernobyl.otf'))
                if os.path.exists(font_path):
                    cls.CUSTOM_FONT_PATH = font_path
                    print(f"✅ Loaded Chernobyl font")
                else:
                    print(f"ℹ️  Chernobyl font not found, using default font")
            except Exception as e:
                print(f"⚠️  Error loading Chernobyl font: {e}")
    
    @staticmethod
    def get_font(size):
        """Lấy font với size cho trước. Dùng custom font nếu có."""
        if Minesweeper.CUSTOM_FONT_PATH:
            try:
                return pygame.font.Font(Minesweeper.CUSTOM_FONT_PATH, size)
            except:
                return pygame.font.Font(None, size)
        return pygame.font.Font(None, size)
    
    @staticmethod
    def _load_icon(path: str, size: tuple, name: str = "icon"):
        """Helper method để load và scale icon.
        
        Args:
            path: Đường dẫn đến file icon
            size: Tuple (width, height) để scale
            name: Tên icon để hiển thị trong log
            
        Returns:
            pygame.Surface hoặc None nếu load thất bại
        """
        try:
            if os.path.exists(path):
                icon = pygame.image.load(path)
                icon = pygame.transform.scale(icon, size)
                print(f"✅ Loaded {name}")
                return icon
            else:
                print(f"⚠️  {name} not found at {path}")
        except Exception as e:
            print(f"⚠️  Could not load {name}: {e}")
        return None
    
    def _load_all_icons(self):
        """Load tất cả UI icons cần thiết cho game."""
        # Định nghĩa các thư mục chứa icons
        icon_dir = get_resource_path('icon')
        images_dir = get_resource_path('images')
        
        # Load refresh icon
        self.refresh_icon = self._load_icon(
            os.path.join(images_dir, 'loop.png'), (30, 30), "refresh icon"
        )
        
        # Load icons từ thư mục icon/
        self.boom_icon = self._load_icon(
            os.path.join(icon_dir, 'boom.png'), (28, 28), "boom icon"
        )
        self.timer_icon = self._load_icon(
            os.path.join(icon_dir, 'timer.png'), (28, 28), "timer icon"
        )
        self.delete_icon = self._load_icon(
            os.path.join(icon_dir, 'delete.png'), (24, 24), "delete icon"
        )
        self.save_icon = self._load_icon(
            os.path.join(icon_dir, 'save.png'), (28, 28), "save icon"
        )
        
        # Load icons từ thư mục images/
        self.hint_icon = self._load_icon(
            os.path.join(images_dir, 'hint.png'), (28, 28), "hint icon"
        )
        self.sound_on_icon = self._load_icon(
            os.path.join(images_dir, 'music on.png'), (32, 32), "music on icon"
        )
        self.sound_off_icon = self._load_icon(
            os.path.join(images_dir, 'music off.png'), (32, 32), "music off icon"
        )
        self.exit_icon = self._load_icon(
            os.path.join(images_dir, 'exit.png'), (28, 28), "exit icon"
        )
        # Load peek icon (dùng hint icon tạm thời, có thể thay bằng icon riêng sau)
        self.peek_icon = self._load_icon(
            os.path.join(images_dir, 'hint.png'), (28, 28), "peek icon"
        )

    def __init__(self, rows: int = 25, cols: int = 40, mine_spawn: float = 0.15, win_height: int = WIN_HEIGHT, win_title: str = 'Minesweeper 💣🧹', color_mappings: dict = None, color_scheme: str = 'classic', difficulty_name: str = None):
        # pygame window dimensions
        pygame.init()
        
        # Init fonts nếu chưa
        Minesweeper.init_fonts()
        
        display_info = pygame.display.Info()
        screen_width, screen_height = display_info.current_w, display_info.current_h
        
        # Validate board dimensions (prevent division by zero)
        if rows <= 0 or cols <= 0:
            raise ValueError(f"Invalid board dimensions: {rows}x{cols}. Must be positive integers.")
        
        # Adaptive cell size based on board dimensions
        # Target: fit nicely on screen without too much scrolling
        available_height = int(screen_height * 0.85)  # Leave space for taskbar
        available_width = int(screen_width * 0.90)
        
        # Calculate cell size from both dimensions, pick the smaller
        cell_from_height = available_height // max(1, rows)  # Extra safety
        cell_from_width = available_width // max(1, cols)
        
        # Choose cell size (clamp between 30-80px for good visibility)
        raw_cell_size = min(cell_from_height, cell_from_width)
        self.cell_size = max(30, min(80, raw_cell_size))
        
        # Recalculate actual dimensions
        self.win_height = self.cell_size * rows
        self.cell_grid_size = self.cell_size * 0.56  # actual grid length (aesthetic purposes)
        self.grid_space = (self.cell_size - self.cell_grid_size) // 2  # the empty spaces in grid sides
        self.win_width = self.cell_size * cols  # window width

        # UI Frame dimensions (cartoon style)
        self.ui_top_bar = 100  # Top banner for game info (increased for future features)
        self.ui_bottom_bar = 50  # Bottom hint bar
        self.ui_frame_padding = 15  # Wooden frame border
        
        # Scrollbar dimensions (define before window creation)
        self.scrollbar_width = 16
        self.scrollbar_margin = 4
        
        # pygame window (everything is drawn here)
        # Limit window size to screen size
        max_viewport_width = min(self.win_width, int(screen_width * 0.95))
        max_viewport_height = min(self.win_height, int(screen_height * 0.9))
        
        # Check if scrollbars are needed
        needs_vertical_scrollbar = self.win_height > max_viewport_height
        needs_horizontal_scrollbar = self.win_width > max_viewport_width
        
        # Calculate actual window size INCLUDING scrollbar space
        self.scrollbar_right_space = (self.scrollbar_width + 2 * self.scrollbar_margin) if needs_vertical_scrollbar else 0
        self.scrollbar_bottom_space = (self.scrollbar_width + 2 * self.scrollbar_margin) if needs_horizontal_scrollbar else 0
        
        # Game viewport (không bao gồm scrollbar)
        self.viewport_width = max_viewport_width
        self.viewport_height = max_viewport_height
        
        # Actual window size (bao gồm scrollbar + UI frame)
        self.actual_win_width = self.viewport_width + self.scrollbar_right_space + (self.ui_frame_padding * 2)
        self.actual_win_height = self.viewport_height + self.scrollbar_bottom_space + self.ui_top_bar + self.ui_bottom_bar + (self.ui_frame_padding * 2)
        
        # Board drawing offset (inside the frame)
        self.board_offset_x = self.ui_frame_padding
        self.board_offset_y = self.ui_top_bar + self.ui_frame_padding
        
        self.window = pygame.display.set_mode((self.actual_win_width, self.actual_win_height))
        pygame.display.set_caption(win_title)
        
        # Set custom cursor (hình cái cuốc)
        self.set_custom_cursor()
        
        # Load all UI icons using helper method
        self._load_all_icons()
        
        # Hint system
        self.hint_node = None  # Node being highlighted as hint
        self.hint_action = None  # 'reveal' or 'flag'
        self.hint_blink_time = 0  # Timer for blinking effect
        
        # Peek mode state (chỉ cho classic mode)
        self.peek_mode_active = False  # Trạng thái peek mode
        self.peek_node = None  # Node đang được peek
        self.peek_start_time = 0  # Thời gian bắt đầu peek
        self.peek_duration = 10.0  # Thời gian hiển thị peek (giây) - tăng lên 10s
        
        # Animation system
        self.animation_manager = AnimationManager()
        self.animation_enabled = True  # Toggle for animation
        
        # Pet companion 🐱 - positioned next to face in top bar
        pet_size = 55
        pet_x = self.actual_win_width // 2 + 55  # Right of face
        pet_y = 35  # Top bar area
        self.pet = PetCompanion(pet_x, pet_y, pet_size)
        self.pet_enabled = True
        self.last_action_time = time.time()  # Track idle time
        
        # No tile texture - use solid colors for better performance
        self.tile_texture = None
        
        # Camera/Scroll offset
        self.offset_x = 0
        self.offset_y = 0
        self.dragging = False
        self.drag_start_pos = (0, 0)
        self.drag_start_offset = (0, 0)
        
        self.scrollbar_showing = needs_vertical_scrollbar or needs_horizontal_scrollbar
        
        # Debug info
        if self.scrollbar_showing:
            print(f"📊 Scrollbar enabled!")
            print(f"   Board: {self.win_width} x {self.win_height}")
            print(f"   Viewport: {self.viewport_width} x {self.viewport_height}")
            print(f"   Window: {self.actual_win_width} x {self.actual_win_height}")
            if needs_vertical_scrollbar:
                print(f"   ↕️  Vertical scrollbar: {self.scrollbar_right_space}px")
            if needs_horizontal_scrollbar:
                print(f"   ↔️  Horizontal scrollbar: {self.scrollbar_bottom_space}px")
        else:
            print(f"ℹ️  No scrollbar needed (board fits screen)")
        
        # Initialize background music
        try:
            self.init_sound()
        except Exception as e:
            print(f"⚠️  Skipping music initialization: {e}")
            self.music_loaded = False
        
        # Load face images for status indicator
        try:
            self.load_face_images()
        except Exception as e:
            print(f"⚠️  Could not load face images: {e}")
            self.faces = {}
        
        # Load Bosung cell images (mine, flag, numbers)
        try:
            self.load_bosung_cell_images()
        except Exception as e:
            print(f"⚠️  Could not load Bosung cell images: {e}")
            self.use_bosung_graphics = False

        # color mappings (mapping each state to a color)
        # Initialize color scheme based on mode
        self.color_scheme = color_scheme
        self._init_color_scheme()
        
        # Difficulty name for ranking system (easy, medium, hard)
        self.difficulty_name = difficulty_name
        
        # Mouse state for face animation
        self.mouse_down = False
        
        # Explosion animation state (Bosung-inspired)
        self.screen_shake_active = False
        self.screen_shake_offset_x = 0
        self.screen_shake_offset_y = 0
        self.shockwave_active = False
        self.shockwave_center = None
        self.shockwave_radius = 0
        self.shockwave_max_radius = 0

        # board properties
        self.rows, self.cols = rows, cols  # board dimensions
        self.area = rows * cols  # number of total tiles
        self.mine_spawn = mine_spawn  # probability of mine spawn

        # game setup
        self.revealed_count = 0  # keeps track of how many tiles were revealed (not flagged)
        # mine count is initialized in self.generate_mine_matrix()
        
        # Timer setup
        self.start_time = None  # Game start time (set on first click)
        self.elapsed_time = 0   # Elapsed time in seconds
        self.game_started = False  # Track if game has started
        self.game_over = False  # Track if game is over
        
        # Notification system
        self.notification_text = None
        self.notification_time = 0
        self.notification_duration = 2.0  # seconds
        
        # Track if game was loaded from save
        self.loaded_from_save = False
        self.loaded_save_index = None
        self.save_was_updated = False  # Track if user saved after loading
        
        self.initialize_board()
        self._init_button_manager()  # Khởi tạo button manager
        self.draw()
    
    def _init_button_manager(self):
        """Khởi tạo button manager (thay thế _init_modern_buttons)"""
        self.button_manager = GameButtonManager(
            game_instance=self,
            window_width=self.actual_win_width,
            color_scheme=self.color_scheme
        )
        
        # Backward compatibility - expose button rects
        self.exit_button_rect = self.button_manager.get_button_rect('exit')
        self.refresh_button_rect = self.button_manager.get_button_rect('refresh')
        self.save_button_rect = self.button_manager.get_button_rect('save')
        self.hint_button_rect = self.button_manager.get_button_rect('hint')
        self.sound_button_rect = self.button_manager.get_button_rect('sound')
    
    def _init_color_scheme(self):
        """Initialize colors based on color scheme."""
        if self.color_scheme == 'solver':
            # Solver mode - Màu cực kỳ nhẹ nhàng, đơn giản, không gây rối mắt
            self.GRID_LINE = (210, 210, 210)  # vạch kẻ rất nhạt
            self.TILE_NUMBER = (80, 90, 100)  # số màu xanh xám nhẹ
            self.REVEALED = (245, 248, 252)  # nền trắng xanh cực nhạt
            self.LOSS_REVEALED = (255, 240, 240)  # hồng cực nhạt
            self.UNREVEALED = (220, 232, 242)  # xanh pastel cực nhẹ
            self.MINE = (200, 100, 100)  # đỏ nhạt hơn
            self.WIN_MINE = (120, 200, 140)  # xanh lá nhạt
            self.FLAG = (240, 220, 200)  # cam cực nhạt, gần như be
        else:
            # Classic mode - Màu sắc gốc, tương phản rõ ràng
            self.GRID_LINE = DARK_GRAY2  # vạch kẻ tối hơn để dễ nhìn
            self.TILE_NUMBER = (50, 50, 50)  # tile foreground color (tile number) - xám đậm
            self.REVEALED = (220, 220, 220)  # tile background color (behind number) - xám rất nhạt
            self.LOSS_REVEALED = (200, 180, 180)  # tile background color (behind number) - hồng xám nhạt
            self.UNREVEALED = GRAY_BLUE  # color theme - xanh xám đẹp mắt
            self.MINE = RED
            self.WIN_MINE = GREEN
            self.FLAG = SOFT_ORANGE  # màu cam nhẹ để dễ phân biệt với ô chưa mở

    # === GAME SETUP FUNCTIONS ===
    def set_custom_cursor(self):
        """ Set custom cursor from icon folder. """
        try:
            # Load cursor image từ folder icon (chọn một icon phù hợp)
            # Có thể thử tile_0000.png hoặc bất kỳ icon nào phù hợp
            cursor_path = get_resource_path(os.path.join('icon', 'tile_0000.png'))
            
            if os.path.exists(cursor_path):
                cursor_img = pygame.image.load(cursor_path)
                # Resize cursor nếu quá lớn (cursor thường 32x32)
                cursor_img = pygame.transform.scale(cursor_img, (24, 24))
                
                # Tạo cursor từ surface
                # Hot spot ở góc trên trái (0, 0)
                cursor = pygame.cursors.Cursor((0, 0), cursor_img)
                pygame.mouse.set_cursor(cursor)
                print("✅ Custom cursor loaded!")
            else:
                # Fallback: tạo cursor đơn giản hình cuốc bằng code
                self.create_pickaxe_cursor()
        except Exception as e:
            print(f"⚠️  Could not load custom cursor: {e}")
            # Sử dụng cursor mặc định
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    
    def create_pickaxe_cursor(self):
        """ Create a simple pickaxe cursor using pygame. """
        try:
            # Tạo surface cho cursor (24x24)
            cursor_size = 24
            cursor_surface = pygame.Surface((cursor_size, cursor_size), pygame.SRCALPHA)
            
            # Vẽ hình cuốc đơn giản
            # Cán cuốc (đường chéo)
            pygame.draw.line(cursor_surface, (139, 69, 19), (4, 20), (18, 6), 3)
            
            # Đầu cuốc (tam giác/hình chữ nhật)
            pickaxe_head = [
                (14, 2),
                (22, 10),
                (18, 14),
                (10, 6)
            ]
            pygame.draw.polygon(cursor_surface, (128, 128, 128), pickaxe_head)
            pygame.draw.polygon(cursor_surface, (64, 64, 64), pickaxe_head, 2)
            
            # Set làm cursor với hotspot ở (4, 20)
            cursor = pygame.cursors.Cursor((4, 20), cursor_surface)
            pygame.mouse.set_cursor(cursor)
            print("✅ Pickaxe cursor created!")
        except Exception as e:
            print(f"⚠️  Could not create pickaxe cursor: {e}")
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    
    def init_sound(self):
        """ Initialize and play background music using SoundManager. """
        try:
            from sound_manager import create_game_sound_manager
            
            # Create and configure SoundManager
            self.sound_manager = create_game_sound_manager()
            
            # Track music state (for backward compatibility)
            self.music_enabled = self.sound_manager.music_enabled
            self.music_loaded = self.sound_manager.music_loaded
            
            # Legacy references for backward compatibility
            self.boom_sound = self.sound_manager.sounds.get('boom')
            self.reveal_sound = self.sound_manager.sounds.get('reveal')
            
            # Play background music using SoundManager
            if self.sound_manager.music_loaded:
                self.sound_manager.play_music(loop=True)
                print("   Press 'M' to toggle music on/off")
            
        except Exception as e:
            print(f"⚠️  Could not initialize sound system: {e}")
            # Fallback: create minimal sound_manager
            self.sound_manager = None
            self.music_loaded = False
            self.boom_sound = None
            self.reveal_sound = None
    
    def toggle_music(self):
        """ Toggle background music on/off using SoundManager. """
        if hasattr(self, 'sound_manager') and self.sound_manager:
            self.music_enabled = self.sound_manager.toggle_music()
        else:
            # Fallback to direct pygame control
            if not hasattr(self, 'music_loaded') or not self.music_loaded:
                print("⚠️  No music loaded to toggle")
                return
            
            if self.music_enabled:
                pygame.mixer.music.pause()
                self.music_enabled = False
                print("🔇 Music paused")
            else:
                pygame.mixer.music.unpause()
                self.music_enabled = True
                print("🔊 Music playing")
    
    def _update_sound_button_icon(self):
        """Update sound button icon based on music state"""
        if hasattr(self, 'button_manager') and self.button_manager:
            sound_icon = self.sound_on_icon if self.music_enabled else self.sound_off_icon
            icon_name = "music_ON" if self.music_enabled else "music_OFF"
            print(f"🔄 Updating to {icon_name}: icon={sound_icon}, id={id(sound_icon) if sound_icon else None}")
            if hasattr(self.button_manager, 'sound_button') and self.button_manager.sound_button:
                btn = self.button_manager.sound_button
                btn.icon = sound_icon
                # Force re-scale icon
                if sound_icon:
                    icon_size = int(btn.rect.height * 0.8) if btn.style.value == "icon" else int(btn.rect.height * 0.5)
                    try:
                        btn.icon_scaled = pygame.transform.smoothscale(sound_icon.convert_alpha(), (icon_size, icon_size))
                    except:
                        btn.icon_scaled = pygame.transform.scale(sound_icon, (icon_size, icon_size))
                print(f"✅ Icon updated, icon_scaled id={id(btn.icon_scaled)}")
    
    def load_face_images(self):
        """Load face emoji images for game state indicator from Emotion Pack"""
        self.faces = {}
        self.face_variants = {}  # Store multiple variants per state
        
        # Face size - larger for visibility
        face_size = (64, 64)
        
        # Try Emotion Pack first (new)
        emotion_pack_dir = get_resource_path('Emotion Pack V 2.5')
        
        # Mapping: game_state -> list of (folder, filename) options
        emotion_mapping = {
            'happy': [
                ('Happy', 'Smile.png'),
                ('Happy', 'Smile2.png'),
                ('Happy', 'Grin.png'),
                ('Happy', 'GrinCheeks.png'),
            ],
            'surprised': [
                ('Happy', 'Excited.png'),
                ('Happy', 'Grin2.png'),
                ('Happy', 'GrinCheeks2.png'),
            ],
            'dead': [
                ('Sad', 'Distraught.png'),
                ('Sad', 'Frown.png'),
                ('Sad', 'Frowning.png'),
                ('Sad', 'Frowning2.png'),
            ],
            'cool': [
                ('Cocky', 'Cocky.png'),
                ('Cocky', 'Cocky2.png'),
                ('Cocky', 'VeryCocky.png'),
                ('Cocky', 'MeanSmile.png'),
            ],
        }
        
        loaded_from_emotion_pack = False
        
        # Try loading from Emotion Pack - load ALL variants
        for face_name, options in emotion_mapping.items():
            self.face_variants[face_name] = []
            for folder, filename in options:
                face_path = os.path.join(emotion_pack_dir, folder, filename)
                if os.path.exists(face_path):
                    try:
                        img = pygame.image.load(face_path)
                        scaled_img = pygame.transform.smoothscale(img, face_size)
                        self.face_variants[face_name].append(scaled_img)
                        loaded_from_emotion_pack = True
                    except Exception as e:
                        print(f"⚠️  Error loading {face_path}: {e}")
            
            # Set default face (first variant)
            if self.face_variants[face_name]:
                self.faces[face_name] = self.face_variants[face_name][0]
                print(f"✅ Loaded {len(self.face_variants[face_name])} variants for: {face_name}")
        
        # Fallback to old faces if Emotion Pack not found
        if not loaded_from_emotion_pack:
            print("📁 Emotion Pack not found, using fallback faces...")
            faces_dir = get_resource_path(os.path.join('images', 'faces'))
            face_names = ['happy', 'surprised', 'dead', 'cool']
            for face_name in face_names:
                face_path = os.path.join(faces_dir, f'{face_name}.png')
                if os.path.exists(face_path):
                    img = pygame.image.load(face_path)
                    self.faces[face_name] = pygame.transform.scale(img, face_size)
                    self.face_variants[face_name] = [self.faces[face_name]]
                    print(f"✅ Loaded face: {face_name}")
                else:
                    print(f"⚠️  Face not found: {face_path}")
        
        if self.faces:
            total_variants = sum(len(v) for v in self.face_variants.values())
            print(f"😊 {len(self.faces)} face states loaded ({total_variants} total variants)!")
        else:
            print("⚠️  No face images loaded")
    
    def get_random_face(self, face_name: str):
        """Get a random variant of a face state"""
        import random
        if hasattr(self, 'face_variants') and face_name in self.face_variants:
            variants = self.face_variants[face_name]
            if variants:
                return random.choice(variants)
        return self.faces.get(face_name)
    
    def load_bosung_cell_images(self):
        """Load Bosung cell images (mine, flag, numbers)"""
        self.cell_images = {}
        cells_dir = get_resource_path(os.path.join('images', 'cells'))
        
        # Calculate image size - 65% of cell size for better visibility
        # Balanced to fit nicely within 3D borders
        img_width = int(self.cell_size * 0.65)
        img_height = int(self.cell_size * 0.65)
        img_size = (img_width, img_height)
        
        # Load mine image
        mine_path = os.path.join(cells_dir, 'mine.png')
        if os.path.exists(mine_path):
            img = pygame.image.load(mine_path)
            self.cell_images['mine'] = pygame.transform.scale(img, img_size)
            print(f"✅ Loaded mine image (size: {img_size})")
        
        # Load flag image
        flag_path = os.path.join(cells_dir, 'flag.png')
        if os.path.exists(flag_path):
            img = pygame.image.load(flag_path)
            self.cell_images['flag'] = pygame.transform.scale(img, img_size)
            print(f"✅ Loaded flag image (size: {img_size})")
        
        # Load number images (1-8)
        numbers_dir = os.path.join(cells_dir, 'numbers')
        for i in range(1, 9):
            num_path = os.path.join(numbers_dir, f'{i}.png')
            if os.path.exists(num_path):
                img = pygame.image.load(num_path)
                self.cell_images[i] = pygame.transform.scale(img, img_size)
                print(f"✅ Loaded number: {i} (size: {img_size})")
        
        # Enable Bosung graphics if images loaded successfully
        if 'mine' in self.cell_images and 'flag' in self.cell_images:
            self.use_bosung_graphics = True
            print(f"🎨 Bosung cell graphics enabled! ({len(self.cell_images)} images)")
        else:
            self.use_bosung_graphics = False
            print("⚠️  Bosung graphics disabled - missing images")
    
    def draw_face_indicator(self, center_x, center_y):
        """Draw face emoji showing current game state with 3D cell border"""
        if not hasattr(self, 'faces') or not self.faces:
            return False
        
        # Track state for random changes
        if not hasattr(self, '_last_face_state'):
            self._last_face_state = None
            self._current_face = None
            self._last_mouse_down = False
            self._game_over_face_set = False
        
        # Determine which face state based on game state
        face_state = 'happy'  # default
        should_randomize = False
        
        # Check if game is over
        if hasattr(self, 'is_loss') and self.is_loss():
            face_state = 'dead'
            # Random once when first entering loss state
            if not self._game_over_face_set or self._last_face_state != 'dead':
                should_randomize = True
                self._game_over_face_set = True
        elif hasattr(self, 'is_win') and self.is_win():
            face_state = 'cool'
            # Random once when first entering win state
            if not self._game_over_face_set or self._last_face_state != 'cool':
                should_randomize = True
                self._game_over_face_set = True
        elif hasattr(self, 'mouse_down') and self.mouse_down:
            face_state = 'surprised'
            # Random each time mouse goes down
            if not self._last_mouse_down:
                should_randomize = True
            self._game_over_face_set = False
        else:
            face_state = 'happy'
            self._game_over_face_set = False
            # Random when state changes to happy
            if self._last_face_state != 'happy':
                should_randomize = True
        
        # Track mouse state
        self._last_mouse_down = hasattr(self, 'mouse_down') and self.mouse_down
        
        # Random new face if needed
        if should_randomize or self._last_face_state != face_state:
            self._current_face = self.get_random_face(face_state)
            self._last_face_state = face_state
        
        face = self._current_face or self.faces.get(face_state)
        
        # Draw face if available
        if face:
            # Calculate cell box size (slightly larger than face)
            face_size = face.get_width()
            cell_size = face_size + 12  # 6px padding each side
            
            # Offset face up by 5px
            adjusted_center_y = center_y - 5
            
            # Cell box position
            cell_x = center_x - cell_size // 2
            cell_y = adjusted_center_y - cell_size // 2
            
            # Draw 3D cell background (same style as board cells)
            CELL_BG = (221, 221, 221)  # Light gray like unrevealed cells
            pygame.draw.rect(self.window, CELL_BG, (cell_x, cell_y, cell_size, cell_size))
            
            # 3D border colors
            highlight_color = (255, 255, 255)  # Pure white
            light_color = (223, 223, 223)      # Light gray
            shadow_color = (64, 64, 64)        # Dark gray
            dark_color = (128, 128, 128)       # Medium gray
            
            # RAISED effect - top/left bright, bottom/right dark
            # Top border
            pygame.draw.line(self.window, highlight_color, (cell_x, cell_y), (cell_x + cell_size - 1, cell_y), 2)
            pygame.draw.line(self.window, highlight_color, (cell_x, cell_y + 2), (cell_x + cell_size - 3, cell_y + 2), 1)
            pygame.draw.line(self.window, light_color, (cell_x + 1, cell_y + 3), (cell_x + cell_size - 4, cell_y + 3), 1)
            
            # Left border
            pygame.draw.line(self.window, highlight_color, (cell_x, cell_y), (cell_x, cell_y + cell_size - 1), 2)
            pygame.draw.line(self.window, highlight_color, (cell_x + 2, cell_y), (cell_x + 2, cell_y + cell_size - 3), 1)
            pygame.draw.line(self.window, light_color, (cell_x + 3, cell_y + 1), (cell_x + 3, cell_y + cell_size - 4), 1)
            
            # Bottom border
            pygame.draw.line(self.window, shadow_color, (cell_x, cell_y + cell_size - 1), (cell_x + cell_size, cell_y + cell_size - 1), 2)
            pygame.draw.line(self.window, dark_color, (cell_x + 2, cell_y + cell_size - 3), (cell_x + cell_size - 2, cell_y + cell_size - 3), 1)
            pygame.draw.line(self.window, dark_color, (cell_x + 3, cell_y + cell_size - 4), (cell_x + cell_size - 3, cell_y + cell_size - 4), 1)
            
            # Right border
            pygame.draw.line(self.window, shadow_color, (cell_x + cell_size - 1, cell_y), (cell_x + cell_size - 1, cell_y + cell_size), 2)
            pygame.draw.line(self.window, dark_color, (cell_x + cell_size - 3, cell_y + 2), (cell_x + cell_size - 3, cell_y + cell_size - 2), 1)
            pygame.draw.line(self.window, dark_color, (cell_x + cell_size - 4, cell_y + 3), (cell_x + cell_size - 4, cell_y + cell_size - 3), 1)
            
            # Draw face centered in cell
            face_rect = face.get_rect(center=(center_x, adjusted_center_y))
            self.window.blit(face, face_rect)
            return True
        
        return False
    
    def generate_mine_matrix(self) -> list[list]:
        """ Generates a matrix of mines (booleans) based on game's mine spawn probability. """
        # generate mine matrix by probability
        if self.mine_spawn < 1:
            mine_board = []
            self.mine_count = 0  # stores total number of mines
            for _ in range(self.rows):
                mine_board.append([])  # append new row list
                for _ in range(self.cols):
                    # randomly generates mine
                    if random.random() < self.mine_spawn:
                        mine_board[-1].append(True)
                        self.mine_count += 1
                    else:
                        mine_board[-1].append(False)
        # generate mine matrix by mine count
        else:
            mine_board = [[False]*self.cols for _ in range(self.rows)]
            self.mine_count = self.mine_spawn
            # generates random mine coord for the number of desired mines
            for _ in range(self.mine_spawn):
                # generate random coord until you get a coord with no mine already
                while True:
                    rr, cc = random.randrange(self.rows), random.randrange(self.cols)
                    if mine_board[rr][cc] is False:
                        mine_board[rr][cc] = True
                        break

        return mine_board

    def generate_mine_counts(self):
        """ Adds the mine counts to a board with already initialized nodes and mines. """
        for node in self.loop_all_nodes():
            if node.is_mine():  # skip mines
                continue
            # traverses the nodes adjacent to this node
            for adj in self.adjacent_nodes(node):
                # if the adjacent node is a mine, increments current node's mine count
                if adj.is_mine():
                    node.value += 1

    def initialize_board(self):
        """ Generates a board by generating mines then writing mine counts. """
        """ NOTE: compared to my previous implementations of minesweeper,
        here I have a step that only runs during the initial board generation,
        which is the initialization of all the nodes. if I want to reset,
        then that just involves resetting the values of the nodes, but I never
        have to reinitialize the nodes. """
        mines = self.generate_mine_matrix()  # matrix of values, not node objects
        self.board = []

        # initializes board with node objects, sets value to 0 if not a mine
        for r in range(self.rows):
            self.board.append([])  # append new list for next row
            for c in range(self.cols):  # append new node to last list
                self.board[-1].append(Node(self, r, c, True if mines[r][c] is True else 0))

        # traverse board and count mines
        self.generate_mine_counts()

    def new_game(self):
        """ Generates new game by regenerating mines/counts and unrevealing all nodes. """
        # Reset loaded save tracking for new game
        self.loaded_from_save = False
        self.loaded_save_index = None
        self.save_was_updated = False
        
        # Clear hint
        self.hint_node = None
        self.hint_action = None
        
        # Clear peek
        self.peek_node = None
        self.peek_start_time = 0
        # Không reset peek_mode_active - giữ trạng thái toggle
        
        # Clear animations
        if hasattr(self, 'animation_manager'):
            self.animation_manager.clear()
        
        # Reset face state to get new random face
        self._last_face_state = None
        self._current_face = None
        self._last_mouse_down = False
        self._game_over_face_set = False
        
        # Reset mouse state for face animation
        self.mouse_down = False
        
        mines = self.generate_mine_matrix()  # regenerates mines
        self.revealed_count = 0
        self.reset_timer()  # Reset timer for new game

        # traverse board and set values according to new mines
        for (r, c), node in self.enum_all_coords():
            node.unreveal()
            node.value = True if mines[r][c] is True else 0
            # Clear exploded flag
            if hasattr(node, 'exploded'):
                node.exploded = False

        # traverse board and count mines
        self.generate_mine_counts()

    def reset_game(self):
        """ Sets all tiles back to unrevealed but doesn't regenerate game board values. """
        self.revealed_count = 0
        self.reset_timer()  # Reset timer
        
        # Reset mouse state for face animation
        self.mouse_down = False
        
        for node in self.loop_all_nodes():
            node.unreveal()

    def generate_empty_drop(self, node: Node, max_attempts: int = 1000):
        """Regenerates board until given node is an empty spot. 
        
        Args:
            node: The node that should become empty
            max_attempts: Maximum regeneration attempts before giving up
            
        Returns:
            The updated node reference (empty cell)
        """
        row, col = node.get_coord()
        
        # Try to find empty cell
        for attempt in range(max_attempts):
            node = self.board[row][col]
            
            if node.is_empty():
                return node
            
            # Not empty yet, regenerate
            self.new_game()
            node = self.board[row][col]
        
        # Failed to find empty cell after max attempts
        print(f"⚠️  WARNING: Can't find empty cell at ({row}, {col}) after {max_attempts} attempts!")
        print(f"   Board: {self.rows}x{self.cols}, Mine spawn: {self.mine_spawn}")
        
        # Reduce mine spawn and try one more time
        if self.mine_spawn > 0.3:
            original_spawn = self.mine_spawn
            self.mine_spawn = 0.3  # Reduce to 30%
            print(f"   Reducing mine spawn from {original_spawn:.2f} to {self.mine_spawn:.2f}")
            self.new_game()
            node = self.board[row][col]
            
            if node.is_empty():
                print(f"   ✅ Found empty cell with reduced mine spawn!")
                return node
        
        # Still not empty - use fallback strategy
        print(f"   ⚠️  Using fallback: Finding ANY empty cell on board...")
        
        # Find any empty cell on board
        for r in range(self.rows):
            for c in range(self.cols):
                test_node = self.board[r][c]
                if test_node.is_empty():
                    print(f"   ✅ Found alternative empty cell at ({r}, {c})")
                    return test_node
        
        # No empty cells at all - this is extremely rare
        # Return the node anyway and let user play (will be harder start)
        print(f"   ❌ NO EMPTY CELLS FOUND! Starting with non-empty cell.")
        return self.board[row][col]

    # functions to handle input clicks (used only in the subclasses user and solver)
    def coord_from_pos(self, pos) -> Tuple[int, int]:
        """Gets the grid coord of node clicked based on position clicked in window.
        
        Args:
            pos: (x, y) mouse position in window
            
        Returns:
            (row, col) board coordinates (may be out of bounds - check with in_bounds())
        """
        x, y = pos
        
        # Apply offset for UI frame and scrolling
        x = x - self.board_offset_x - self.offset_x
        y = y - self.board_offset_y - self.offset_y
        
        # Prevent division by zero (shouldn't happen but defensive programming)
        if self.cell_size <= 0:
            return (0, 0)

        # Calculate row/col (can be negative or > max)
        row = y // self.cell_size
        col = x // self.cell_size

        return (row, col)

    def get_clicked_node(self) -> Optional[Node]:
        """Gets the node clicked based on position in window clicked.
        
        Returns:
            Node at clicked position, or None if click is outside board bounds.
        """
        pos = pygame.mouse.get_pos()  # get mouse position
        coord = self.coord_from_pos(pos)  # convert position to coord
        
        # Validate coord is within bounds
        if not self.in_bounds(*coord):
            return None
        
        return self.get_node(*coord)  # get node at coord
    
    def is_click_on_scrollbar(self, x, y):
        """ Check if click is on scrollbar area. """
        # Check if scrollbar is even showing
        if not self.scrollbar_showing:
            return False
        
        # Check vertical scrollbar (right side - ngoài viewport, inside frame)
        if self.scrollbar_right_space > 0:
            if x >= self.board_offset_x + self.viewport_width:
                return True
        
        # Check horizontal scrollbar (bottom - ngoài viewport, inside frame)
        if self.scrollbar_bottom_space > 0:
            if y >= self.board_offset_y + self.viewport_height:
                return True
        
        return False
    
    def is_mouse_over_board(self, pos):
        """Check if mouse position is over the game board area"""
        x, y = pos
        
        # Check if within board viewport boundaries
        if (self.board_offset_x <= x < self.board_offset_x + self.viewport_width and
            self.board_offset_y <= y < self.board_offset_y + self.viewport_height):
            return True
        
        return False
    
    # === EXPLOSION ANIMATION (Bosung-inspired) ===
    
    def start_screen_shake(self, duration_ms=1000, intensity=10):
        """Start screen shake effect when mine explodes"""
        self.screen_shake_active = True
        self.screen_shake_start_time = pygame.time.get_ticks()
        self.screen_shake_duration = duration_ms
        self.screen_shake_intensity = intensity
    
    def update_screen_shake(self):
        """Update screen shake animation"""
        if not self.screen_shake_active:
            self.screen_shake_offset_x = 0
            self.screen_shake_offset_y = 0
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.screen_shake_start_time
        
        if elapsed >= self.screen_shake_duration:
            # Stop shaking
            self.screen_shake_active = False
            self.screen_shake_offset_x = 0
            self.screen_shake_offset_y = 0
        else:
            # Calculate shake with decreasing intensity
            progress = elapsed / self.screen_shake_duration
            current_intensity = self.screen_shake_intensity * (1 - progress)
            
            # Random shake offset
            import random
            self.screen_shake_offset_x = random.randint(-int(current_intensity), int(current_intensity))
            self.screen_shake_offset_y = random.randint(-int(current_intensity), int(current_intensity))
    
    def start_shockwave(self, node: Node, max_radius=None):
        """Start shockwave animation from exploded mine"""
        self.shockwave_active = True
        self.shockwave_start_time = pygame.time.get_ticks()
        self.shockwave_duration = 1000  # 1 second
        
        # Center position on screen
        row, col = node.get_coord()
        cell_x = col * self.cell_size - self.offset_x + self.board_offset_x
        cell_y = row * self.cell_size - self.offset_y + self.board_offset_y
        self.shockwave_center = (cell_x + self.cell_size // 2, cell_y + self.cell_size // 2)
        
        # Max radius - expand across viewport
        if max_radius is None:
            max_radius = max(self.viewport_width, self.viewport_height)
        self.shockwave_max_radius = max_radius
        self.shockwave_radius = 0
    
    def update_shockwave(self):
        """Update shockwave animation"""
        if not self.shockwave_active:
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.shockwave_start_time
        
        if elapsed >= self.shockwave_duration:
            # Stop shockwave
            self.shockwave_active = False
            self.shockwave_radius = 0
        else:
            # Expand shockwave
            progress = elapsed / self.shockwave_duration
            self.shockwave_radius = self.shockwave_max_radius * progress
    
    def draw_shockwave(self):
        """Draw shockwave effect overlay"""
        if not self.shockwave_active or self.shockwave_radius <= 0:
            return
        
        # Create semi-transparent overlay
        overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
        
        # Draw expanding ring
        center_x, center_y = self.shockwave_center
        radius = int(self.shockwave_radius)
        
        # Multiple rings for effect
        for i in range(3):
            ring_radius = radius - i * 20
            if ring_radius > 0:
                # Decreasing alpha for fade effect
                alpha = int(255 * (1 - self.shockwave_radius / self.shockwave_max_radius) * (1 - i * 0.3))
                alpha = max(0, min(255, alpha))
                
                # Draw ring (circle with no fill)
                color = (255, 200, 100, alpha)  # Orange/yellow explosion color
                pygame.draw.circle(overlay, color, (center_x, center_y), ring_radius, 3)
        
        # Blit overlay
        self.window.blit(overlay, (0, 0))
    
    def is_click_on_exit_button(self, pos):
        """Check if click is on Exit button (delegated to button_manager)"""
        return self.button_manager.is_click_on_exit_button(pos)
    
    def is_click_on_refresh_button(self, pos):
        """Check if click is on Refresh button (delegated to button_manager)"""
        return self.button_manager.is_click_on_refresh_button(pos)
    
    def is_click_on_save_button(self, pos):
        """Check if click is on Save button (delegated to button_manager)"""
        return self.button_manager.is_click_on_save_button(pos)
    
    def is_click_on_hint_button(self, pos):
        """Kiểm tra click vào nút Hint (delegated to button_manager)"""
        return self.button_manager.is_click_on_hint_button(pos)
    
    def is_click_on_peek_button(self, pos):
        """Kiểm tra click vào nút Peek (delegated to button_manager)"""
        return self.button_manager.is_click_on_peek_button(pos)
    
    def is_click_on_sound_button(self, pos):
        """Kiểm tra click vào nút Sound (delegated to button_manager)"""
        return self.button_manager.is_click_on_sound_button(pos)
    
    def start_timer(self):
        """ Start the game timer on first move. """
        if not self.game_started:
            self.start_time = time.time()
            self.game_started = True
            self.game_over = False
    
    def stop_timer(self):
        """ Stop the timer when game ends. """
        self.game_over = True
    
    def reset_timer(self):
        """ Reset timer for new game. """
        self.start_time = None
        self.elapsed_time = 0
        self.game_started = False
        self.game_over = False
    
    def get_hint(self):
        """ Get a hint using solver logic. Returns (node, action) where action is 'reveal' or 'flag'. """
        # Clear previous hint
        self.hint_node = None
        self.hint_action = None
        
        # Only provide hints in classic mode when game is started and not over
        if self.color_scheme != 'classic' or not self.game_started or self.game_over:
            return None, None
        
        # Look through all revealed chain nodes
        for node in self.loop_all_nodes():
            if node.is_revealed() and node.is_chain():
                # Count surrounding unrevealed tiles and flags
                unrevealed_nodes = []
                flag_count = 0
                
                for adj in self.adjacent_nodes(node):
                    if adj.is_flagged():
                        flag_count += 1
                    elif adj.is_unrevealed():
                        unrevealed_nodes.append(adj)
                
                unrevealed_count = len(unrevealed_nodes)
                mines_left = node.value - flag_count
                
                # If mines_left == unrevealed_count, all unrevealed are mines -> suggest flag
                if mines_left == unrevealed_count and mines_left > 0:
                    # Return first unrevealed node as hint to flag
                    self.hint_node = unrevealed_nodes[0]
                    self.hint_action = 'flag'
                    self.hint_blink_time = time.time()
                    print(f"💡 Hint: Flag at ({self.hint_node.row}, {self.hint_node.col})")
                    return self.hint_node, 'flag'
                
                # If mines_left == 0, all unrevealed are safe -> suggest reveal
                elif mines_left == 0 and unrevealed_count > 0:
                    # Return first unrevealed node as hint to reveal
                    self.hint_node = unrevealed_nodes[0]
                    self.hint_action = 'reveal'
                    self.hint_blink_time = time.time()
                    print(f"💡 Hint: Reveal at ({self.hint_node.row}, {self.hint_node.col})")
                    return self.hint_node, 'reveal'
        
        # No hints available
        print("💡 No hints available - you may need to guess!")
        self.show_notification("No safe moves found!")
        return None, None
    
    def toggle_peek_mode(self):
        """Toggle peek mode on/off (chỉ cho classic mode)"""
        if self.color_scheme != 'classic':
            return
        
        self.peek_mode_active = not self.peek_mode_active
        if not self.peek_mode_active:
            # Tắt peek mode - ẩn peek node
            self.peek_node = None
            self.peek_start_time = 0
            print("👁️  Peek mode OFF")
            self.show_notification("Peek mode OFF")
        else:
            print("👁️  Peek mode ON - Click on a cell to peek")
            self.show_notification("Peek mode ON - Click a cell to peek!")
        self.draw()
    
    def peek_cell(self, node):
        """Peek vào một cell - hiển thị tạm thời nội dung của cell
        
        Args:
            node: Node cần peek
        """
        if not self.peek_mode_active:
            return
        
        if node.is_revealed():
            # Không peek cell đã reveal
            return
        
        if node.is_flagged():
            # Không peek cell đã flag
            return
        
        # Set peek node và thời gian
        self.peek_node = node
        self.peek_start_time = time.time()
        print(f"👁️  Peeking cell at ({node.row}, {node.col})")
        
        # Hiển thị thông tin peek
        if node.is_mine():
            peek_info = "💣 MINE!"
        elif not node.is_empty():
            peek_info = f"Number: {node.value}"
        else:
            peek_info = "Empty"
        print(f"   Content: {peek_info}")
        
        self.draw()
    
    # === SAVE/LOAD FUNCTIONS ===
    def save_game(self, save_name=None):
        """ Save current game state to JSON file. 
        If game was loaded from a save, updates that save instead of creating new one. """
        if self.color_scheme != 'classic':
            print("⚠️  Save is only available for Classic mode")
            return False
        
        # ===== GIẢI PHÁP A: Update save gốc thay vì tạo mới =====
        # If this game was loaded from a save, update that save instead of creating new one
        if self.loaded_from_save and self.loaded_save_index is not None:
            print(f"💾 Updating existing save at index #{self.loaded_save_index}...")
            success = self.save_game_to_index(self.loaded_save_index)
            if success:
                self.save_was_updated = True
                self.show_notification("💾 Đã Cập Nhật Save!")
                print(f"✅ Save #{self.loaded_save_index} updated successfully")
            else:
                self.show_notification("❌ Lỗi khi cập nhật save!")
                print(f"❌ Failed to update save #{self.loaded_save_index}")
            return success
        # ===== KẾT THÚC GIẢI PHÁP A =====
        
        # Mark that save was updated (user saved the game)
        self.save_was_updated = True
        
        # Create saves directory if not exists
        saves_dir = get_resource_path('saves')
        os.makedirs(saves_dir, exist_ok=True)
        
        # Generate save name if not provided
        if not save_name:
            save_name = f"save_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Collect game state
        game_state = {
            'save_name': save_name,
            'timestamp': datetime.now().isoformat(),
            'rows': self.rows,
            'cols': self.cols,
            'mine_spawn': self.mine_spawn,
            'difficulty_name': self.difficulty_name,  # For ranking system
            'elapsed_time': self.elapsed_time,
            'game_started': self.game_started,
            'game_over': self.game_over,
            'first_drop': getattr(self, 'first_drop', None),
            'board': [],
            'revealed_states': []
        }
        
        # Save board state
        for row in self.board:
            row_data = []
            for node in row:
                node_data = {
                    'value': node.value if not node.is_mine() else True,
                    'state': 'REVEALED' if node.state == self.REVEALED else
                            'FLAG' if node.state == self.FLAG else
                            'UNREVEALED'
                }
                row_data.append(node_data)
            game_state['board'].append(row_data)
        
        # Load existing saves
        saves_file = os.path.join(saves_dir, 'saves.json')
        try:
            with open(saves_file, 'r') as f:
                all_saves = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            all_saves = []
        
        # Add new save (keep last 10 saves)
        all_saves.append(game_state)
        all_saves = all_saves[-10:]  # Keep only last 10 saves
        
        # Save to file với error handling
        try:
            with open(saves_file, 'w') as f:
                json.dump(all_saves, f, indent=2)
            
            print(f"💾 Đã lưu game: {save_name}")
            
            # Show notification
            self.show_notification("💾 Đã Lưu Game Thành Công!")
            
            # Mark that save was updated
            self.save_was_updated = True
            
            return True
        except IOError as e:
            print(f"❌ Lỗi khi ghi file save: {e}")
            self.show_notification(f"❌ Không thể lưu: {str(e)[:30]}")
            return False
        except Exception as e:
            print(f"❌ Lỗi không xác định khi lưu: {e}")
            self.show_notification("❌ Lỗi khi lưu game!")
            return False
    
    def save_game_to_index(self, save_index):
        """ Update existing save at specific index (for auto-save). """
        try:
            saves_dir = get_resource_path('saves')
            saves_file = os.path.join(saves_dir, 'saves.json')
            
            if not os.path.exists(saves_file):
                return False
            
            # Load existing saves
            with open(saves_file, 'r') as f:
                all_saves = json.load(f)
            
            if save_index >= len(all_saves):
                return False
            
            # Get original save name
            original_save = all_saves[save_index]
            save_name = original_save['save_name']
            
            # Create updated game state
            game_state = {
                'save_name': save_name,
                'timestamp': datetime.now().isoformat(),
                'rows': self.rows,
                'cols': self.cols,
                'mine_spawn': self.mine_spawn,
                'difficulty_name': self.difficulty_name,  # For ranking system
                'elapsed_time': self.elapsed_time,
                'game_started': self.game_started,
                'game_over': self.game_over,
                'first_drop': getattr(self, 'first_drop', None),
                'board': [],
                'revealed_states': []
            }
            
            # Save board state
            for row in self.board:
                row_data = []
                for node in row:
                    node_data = {
                        'value': node.value if not node.is_mine() else True,
                        'state': 'REVEALED' if node.state == self.REVEALED else
                                'FLAG' if node.state == self.FLAG else
                                'UNREVEALED'
                    }
                    row_data.append(node_data)
                game_state['board'].append(row_data)
            
            # Update save at index
            all_saves[save_index] = game_state
            
            # Save back to file
            with open(saves_file, 'w') as f:
                json.dump(all_saves, f, indent=2)
            
            # Mark that save was updated
            self.save_was_updated = True
            
            print(f"💾 Updated save: {save_name}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update save: {e}")
            return False
    
    def load_game(self, save_index=-1):
        """ Load game state from JSON file. 
        save_index: -1 for latest, or specific index """
        saves_file = get_resource_path(os.path.join('saves', 'saves.json'))
        
        try:
            with open(saves_file, 'r') as f:
                all_saves = json.load(f)
            
            if not all_saves:
                print("⚠️  No saved games found")
                return False
            
            # Get save
            game_state = all_saves[save_index]
            
            # Restore game dimensions
            self.rows = game_state['rows']
            self.cols = game_state['cols']
            self.mine_spawn = game_state['mine_spawn']
            self.area = self.rows * self.cols
            
            # Restore difficulty name for ranking
            self.difficulty_name = game_state.get('difficulty_name', None)
            
            # Restore timer
            self.elapsed_time = game_state['elapsed_time']
            self.game_started = game_state['game_started']
            self.game_over = game_state['game_over']
            
            if self.game_started and not self.game_over:
                self.start_time = time.time() - self.elapsed_time
            
            # Restore first_drop
            if game_state.get('first_drop'):
                self.first_drop = tuple(game_state['first_drop'])
            
            # Rebuild board
            self.board = []
            self.revealed_count = 0
            
            for r, row_data in enumerate(game_state['board']):
                row = []
                for c, node_data in enumerate(row_data):
                    node = Node(self, r, c, node_data['value'])
                    
                    # Restore state
                    if node_data['state'] == 'REVEALED':
                        node.state = self.REVEALED
                        if not node.is_mine():
                            self.revealed_count += 1
                    elif node_data['state'] == 'FLAG':
                        node.state = self.FLAG
                    else:
                        node.state = self.UNREVEALED
                    
                    row.append(node)
                self.board.append(row)
            
            # Count mines
            self.mine_count = sum(1 for node in self.loop_all_nodes() if node.is_mine())
            
            # Mark as loaded from save
            self.loaded_from_save = True
            self.loaded_save_index = save_index
            self.save_was_updated = False  # Reset flag
            
            print(f"📂 Loaded save: {game_state['save_name']}")
            return True
            
        except (FileNotFoundError, json.JSONDecodeError, IndexError, KeyError) as e:
            print(f"❌ Failed to load save: {e}")
            return False
    
    def get_saved_games(self):
        """ Get list of all saved games. """
        saves_file = get_resource_path(os.path.join('saves', 'saves.json'))
        try:
            with open(saves_file, 'r') as f:
                all_saves = json.load(f)
            return all_saves
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def delete_save(self, save_index):
        """Xóa save theo index"""
        saves_file = get_resource_path(os.path.join('saves', 'saves.json'))
        try:
            with open(saves_file, 'r') as f:
                all_saves = json.load(f)
            
            if 0 <= save_index < len(all_saves):
                deleted_save = all_saves.pop(save_index)
                
                # Save updated list với error handling
                try:
                    with open(saves_file, 'w') as f:
                        json.dump(all_saves, f, indent=2)
                    
                    print(f"🗑️  Đã xóa save: {deleted_save['save_name']}")
                    return True
                except IOError as e:
                    print(f"❌ Lỗi khi ghi file sau khi xóa: {e}")
                    return False
            else:
                print(f"❌ Index save không hợp lệ: {save_index}")
                return False
                
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"❌ Lỗi khi đọc file saves: {e}")
            return False
        except Exception as e:
            print(f"❌ Lỗi không xác định khi xóa save: {e}")
            return False
    
    def auto_save_or_delete_on_exit(self):
        """ Auto-save if user played, or delete if not played at all. """
        
        # Only auto-save/delete for Classic mode
        if self.color_scheme != 'classic':
            print(f"ℹ️  Not Classic mode, no auto-save")
            return False
        
        # Case 1: New Classic game (not loaded) - auto-save if playing
        if not self.loaded_from_save or self.loaded_save_index is None:
            if self.game_started and not self.game_over:
                print(f"💾 Auto-saving NEW game progress before exit...")
                success = self.save_game()
                if success:
                    print(f"✅ New game progress saved!")
                return success
            else:
                print(f"ℹ️  New game not started or already over, no auto-save")
                return False
        
        # Case 2: Loaded game - must have valid index
        print(f"🔍 This is a LOADED game (index={self.loaded_save_index})")
        
        if self.save_was_updated:
            print(f"ℹ️  User already saved manually")
            return False
        
        # If game started but not over yet → update existing save
        if self.game_started and not self.game_over:
            print(f"💾 Auto-UPDATING save at index {self.loaded_save_index}...")
            success = self.save_game_to_index(self.loaded_save_index)
            if success:
                print(f"✅ Loaded game progress updated!")
            return success
        
        # If game over (win/loss) or never started → delete old save
        elif self.game_over or not self.game_started:
            print(f"🗑️  Auto-deleting {'completed' if self.game_over else 'unused'} save...")
            success = self.delete_save(self.loaded_save_index)
            if success:
                self.loaded_from_save = False
                self.loaded_save_index = None
            return success
        
        return False
    
    def show_notification(self, text):
        """ Show a temporary notification message on screen. """
        self.notification_text = text
        self.notification_time = time.time()
    
    def draw_notification(self):
        """ Draw notification if active. """
        if self.notification_text and time.time() - self.notification_time < self.notification_duration:
            # Calculate fade effect
            elapsed = time.time() - self.notification_time
            alpha_factor = 1.0 - (elapsed / self.notification_duration)
            
            # Notification background
            notif_width = 400
            notif_height = 80
            notif_x = (self.actual_win_width - notif_width) // 2
            notif_y = self.actual_win_height - 150
            
            notif_rect = pygame.Rect(notif_x, notif_y, notif_width, notif_height)
            
            # Create semi-transparent surface
            notif_surface = pygame.Surface((notif_width, notif_height), pygame.SRCALPHA)
            
            # Background with fade
            bg_alpha = int(230 * alpha_factor)
            bg_color = (40, 40, 40, bg_alpha)
            pygame.draw.rect(notif_surface, bg_color, notif_surface.get_rect(), border_radius=15)
            
            # Border
            border_alpha = int(255 * alpha_factor)
            border_color = (100, 200, 100, border_alpha)
            pygame.draw.rect(notif_surface, border_color, notif_surface.get_rect(), width=3, border_radius=15)
            
            # Text
            text_alpha = int(255 * alpha_factor)
            font = self.get_font( 36)
            text_surf = font.render(self.notification_text, True, WHITE)
            
            # Apply alpha to text
            text_with_alpha = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
            text_with_alpha.fill((255, 255, 255, text_alpha))
            text_surf.blit(text_with_alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            text_rect = text_surf.get_rect(center=(notif_width // 2, notif_height // 2))
            notif_surface.blit(text_surf, text_rect)
            
            # Blit to main window
            self.window.blit(notif_surface, notif_rect)
        elif self.notification_text and time.time() - self.notification_time >= self.notification_duration:
            # Clear notification after duration
            self.notification_text = None
    
    # === RANKING SYSTEM ===
    def get_ranking_file(self):
        """ Get path to ranking JSON file. """
        save_dir = get_resource_path('saves')
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        return os.path.join(save_dir, 'rankings.json')
    
    def load_rankings(self):
        """ Load rankings from JSON file. 
        Returns dict with keys: 'easy', 'medium', 'hard', each containing list of {'name': str, 'time': float} """
        ranking_file = self.get_ranking_file()
        
        # Default structure
        default_rankings = {
            'easy': [],
            'medium': [],
            'hard': []
        }
        
        if not os.path.exists(ranking_file):
            return default_rankings
        
        try:
            with open(ranking_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Ensure all difficulty keys exist
                for difficulty in ['easy', 'medium', 'hard']:
                    if difficulty not in data:
                        data[difficulty] = []
                return data
        except Exception as e:
            print(f"❌ Error loading rankings: {e}")
            return default_rankings
    
    def save_rankings(self, rankings):
        """ Save rankings to JSON file. """
        ranking_file = self.get_ranking_file()
        try:
            with open(ranking_file, 'w', encoding='utf-8') as f:
                json.dump(rankings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Error saving rankings: {e}")
            return False
    
    def check_if_top_10(self, time_seconds):
        """ Check if a time qualifies for top 10 in current difficulty.
        Returns True if qualifies, False otherwise. """
        if not self.difficulty_name or self.color_scheme != 'classic':
            return False
        
        rankings = self.load_rankings()
        difficulty_ranks = rankings.get(self.difficulty_name, [])
        
        # If less than 10 entries, always qualifies
        if len(difficulty_ranks) < 10:
            return True
        
        # Check if time is better than the 10th place
        if len(difficulty_ranks) >= 10:
            tenth_place_time = difficulty_ranks[9]['time']
            return time_seconds < tenth_place_time
        
        return False
    
    def add_to_rankings(self, player_name, time_seconds):
        """ Add a new ranking entry and save. """
        if not self.difficulty_name or self.color_scheme != 'classic':
            return False
        
        rankings = self.load_rankings()
        difficulty_ranks = rankings.get(self.difficulty_name, [])
        
        # Add new entry
        new_entry = {
            'name': player_name,
            'time': time_seconds,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        difficulty_ranks.append(new_entry)
        
        # Sort by time (ascending)
        difficulty_ranks.sort(key=lambda x: x['time'])
        
        # Keep only top 10
        difficulty_ranks = difficulty_ranks[:10]
        
        # Update rankings
        rankings[self.difficulty_name] = difficulty_ranks
        
        # Save to file
        success = self.save_rankings(rankings)
        if success:
            print(f"🏆 Added {player_name} to {self.difficulty_name} rankings with time {time_seconds}s")
        return success
    
    def show_name_input_dialog(self):
        """Hiển thị dialog để người chơi nhập tên cho ranking với bàn phím ảo.
        Returns: tên người chơi hoặc None nếu hủy."""
        print("🎉 Chúc mừng! Bạn đã vào top 10!")
        
        # Constants cho name validation
        MAX_NAME_LENGTH = 20
        MIN_NAME_LENGTH = 1
        ALLOWED_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -_")
        
        # Clear ALL animations and notifications
        self.hint_node = None  # Xóa hint highlight
        self.hint_action = None
        self.notification_text = None  # Xóa notification
        self.notification_time = 0
        
        # Dialog dimensions (lớn hơn để vừa keyboard)
        dialog_width = 700
        dialog_height = 450
        dialog_x = (self.actual_win_width - dialog_width) // 2
        dialog_y = (self.actual_win_height - dialog_height) // 2
        
        # Input state
        player_name = ""
        cursor_visible = True
        cursor_timer = 0
        cursor_blink_rate = 30  # frames
        shift_pressed = False  # Track uppercase/lowercase
        
        # Fonts
        title_font = self.get_font( 48)
        input_font = self.get_font( 42)
        hint_font = self.get_font( 24)
        key_font = self.get_font( 28)
        
        # Virtual keyboard layout
        keyboard_rows = [
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M']
        ]
        
        # Special buttons
        special_buttons = {
            'SHIFT': {'text': '⇧ Shift', 'width': 80},
            'SPACE': {'text': 'Space', 'width': 150},
            'BACK': {'text': '⌫', 'width': 80},
            'ENTER': {'text': '✓ OK', 'width': 80},
            'CANCEL': {'text': '✗ Skip', 'width': 80}
        }
        
        # Draw static background ONCE before loop (without notifications)
        # Draw UI frame
        self.draw_ui_frame()
        self.draw_top_bar()
        self.draw_bottom_bar()
        
        # Set clipping area for board
        clip_rect = pygame.Rect(
            self.board_offset_x,
            self.board_offset_y,
            self.viewport_width,
            self.viewport_height
        )
        self.window.set_clip(clip_rect)
        
        # Draw all nodes WITHOUT calling draw() to avoid notifications
        for node in self.loop_all_nodes():
            if node.is_revealed():
                self.draw_revealed(node)
            else:
                self.draw_unrevealed(node)
        
        # Remove clipping
        self.window.set_clip(None)
        
        # Draw scrollbars
        self.draw_scrollbars()
        
        # Update display once
        pygame.display.flip()
        
        # Create a static background snapshot
        background_snapshot = self.window.copy()
        
        # Make sure window has focus
        pygame.display.flip()  # Update display
        pygame.event.pump()     # Process event queue
        
        running = True
        clock = pygame.time.Clock()
        
        print("⌨️  Virtual keyboard ready - Click to type!")
        
        while running:
            clock.tick(60)
            cursor_timer += 1
            if cursor_timer >= cursor_blink_rate:
                cursor_visible = not cursor_visible
                cursor_timer = 0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    print("❌ Window closed during name input")
                    pygame.quit()
                    sys.exit()
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    
                    # Check keyboard button clicks
                    key_width = 50
                    key_height = 40
                    key_spacing = 5
                    keyboard_y = dialog_y + 180
                    
                    # Check letter/number rows
                    for row_idx, row in enumerate(keyboard_rows):
                        row_y = keyboard_y + row_idx * (key_height + key_spacing)
                        # Center the row
                        row_width = len(row) * key_width + (len(row) - 1) * key_spacing
                        start_x = dialog_x + (dialog_width - row_width) // 2
                        
                        for key_idx, key in enumerate(row):
                            key_x = start_x + key_idx * (key_width + key_spacing)
                            key_rect = pygame.Rect(key_x, row_y, key_width, key_height)
                            
                            if key_rect.collidepoint(mouse_x, mouse_y):
                                # Add character với validation
                                char = key if not shift_pressed or key.isdigit() else key.lower()
                                if len(player_name) < MAX_NAME_LENGTH and char in ALLOWED_CHARS:
                                    player_name += char
                                    print(f"⌨️  Clicked '{char}' → '{player_name}'")
                                elif char not in ALLOWED_CHARS:
                                    print(f"⚠️  Ký tự '{char}' không được phép")
                                break
                    
                    # Check special buttons (bottom row)
                    special_y = keyboard_y + len(keyboard_rows) * (key_height + key_spacing)
                    special_x = dialog_x + 30
                    
                    # Shift button
                    shift_rect = pygame.Rect(special_x, special_y, special_buttons['SHIFT']['width'], key_height)
                    if shift_rect.collidepoint(mouse_x, mouse_y):
                        shift_pressed = not shift_pressed
                        print(f"⇧ Shift: {'ON (lowercase)' if shift_pressed else 'OFF (UPPERCASE)'}")
                    
                    # Space button
                    special_x += special_buttons['SHIFT']['width'] + key_spacing
                    space_rect = pygame.Rect(special_x, special_y, special_buttons['SPACE']['width'], key_height)
                    if space_rect.collidepoint(mouse_x, mouse_y):
                        if len(player_name) < MAX_NAME_LENGTH and len(player_name) > 0:  # Không cho space ở đầu
                            player_name += ' '
                            print(f"⌨️  Space → '{player_name}'")
                    
                    # Backspace button
                    special_x += special_buttons['SPACE']['width'] + key_spacing
                    back_rect = pygame.Rect(special_x, special_y, special_buttons['BACK']['width'], key_height)
                    if back_rect.collidepoint(mouse_x, mouse_y):
                        if len(player_name) > 0:
                            player_name = player_name[:-1]
                            print(f"⌫ Backspace → '{player_name}'")
                    
                    # Enter button
                    special_x += special_buttons['BACK']['width'] + key_spacing
                    enter_rect = pygame.Rect(special_x, special_y, special_buttons['ENTER']['width'], key_height)
                    if enter_rect.collidepoint(mouse_x, mouse_y):
                        final_name = player_name.strip()
                        # Validate: phải có ít nhất MIN_NAME_LENGTH ký tự (không tính space)
                        if len(final_name) >= MIN_NAME_LENGTH:
                            # Lọc bỏ ký tự không hợp lệ (nếu có)
                            final_name = ''.join(c for c in final_name if c in ALLOWED_CHARS)
                            if len(final_name) >= MIN_NAME_LENGTH:
                                print(f"✅ Đã nhập: '{final_name}'")
                                return final_name
                        # Tên rỗng hoặc không hợp lệ
                        print("✅ Nhập tên rỗng → Anonymous")
                        return "Anonymous"
                    
                    # Cancel button
                    special_x += special_buttons['ENTER']['width'] + key_spacing
                    cancel_rect = pygame.Rect(special_x, special_y, special_buttons['CANCEL']['width'], key_height)
                    if cancel_rect.collidepoint(mouse_x, mouse_y):
                        print("❌ Cancelled")
                        return None
            
            # Use static background snapshot
            self.window.blit(background_snapshot, (0, 0))
            
            # Draw semi-transparent overlay
            overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.window.blit(overlay, (0, 0))
            
            # Draw dialog box
            dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)
            
            # Background
            pygame.draw.rect(self.window, (50, 50, 50), dialog_rect, border_radius=15)
            pygame.draw.rect(self.window, (200, 180, 100), dialog_rect, width=4, border_radius=15)
            
            # Title
            title_text = title_font.render("🏆 TOP 10!", True, (255, 215, 0))
            title_rect = title_text.get_rect(centerx=dialog_x + dialog_width // 2, top=dialog_y + 20)
            self.window.blit(title_text, title_rect)
            
            # Hint text
            time_str = f"{int(self.elapsed_time // 60):02d}:{int(self.elapsed_time % 60):02d}"
            hint_text = hint_font.render(f"Your time: {time_str} - Click keys to type:", True, WHITE)
            hint_rect = hint_text.get_rect(centerx=dialog_x + dialog_width // 2, top=dialog_y + 70)
            self.window.blit(hint_text, hint_rect)
            
            # Input box (with highlight to show it's active)
            input_box_rect = pygame.Rect(dialog_x + 30, dialog_y + 120, dialog_width - 60, 50)
            pygame.draw.rect(self.window, (40, 40, 40), input_box_rect, border_radius=8)
            # Glowing border to show it's active
            border_color = (255, 215, 0) if cursor_visible else (200, 180, 100)
            pygame.draw.rect(self.window, border_color, input_box_rect, width=3, border_radius=8)
            
            # Input text with cursor
            display_text = player_name
            if cursor_visible and len(player_name) < 20:
                display_text += "|"
            
            if len(player_name) == 0:
                # Show placeholder
                placeholder = input_font.render("Click keyboard below...", True, (120, 120, 120))
                placeholder_rect = placeholder.get_rect(left=input_box_rect.left + 15, centery=input_box_rect.centery)
                self.window.blit(placeholder, placeholder_rect)
            else:
                # Show player name (bright white)
                input_text_surf = input_font.render(display_text, True, (255, 255, 255))
                input_text_rect = input_text_surf.get_rect(left=input_box_rect.left + 15, centery=input_box_rect.centery)
                self.window.blit(input_text_surf, input_text_rect)
            
            # Draw virtual keyboard
            key_width = 50
            key_height = 40
            key_spacing = 5
            keyboard_y = dialog_y + 180
            
            # Draw letter/number rows
            for row_idx, row in enumerate(keyboard_rows):
                row_y = keyboard_y + row_idx * (key_height + key_spacing)
                # Center the row
                row_width = len(row) * key_width + (len(row) - 1) * key_spacing
                start_x = dialog_x + (dialog_width - row_width) // 2
                
                for key_idx, key in enumerate(row):
                    key_x = start_x + key_idx * (key_width + key_spacing)
                    key_rect = pygame.Rect(key_x, row_y, key_width, key_height)
                    
                    # Button background (3D effect)
                    pygame.draw.rect(self.window, (80, 80, 80), key_rect, border_radius=5)
                    pygame.draw.rect(self.window, (120, 120, 120), key_rect, width=2, border_radius=5)
                    
                    # Button text
                    char = key if not shift_pressed or key.isdigit() else key.lower()
                    key_text = key_font.render(char, True, WHITE)
                    key_text_rect = key_text.get_rect(center=key_rect.center)
                    self.window.blit(key_text, key_text_rect)
            
            # Draw special buttons (bottom row)
            special_y = keyboard_y + len(keyboard_rows) * (key_height + key_spacing)
            special_x = dialog_x + 30
            
            # Shift button
            shift_rect = pygame.Rect(special_x, special_y, special_buttons['SHIFT']['width'], key_height)
            shift_color = (100, 150, 100) if shift_pressed else (80, 80, 80)
            pygame.draw.rect(self.window, shift_color, shift_rect, border_radius=5)
            pygame.draw.rect(self.window, (120, 120, 120), shift_rect, width=2, border_radius=5)
            shift_text = key_font.render(special_buttons['SHIFT']['text'], True, WHITE)
            self.window.blit(shift_text, shift_text.get_rect(center=shift_rect.center))
            
            # Space button
            special_x += special_buttons['SHIFT']['width'] + key_spacing
            space_rect = pygame.Rect(special_x, special_y, special_buttons['SPACE']['width'], key_height)
            pygame.draw.rect(self.window, (80, 80, 80), space_rect, border_radius=5)
            pygame.draw.rect(self.window, (120, 120, 120), space_rect, width=2, border_radius=5)
            space_text = key_font.render(special_buttons['SPACE']['text'], True, WHITE)
            self.window.blit(space_text, space_text.get_rect(center=space_rect.center))
            
            # Backspace button
            special_x += special_buttons['SPACE']['width'] + key_spacing
            back_rect = pygame.Rect(special_x, special_y, special_buttons['BACK']['width'], key_height)
            pygame.draw.rect(self.window, (100, 60, 60), back_rect, border_radius=5)
            pygame.draw.rect(self.window, (150, 80, 80), back_rect, width=2, border_radius=5)
            back_text = key_font.render(special_buttons['BACK']['text'], True, WHITE)
            self.window.blit(back_text, back_text.get_rect(center=back_rect.center))
            
            # Enter button
            special_x += special_buttons['BACK']['width'] + key_spacing
            enter_rect = pygame.Rect(special_x, special_y, special_buttons['ENTER']['width'], key_height)
            pygame.draw.rect(self.window, (60, 120, 60), enter_rect, border_radius=5)
            pygame.draw.rect(self.window, (80, 180, 80), enter_rect, width=2, border_radius=5)
            enter_text = key_font.render(special_buttons['ENTER']['text'], True, WHITE)
            self.window.blit(enter_text, enter_text.get_rect(center=enter_rect.center))
            
            # Cancel button
            special_x += special_buttons['ENTER']['width'] + key_spacing
            cancel_rect = pygame.Rect(special_x, special_y, special_buttons['CANCEL']['width'], key_height)
            pygame.draw.rect(self.window, (120, 60, 60), cancel_rect, border_radius=5)
            pygame.draw.rect(self.window, (180, 80, 80), cancel_rect, width=2, border_radius=5)
            cancel_text = key_font.render(special_buttons['CANCEL']['text'], True, WHITE)
            self.window.blit(cancel_text, cancel_text.get_rect(center=cancel_rect.center))
            
            pygame.display.flip()
        
        return None
    
    # === SCROLL/CAMERA FUNCTIONS ===
    def scroll(self, dx, dy):
        """ Scroll the view by dx, dy pixels. """
        self.offset_x += dx
        self.offset_y += dy
        self.clamp_offset()
    
    def clamp_offset(self):
        """ Clamp offset to valid range with some overscroll padding. """
        # Cho phép kéo thêm một chút qua biên (overscroll)
        overscroll_padding = 50  # pixels
        
        # Maximum offset (can't scroll beyond board)
        max_offset_x = max(0, self.win_width - self.viewport_width) + overscroll_padding
        max_offset_y = max(0, self.win_height - self.viewport_height) + overscroll_padding
        
        # Clamp to range [-overscroll_padding, max]
        self.offset_x = max(-overscroll_padding, min(self.offset_x, max_offset_x))
        self.offset_y = max(-overscroll_padding, min(self.offset_y, max_offset_y))
    
    def start_drag(self, pos):
        """ Start dragging the view. """
        self.dragging = True
        self.drag_start_pos = pos
        self.drag_start_offset = (self.offset_x, self.offset_y)
    
    def update_drag(self, pos):
        """ Update drag position. """
        if self.dragging:
            dx = self.drag_start_pos[0] - pos[0]
            dy = self.drag_start_pos[1] - pos[1]
            self.offset_x = self.drag_start_offset[0] + dx
            self.offset_y = self.drag_start_offset[1] + dy
            self.clamp_offset()
    
    def end_drag(self):
        """ End dragging. """
        self.dragging = False

    # === HELPER FUNCTIONS ===
    def gen_matrix(self, default=None) -> list[list]:
        """ Generates a 2D array the size of the board consisting of the given default value. """
        nested_arr = [] if default is None else [default]*self.cols
        return [nested_arr for _ in range(self.rows)]

    def get_node(self, r: int, c: int) -> Node:
        """ Returns the node at the given coord. """
        return self.board[r][c]

    def adjacent_coords(self, r: int, c: int) -> Generator[Coord, None, None]:
        """ Returns the coords adjacent to the given coord. """
        for offset in ADJACENT_COORDS:
            adj_coord = self.offset_coord((r, c), offset)
            if self.bounds(*adj_coord) is True:
                yield adj_coord

    def adjacent_nodes(self, node: Node) -> Generator[Node, None, None]:
        """ Generates the nodes adjacent to the given node. """
        for offset in ADJACENT_COORDS:
            adj = self.offset_coord(node.get_coord(), offset)  # gets coord from node and offsets
            # yields adjacent node if it's in bounds
            if self.in_bounds(*adj):
                yield self.get_node(*adj)

    def loop_all_nodes(self) -> Generator[Node, None, None]:
        """ Generator that yields all nodes in the grid (gets rid of need for 2 loops). """
        for r in range(self.rows):
            for c in range(self.cols):
                yield self.get_node(r, c)

    def loop_all_coords(self) -> Generator[Coord, None, None]:
        """ Generator that yields coords of all nodes in the grid (gets rid of need for 2 loops). """
        for r in range(self.rows):
            for c in range(self.cols):
                yield (r, c)

    def enum_all_coords(self) -> Generator[tuple[Coord, Node], None, None]:
        """ Generator that yields coords and node pairs of all nodes in the grid (gets rid of need for 2 loops). """
        for r in range(self.rows):
            for c in range(self.cols):
                yield (r, c), self.get_node(r, c)

    def offset_coord(self, coord: Coord, offset: tuple[int, int]) -> Coord:
        """ Returns a coord offset by the given offset. """
        return tuple(crd + ofst for crd, ofst in zip(coord, offset))

    def in_bounds(self, r: int, c: int) -> bool:
        """ Returns whether the given coord is within bounds. """
        return 0 <= r < self.rows and 0 <= c < self.cols

    # === SOMETHING (GETTERS?) ===
    def is_win(self) -> bool:
        """ Checks if the player won by one of two conditions:
        1. All non-mine cells are revealed (classic win)
        2. All mines are correctly flagged (flag win) """
        
        # Condition 1: Classic win - all non-mine cells revealed
        classic_win = self.area - self.revealed_count == self.mine_count
        
        # Condition 2: Flag win - all mines correctly flagged
        # Count flags and check if all flags are on mines
        flag_count = 0
        all_flags_correct = True
        incorrect_flags = 0
        
        for node in self.loop_all_nodes():
            if node.is_flagged():
                flag_count += 1
                # If flagged node is not a mine, flags are incorrect
                if not node.is_mine():
                    all_flags_correct = False
                    incorrect_flags += 1
        
        # Flag win: all mines are flagged AND no incorrect flags
        flag_win = (flag_count == self.mine_count and all_flags_correct)
        
        # Debug logging
        if flag_count > 0:
            print(f"🏁 Win check: flags={flag_count}/{self.mine_count}, correct={all_flags_correct}, incorrect={incorrect_flags}")
            print(f"   Classic win: {classic_win}, Flag win: {flag_win}")
        
        # Win if either condition is met
        return classic_win or flag_win
    
    def is_loss(self, node: Node = None) -> bool:
        """ Checks if the game is lost (mine revealed).
        If node is provided, checks if that specific node is a mine.
        If no node, checks if any mine has been revealed. """
        if node is not None:
            # Check specific node
            return node.state == self.UNREVEALED and node.value is True
        else:
            # Check if any mine has been revealed (mine state = MINE, not REVEALED)
            for n in self.loop_all_nodes():
                if n.is_mine() and n.state == self.MINE:
                    return True
            return False

    # === PYGAME FUNCTIONS ===
    def update_display(self):
        """ Simple wrapper for pygame.display.update() function. """
        pygame.display.update()

    def draw_flag(self, node: Node):
        """ Draws flag icon - Bosung image or fallback to pygame graphics. """
        # Dùng row/col để tính tọa độ chính xác với cell_size hiện tại
        x = self.get_cell_screen_x(node.col)
        y = self.get_cell_screen_y(node.row)
        center_x = x + self.cell_size // 2
        center_y = y + self.cell_size // 2
        
        # Use Bosung flag image if available
        if self.use_bosung_graphics and hasattr(self, 'cell_images') and 'flag' in self.cell_images:
            img = self.cell_images['flag']
            img_rect = img.get_rect(center=(center_x, center_y))
            self.window.blit(img, img_rect)
            return
        
        # Fallback: Original pygame graphics
        size = self.cell_size // 3
        
        # Chọn màu theo color scheme
        pole_color = (150, 150, 150) if self.color_scheme == 'solver' else BLACK
        flag_color = (200, 120, 120) if self.color_scheme == 'solver' else RED
        
        # Vẽ cột cờ
        pole_width = max(2, size // 10)
        pole_height = int(size * 1.2)
        pygame.draw.rect(self.window, pole_color, 
                        (center_x - pole_width // 2, center_y - pole_height // 2, 
                         pole_width, pole_height))
        
        # Vẽ lá cờ tam giác
        flag_points = [
            (center_x, center_y - pole_height // 2),  # Đỉnh cột
            (center_x + size // 2, center_y - pole_height // 4),  # Đỉnh phải
            (center_x, center_y)  # Đỉnh dưới
        ]
        pygame.draw.polygon(self.window, flag_color, flag_points)

    def draw_number(self, node: Node):
        """ Draws node's number - Bosung image or fallback to text. """
        # Dùng row/col để tính tọa độ chính xác với cell_size hiện tại
        x = self.get_cell_screen_x(node.col)
        y = self.get_cell_screen_y(node.row)
        center_x = x + self.cell_size // 2
        center_y = y + self.cell_size // 2
        
        # Use Bosung number image if available
        if self.use_bosung_graphics and hasattr(self, 'cell_images') and node.value in self.cell_images:
            img = self.cell_images[node.value]
            img_rect = img.get_rect(center=(center_x, center_y))
            self.window.blit(img, img_rect)
            return
        
        # Fallback: Original text rendering
        # Màu cho từng số - điều chỉnh theo color scheme
        if self.color_scheme == 'solver':
            # Solver mode - Màu nhạt hơn nhiều, gần như đơn sắc
            number_colors = {
                1: (100, 120, 160),   # xanh dương nhạt
                2: (100, 140, 100),   # xanh lá nhạt
                3: (180, 100, 100),   # đỏ nhạt
                4: (80, 100, 140),    # xanh navy nhạt
                5: (150, 100, 100),   # đỏ nâu nhạt
                6: (100, 140, 140),   # cyan nhạt
                7: (100, 100, 100),   # xám
                8: (120, 120, 120)    # xám nhạt
            }
        else:
            # Classic mode - Màu sắc cổ điển rõ ràng
            number_colors = {
                1: (0, 0, 255),      # xanh dương
                2: (0, 128, 0),      # xanh lá đậm
                3: (255, 0, 0),      # đỏ
                4: (0, 0, 128),      # xanh navy đậm
                5: (128, 0, 0),      # đỏ nâu
                6: (0, 128, 128),    # cyan/teal
                7: (0, 0, 0),        # đen
                8: (128, 128, 128)   # xám
            }
        
        color = number_colors.get(node.value, (100, 100, 100) if self.color_scheme == 'solver' else (0, 0, 0))
        ptext.draw(str(node.value), 
                   centerx=center_x, 
                   centery=center_y, 
                   fontsize=int(self.cell_size/4*3),
                   color=color)#3:2

    def draw_mine(self, node: Node, is_exploded: bool = False):
        """ Draws mine/bomb icon - Bosung image or fallback to improved pygame graphics.
        
        Args:
            node: The mine node to draw
            is_exploded: True if this is the mine that was clicked (exploded)
        """
        # Dùng row/col để tính tọa độ chính xác với cell_size hiện tại
        x = self.get_cell_screen_x(node.col)
        y = self.get_cell_screen_y(node.row)
        center_x = x + self.cell_size // 2
        center_y = y + self.cell_size // 2
        
        # Draw glow/outline for exploded mine
        if is_exploded or (hasattr(node, 'exploded') and node.exploded):
            # Red glow effect
            glow_radius = int(self.cell_size * 0.45)
            for i in range(3):
                glow_alpha = 100 - i * 30
                glow_surf = pygame.Surface((glow_radius * 2 + i * 4, glow_radius * 2 + i * 4), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 50, 0, glow_alpha), 
                                 (glow_radius + i * 2, glow_radius + i * 2), glow_radius + i * 2)
                self.window.blit(glow_surf, 
                               (center_x - glow_radius - i * 2, center_y - glow_radius - i * 2))
        
        # Use Bosung mine image if available
        if self.use_bosung_graphics and hasattr(self, 'cell_images') and 'mine' in self.cell_images:
            img = self.cell_images['mine']
            
            # Tint red for exploded mine
            if is_exploded or (hasattr(node, 'exploded') and node.exploded):
                # Create tinted version
                tinted = img.copy()
                tinted.fill((255, 100, 100), special_flags=pygame.BLEND_RGB_MULT)
                img = tinted
            
            img_rect = img.get_rect(center=(center_x, center_y))
            self.window.blit(img, img_rect)
            return
        
        # === Improved fallback graphics ===
        # Kích thước bomb chiếm 65% ô
        bomb_size = int(self.cell_size * 0.65)
        radius = bomb_size // 2
        
        # Check if exploded
        exploded = is_exploded or (hasattr(node, 'exploded') and node.exploded)
        
        # Màu sắc - đỏ nếu bom nổ
        if exploded:
            bomb_color = (80, 20, 20)        # Đỏ đậm
            highlight_color = (180, 80, 80)  # Đỏ sáng
            shadow_color = (40, 10, 10)      # Đỏ shadow
            spike_color = (120, 40, 40)      # Đỏ gai
        elif self.color_scheme == 'solver':
            bomb_color = (80, 80, 90)
            highlight_color = (120, 120, 130)
            shadow_color = (40, 40, 50)
            spike_color = (60, 60, 70)
        else:
            bomb_color = (30, 30, 35)        # Đen xám
            highlight_color = (80, 80, 90)   # Highlight
            shadow_color = (10, 10, 15)      # Shadow
            spike_color = (50, 50, 55)       # Gai
        
        # 1. Vẽ shadow (bóng đổ)
        shadow_offset = max(2, self.cell_size // 15)
        pygame.draw.circle(self.window, shadow_color, 
                          (center_x + shadow_offset, center_y + shadow_offset), 
                          radius)
        
        # 2. Vẽ thân bom chính (gradient effect với 2 vòng tròn)
        pygame.draw.circle(self.window, bomb_color, (center_x, center_y), radius)
        
        # 3. Vẽ highlight (ánh sáng phản chiếu)
        highlight_radius = radius // 3
        highlight_x = center_x - radius // 3
        highlight_y = center_y - radius // 3
        pygame.draw.circle(self.window, highlight_color, 
                          (highlight_x, highlight_y), highlight_radius)
        
        # 4. Vẽ các gai nhọn (8 gai đều)
        spike_length = radius // 2
        spike_width = max(2, radius // 5)
        for angle in [0, 45, 90, 135, 180, 225, 270, 315]:
            rad = math.radians(angle)
            # Điểm bắt đầu từ mép bom
            start_x = center_x + int((radius - 2) * math.cos(rad))
            start_y = center_y + int((radius - 2) * math.sin(rad))
            # Điểm kết thúc
            end_x = center_x + int((radius + spike_length) * math.cos(rad))
            end_y = center_y + int((radius + spike_length) * math.sin(rad))
            pygame.draw.line(self.window, spike_color, 
                           (start_x, start_y), (end_x, end_y), spike_width)
        
        # 5. Vẽ ống dây nổ (fuse holder)
        fuse_holder_width = max(3, radius // 3)
        fuse_holder_height = max(4, radius // 2)
        fuse_rect = pygame.Rect(
            center_x - fuse_holder_width // 2,
            center_y - radius - fuse_holder_height + 2,
            fuse_holder_width,
            fuse_holder_height
        )
        pygame.draw.rect(self.window, spike_color, fuse_rect)
        
        # 6. Vẽ dây nổ cong
        fuse_start_x = center_x
        fuse_start_y = center_y - radius - fuse_holder_height + 2
        fuse_end_x = center_x + radius // 2
        fuse_end_y = fuse_start_y - radius // 2
        fuse_mid_x = center_x + radius // 4
        fuse_mid_y = fuse_start_y - radius // 4
        
        # Vẽ dây cong bằng nhiều đoạn
        pygame.draw.line(self.window, (100, 80, 60), 
                        (fuse_start_x, fuse_start_y), (fuse_mid_x, fuse_mid_y), 2)
        pygame.draw.line(self.window, (100, 80, 60),
                        (fuse_mid_x, fuse_mid_y), (fuse_end_x, fuse_end_y), 2)
        
        # 7. Vẽ tia lửa/spark ở đầu dây
        spark_colors = [(255, 200, 50), (255, 150, 0), (255, 100, 0)]
        for i, color in enumerate(spark_colors):
            spark_size = max(2, (3 - i) * 2)
            pygame.draw.circle(self.window, color, 
                             (fuse_end_x, fuse_end_y), spark_size)

    def get_screen_x(self, node_x):
        """Get screen X coordinate from node X (pixel coordinate)."""
        return node_x + self.board_offset_x - self.offset_x
    
    def get_screen_y(self, node_y):
        """Get screen Y coordinate from node Y (pixel coordinate)."""
        return node_y + self.board_offset_y - self.offset_y
    
    def get_cell_screen_x(self, col: int) -> int:
        """Get screen X coordinate from column index (recalculated based on current cell_size)."""
        return col * self.cell_size + self.board_offset_x - self.offset_x
    
    def get_cell_screen_y(self, row: int) -> int:
        """Get screen Y coordinate from row index (recalculated based on current cell_size)."""
        return row * self.cell_size + self.board_offset_y - self.offset_y
    
    def draw_node(self, node: Node):
        """ Draws given node onto pygame window with mode-specific styling. """
        # Dùng row/col để tính tọa độ chính xác với cell_size hiện tại
        x = self.get_cell_screen_x(node.col)
        y = self.get_cell_screen_y(node.row)
        
        # Check for animation effect
        anim_effect = None
        if hasattr(self, 'animation_manager'):
            anim_effect = self.animation_manager.get_cell_effect(node.col, node.row)
        
        # Apply animation transforms if animating
        if anim_effect and anim_effect.progress < 1.0:
            # Draw animated cell
            self._draw_animated_cell(node, x, y, anim_effect)
            return
        
        # Check color scheme to determine styling
        if self.color_scheme == 'solver':
            # Solver mode - Use soft colors with SUBTLE 3D borders
            # Use node.state which contains the pre-defined soft colors
            bg_color = node.state
            
            # Draw background
            pygame.draw.rect(self.window, bg_color, (x, y, self.cell_size, self.cell_size))
            
            # Draw SUBTLE 3D border for Solver mode (colors from gui_colors.py)
            if node.is_opened():
                # Flat border for revealed cells
                pygame.draw.rect(self.window, SOLVER_BORDER_REVEALED, (x, y, self.cell_size, self.cell_size), 2)
            else:
                # Subtle raised border for unrevealed cells
                light = SOLVER_BORDER_LIGHT
                medium = SOLVER_BORDER_MEDIUM
                dark = SOLVER_BORDER_DARK
                
                # Top and left - light (2px for subtle effect)
                pygame.draw.line(self.window, light, (x, y), (x + self.cell_size - 1, y), 2)
                pygame.draw.line(self.window, light, (x, y), (x, y + self.cell_size - 1), 2)
                pygame.draw.line(self.window, medium, (x + 2, y + 2), (x + self.cell_size - 3, y + 2), 1)
                pygame.draw.line(self.window, medium, (x + 2, y + 2), (x + 2, y + self.cell_size - 3), 1)
                
                # Bottom and right - darker (subtle shadow)
                pygame.draw.line(self.window, dark, (x, y + self.cell_size - 1), 
                               (x + self.cell_size, y + self.cell_size - 1), 2)
                pygame.draw.line(self.window, dark, (x + self.cell_size - 1, y), 
                               (x + self.cell_size - 1, y + self.cell_size), 2)
        else:
            # Classic mode - Use Bosung 3D styling (colors from gui_colors.py)
            # Determine background color based on state
            if node.is_opened():
                # Chỉ dùng nền đỏ cho mine đã nổ (exploded), mine thường dùng nền xám
                if node.is_mine() and hasattr(node, 'exploded') and node.exploded:
                    bg_color = CELL_EXPLODED_BG
                else:
                    bg_color = CELL_REVEALED_BG
            else:
                bg_color = CELL_UNREVEALED_BG
            
            # Draw cell background
            pygame.draw.rect(self.window, bg_color, (x, y, self.cell_size, self.cell_size))
            
            # Draw 3D border (Bosung style) - ô đã mở dùng inset border
            self.draw_3d_border(x, y, self.cell_size, self.cell_size, is_raised=not node.is_opened())
        
        # Draw hint highlight if this is the hint node
        if self.hint_node and node == self.hint_node:
            # Blinking effect (0.5 second on/off cycle)
            elapsed = time.time() - self.hint_blink_time
            blink_cycle = elapsed % 1.0  # 1 second cycle
            
            if blink_cycle < 0.5:  # Blink on for first 0.5 seconds
                # Draw highlight border
                if self.hint_action == 'flag':
                    # Red highlight for flag suggestion
                    highlight_color = (255, 100, 100, 200)
                else:
                    # Green highlight for reveal suggestion
                    highlight_color = (100, 255, 100, 200)
                
                # Draw thick border
                border_width = 4
                highlight_rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                pygame.draw.rect(self.window, highlight_color, highlight_rect, width=border_width)
                
                # Draw inner glow
                inner_rect = pygame.Rect(x + border_width, y + border_width, 
                                        self.cell_size - border_width * 2, 
                                        self.cell_size - border_width * 2)
                pygame.draw.rect(self.window, highlight_color, inner_rect, width=2)
        
        # Peek content được vẽ trong draw_unrevealed() thay vì ở đây

    def draw_3d_border(self, x, y, width, height, is_raised=True, border_width=4):
        """Draw VERY PRONOUNCED 3D border effect (Windows 95 style)"""
        if is_raised:
            # Raised (outset) border - STRONG contrast for unrevealed cells
            
            # Colors from gui_colors.py
            highlight_color = BORDER_HIGHLIGHT      # Top/left bright
            light_color = BORDER_HIGHLIGHT_LIGHT
            shadow_color = BORDER_SHADOW            # Bottom/right dark
            dark_color = BORDER_SHADOW_MEDIUM
            
            # Draw THICK bright top border (2 pixels each color)
            pygame.draw.line(self.window, highlight_color, (x, y), (x + width - 1, y), 2)
            pygame.draw.line(self.window, highlight_color, (x, y + 2), (x + width - 3, y + 2), 1)
            pygame.draw.line(self.window, light_color, (x + 1, y + 3), (x + width - 4, y + 3), 1)
            
            # Draw THICK bright left border (2 pixels each color)  
            pygame.draw.line(self.window, highlight_color, (x, y), (x, y + height - 1), 2)
            pygame.draw.line(self.window, highlight_color, (x + 2, y), (x + 2, y + height - 3), 1)
            pygame.draw.line(self.window, light_color, (x + 3, y + 1), (x + 3, y + height - 4), 1)
            
            # Draw THICK dark bottom border (2 pixels each color)
            pygame.draw.line(self.window, shadow_color, (x, y + height - 1), (x + width, y + height - 1), 2)
            pygame.draw.line(self.window, dark_color, (x + 2, y + height - 3), (x + width - 2, y + height - 3), 1)
            pygame.draw.line(self.window, dark_color, (x + 3, y + height - 4), (x + width - 3, y + height - 4), 1)
            
            # Draw THICK dark right border (2 pixels each color)
            pygame.draw.line(self.window, shadow_color, (x + width - 1, y), (x + width - 1, y + height), 2)
            pygame.draw.line(self.window, dark_color, (x + width - 3, y + 2), (x + width - 3, y + height - 2), 1)
            pygame.draw.line(self.window, dark_color, (x + width - 4, y + 3), (x + width - 4, y + height - 3), 1)
        else:
            # Flat (inset) border - for revealed cells
            # Colors from gui_colors.py - phải đủ dày (4px) để cover hết border raised cũ
            shadow_color = BORDER_INSET_SHADOW           # Top/left dark
            shadow_light = BORDER_INSET_SHADOW_LIGHT
            highlight_color = BORDER_INSET_HIGHLIGHT     # Bottom/right light
            highlight_light = BORDER_INSET_HIGHLIGHT_LIGHT
            
            # Top and left - dark (inset shadow)
            pygame.draw.line(self.window, shadow_color, (x, y), (x + width - 1, y), 2)
            pygame.draw.line(self.window, shadow_color, (x, y), (x, y + height - 1), 2)
            pygame.draw.line(self.window, shadow_light, (x + 2, y + 2), (x + width - 3, y + 2), 1)
            pygame.draw.line(self.window, shadow_light, (x + 2, y + 2), (x + 2, y + height - 3), 1)
            
            # Bottom and right - light (inset highlight)
            pygame.draw.line(self.window, highlight_color, (x, y + height - 1), (x + width, y + height - 1), 2)
            pygame.draw.line(self.window, highlight_color, (x + width - 1, y), (x + width - 1, y + height), 2)
            pygame.draw.line(self.window, highlight_light, (x + 2, y + height - 3), (x + width - 2, y + height - 3), 1)
            pygame.draw.line(self.window, highlight_light, (x + width - 3, y + 2), (x + width - 3, y + height - 2), 1)
    
    def draw_node_grid(self, node: Node):
        """ Draws given node's grid lines - now handled by draw_3d_border. """
        # Grid lines are now part of the 3D border effect
        # This method kept for compatibility but does nothing
        pass
    
    def _draw_animated_cell(self, node: Node, base_x: int, base_y: int, anim):
        """Draw cell with animation effects (scale, alpha, offset)"""
        # Calculate animated position and size
        scale = anim.scale
        offset_y = anim.offset_y
        alpha = int(anim.alpha)
        
        # Calculate scaled size and centered position
        scaled_size = int(self.cell_size * scale)
        center_x = base_x + self.cell_size // 2
        center_y = base_y + self.cell_size // 2 + int(offset_y)
        
        x = center_x - scaled_size // 2
        y = center_y - scaled_size // 2
        
        # Create temporary surface for alpha blending
        temp_surf = pygame.Surface((scaled_size, scaled_size), pygame.SRCALPHA)
        
        # Determine background color based on what the cell will be
        if node.is_revealed():
            if node.is_mine():
                bg_color = (220, 30, 30)  # Red for mine
            else:
                bg_color = (204, 204, 204)  # Revealed gray
        else:
            bg_color = (221, 221, 221)  # Unrevealed gray
        
        # Draw cell background with alpha
        pygame.draw.rect(temp_surf, (*bg_color, alpha), (0, 0, scaled_size, scaled_size))
        
        # Draw 3D border with alpha (simplified version)
        highlight = (255, 255, 255, alpha)
        shadow = (64, 64, 64, alpha)
        
        if not node.is_revealed():
            # Raised effect
            pygame.draw.line(temp_surf, highlight, (0, 0), (scaled_size - 1, 0), 2)
            pygame.draw.line(temp_surf, highlight, (0, 0), (0, scaled_size - 1), 2)
            pygame.draw.line(temp_surf, shadow, (0, scaled_size - 1), (scaled_size, scaled_size - 1), 2)
            pygame.draw.line(temp_surf, shadow, (scaled_size - 1, 0), (scaled_size - 1, scaled_size), 2)
        else:
            # Inset effect for revealed
            pygame.draw.line(temp_surf, shadow, (0, 0), (scaled_size - 1, 0), 1)
            pygame.draw.line(temp_surf, shadow, (0, 0), (0, scaled_size - 1), 1)
        
        # Draw number or content if revealed and animation almost complete
        if node.is_revealed() and anim.progress > 0.5:
            content_alpha = int(255 * (anim.progress - 0.5) * 2)  # Fade in content
            if node.value > 0 and not node.is_mine():
                # Draw number
                font_size = max(12, int(scaled_size * 0.6))
                try:
                    font = pygame.font.Font(None, font_size)
                    colors = [(0,0,255), (0,128,0), (255,0,0), (0,0,128), 
                             (128,0,0), (0,128,128), (0,0,0), (128,128,128)]
                    color = colors[min(node.value - 1, 7)]
                    text = font.render(str(node.value), True, (*color, content_alpha))
                    text_rect = text.get_rect(center=(scaled_size // 2, scaled_size // 2))
                    temp_surf.blit(text, text_rect)
                except:
                    pass
        
        # Blit to main window
        self.window.blit(temp_surf, (x, y))

    def delay(self, wait: float = WAIT):
        """Delay một khoảng thời gian cho mục đích animation/visual.
        Xử lý events trong khi delay để tránh cửa sổ bị đơ."""
        end_time = pygame.time.get_ticks() + int(wait * 1000)
        while pygame.time.get_ticks() < end_time:
            # Process events to keep window responsive
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    import sys
                    sys.exit()
            pygame.time.wait(10)  # Small wait to reduce CPU usage
    
    def draw_scrollbars(self):
        """ Draw scrollbars in dedicated area outside viewport. """
        if not self.scrollbar_showing:
            return
        
        margin = self.scrollbar_margin
        
        # Vertical scrollbar (bên phải viewport)
        if self.scrollbar_right_space > 0:
            # Calculate scrollbar position and size
            available_height = self.viewport_height - (2 * margin)
            scrollbar_height = max(20, int(available_height * (self.viewport_height / self.win_height)))
            max_scroll_y = self.win_height - self.viewport_height
            if max_scroll_y > 0:
                scrollbar_y = margin + int((self.offset_y / max_scroll_y) * (available_height - scrollbar_height))
            else:
                scrollbar_y = margin
            
            # Draw scrollbar background (bo góc tròn) - with board offset
            bg_x = self.board_offset_x + self.viewport_width + margin
            bg_y = self.board_offset_y + margin
            bg_rect = pygame.Rect(bg_x, bg_y, self.scrollbar_width, available_height)
            pygame.draw.rect(self.window, (100, 100, 100), bg_rect, border_radius=7)
            
            # Draw scrollbar handle (bo góc tròn)
            handle_x = bg_x + 2
            handle_y = self.board_offset_y + scrollbar_y
            handle_rect = pygame.Rect(handle_x, handle_y, self.scrollbar_width - 4, scrollbar_height)
            pygame.draw.rect(self.window, (180, 180, 180), handle_rect, border_radius=6)
        
        # Horizontal scrollbar (dưới viewport)
        if self.scrollbar_bottom_space > 0:
            # Calculate scrollbar position and size
            available_width = self.viewport_width - (2 * margin)
            scrollbar_width = max(20, int(available_width * (self.viewport_width / self.win_width)))
            max_scroll_x = self.win_width - self.viewport_width
            if max_scroll_x > 0:
                scrollbar_x = margin + int((self.offset_x / max_scroll_x) * (available_width - scrollbar_width))
            else:
                scrollbar_x = margin
            
            # Draw scrollbar background (bo góc tròn) - with board offset
            bg_x = self.board_offset_x + margin
            bg_y = self.board_offset_y + self.viewport_height + margin
            bg_rect = pygame.Rect(bg_x, bg_y, available_width, self.scrollbar_width)
            pygame.draw.rect(self.window, (100, 100, 100), bg_rect, border_radius=7)
            
            # Draw scrollbar handle (bo góc tròn)
            handle_x = self.board_offset_x + scrollbar_x
            handle_y = bg_y + 2
            handle_rect = pygame.Rect(handle_x, handle_y, scrollbar_width, self.scrollbar_width - 4)
            pygame.draw.rect(self.window, (180, 180, 180), handle_rect, border_radius=6)

    # just drawing functions ==
    # NOTE: WE ARE USING THIS FOR DRAWING FLAGS TOO, DON'T FORGET !!
    def draw_unrevealed(self, node: Node):
        """ Draws unrevealed node. """
        # Check if this is peek node - draw peek content instead
        if self.peek_mode_active and self.peek_node and node == self.peek_node:
            elapsed = time.time() - self.peek_start_time
            if elapsed < self.peek_duration:
                # Vẽ peek content
                x = self.get_cell_screen_x(node.col)
                y = self.get_cell_screen_y(node.row)
                
                # Vẽ nền revealed cho peek
                peek_bg_color = CELL_REVEALED_BG if self.color_scheme == 'classic' else (204, 204, 204)
                pygame.draw.rect(self.window, peek_bg_color, (x, y, self.cell_size, self.cell_size))
                
                # Vẽ border inset để giống revealed
                self.draw_3d_border(x, y, self.cell_size, self.cell_size, is_raised=False)
                
                # Vẽ nội dung cell (mine hoặc số)
                if node.is_mine():
                    self.draw_mine(node)
                elif not node.is_empty():
                    self.draw_number(node)
                # Empty cell không cần vẽ gì thêm
                
                # Vẽ highlight border để biết đang peek (vàng cam, dày hơn)
                peek_highlight = (255, 200, 0)  # Vàng cam
                border_width = 4  # Tăng độ dày border để dễ nhìn hơn
                highlight_rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                pygame.draw.rect(self.window, peek_highlight, highlight_rect, width=border_width)
                
                # Vẽ thêm một lớp highlight bên trong để nổi bật hơn
                inner_rect = pygame.Rect(x + border_width, y + border_width, 
                                        self.cell_size - border_width * 2, 
                                        self.cell_size - border_width * 2)
                pygame.draw.rect(self.window, (255, 220, 100), inner_rect, width=2)
                return  # Không vẽ unrevealed nữa
        
        # Vẽ unrevealed bình thường
        self.draw_node(node)
        self.draw_node_grid(node)  # vẽ vạch kẻ cho tất cả ô chưa mở
        if node.is_flagged():
            self.draw_flag(node)

    def draw_revealed(self, node: Node):
        """ Draws revealed node. """
        self.draw_node(node)  # draws tile color, aka bg
        self.draw_node_grid(node)  # draws grid lines
        if not node.is_empty():  # draws number if value over 0
            if node.is_mine():
                self.draw_mine(node)
            else:
                self.draw_number(node)  # draws tile number, aka fg

    """ NOTE: we're drawing mines with revealed nodes, just keep that in mind
    incase there are errors in the future and you might want to separate them. """

    # wrap drawing functions w/ display updating too ==
    def update_unrevealed(self, node: Node):
        """ Draws unrevealed node and updates display. """
        self.draw_unrevealed(node)
        self.update_display()

    def update_revealed(self, node: Node):
        """ Draws revealed node and updates display. """
        self.draw_revealed(node)
        self.update_display()

    def update_node(self, node: Node):
        """ Draws unrevealed/revealed node and updates display. """
        if node.is_revealed():
            self.draw_revealed(node)  # directly using the draw functions
        else:  # this will run for flags and specifically unrevealed
            self.draw_unrevealed(node)
        self.update_display()  # and updating here. instead of just running the update functions

    # wrap drawing revealed w/ reveal, no updating ==
    # NOTE: this is for floodfills where I want to reveal and draw a group of nodes, then display the group together
    def reveal_node(self, node: Node):
        """ Reveals and draws node without updating, and increments revealed counter. """
        node.reveal()  # reveals node
        self.draw_revealed(node)  # draws node onto window
        self.revealed_count += 1  # increments revealed counter

    def draw_ui_frame(self):
        """Draw mode-specific UI frame around game."""
        
        # Mode-specific styling
        if self.color_scheme == 'classic':
            # Bosung theme - Purple/Blue gradient
            # Colors from Bosung CSS: --color-page-1: #5c529e, --color-page-3: #6997ac
            bg_top = (92, 82, 158)      # #5c529e - Purple
            bg_bottom = (105, 151, 172)  # #6997ac - Blue-green
            
            # Wooden frame colors (warmer for contrast with blue)
            wood_color = (195, 195, 229)  # #C3C3E5 - Light purple (Bosung color-page-2)
            wood_dark = (241, 240, 255)   # #F1F0FF - Very light purple (Bosung color-page-4)
        else:
            # Solver mode - Original dark purple theme
            bg_top = (45, 25, 75)
            bg_bottom = (20, 15, 40)
            wood_color = (180, 100, 50)
            wood_dark = (140, 75, 35)
        
        # Draw gradient background
        for y in range(self.actual_win_height):
            ratio = y / self.actual_win_height
            r = int(bg_top[0] * (1 - ratio) + bg_bottom[0] * ratio)
            g = int(bg_top[1] * (1 - ratio) + bg_bottom[1] * ratio)
            b = int(bg_top[2] * (1 - ratio) + bg_bottom[2] * ratio)
            pygame.draw.line(self.window, (r, g, b), (0, y), (self.actual_win_width, y))
        
        # Main wooden area (top bar)
        pygame.draw.rect(self.window, wood_color, 
                        pygame.Rect(0, 0, self.actual_win_width, self.ui_top_bar))
        # Bottom bar
        bottom_y = self.actual_win_height - self.ui_bottom_bar
        pygame.draw.rect(self.window, wood_color,
                        pygame.Rect(0, bottom_y, self.actual_win_width, self.ui_bottom_bar))
        
        # Board area background (lighter for game) - includes scrollbar space
        board_bg_width = self.viewport_width + self.scrollbar_right_space
        board_bg_height = self.viewport_height + self.scrollbar_bottom_space
        board_bg = pygame.Rect(self.ui_frame_padding, 
                              self.ui_top_bar + self.ui_frame_padding,
                              board_bg_width,
                              board_bg_height)
        pygame.draw.rect(self.window, WHITE, board_bg)
        
        # Scrollbar background areas (darker)
        if self.scrollbar_right_space > 0:
            scrollbar_right_bg = pygame.Rect(
                self.ui_frame_padding + self.viewport_width,
                self.ui_top_bar + self.ui_frame_padding,
                self.scrollbar_right_space,
                self.viewport_height
            )
            pygame.draw.rect(self.window, (240, 240, 240), scrollbar_right_bg)
        
        if self.scrollbar_bottom_space > 0:
            scrollbar_bottom_bg = pygame.Rect(
                self.ui_frame_padding,
                self.ui_top_bar + self.ui_frame_padding + self.viewport_height,
                self.viewport_width,
                self.scrollbar_bottom_space
            )
            pygame.draw.rect(self.window, (240, 240, 240), scrollbar_bottom_bg)
        
        # Corner between scrollbars
        if self.scrollbar_right_space > 0 and self.scrollbar_bottom_space > 0:
            corner = pygame.Rect(
                self.ui_frame_padding + self.viewport_width,
                self.ui_top_bar + self.ui_frame_padding + self.viewport_height,
                self.scrollbar_right_space,
                self.scrollbar_bottom_space
            )
            pygame.draw.rect(self.window, (220, 220, 220), corner)
        
        # Metal corner screws (decorative)
        metal_color = (60, 60, 80)
        metal_highlight = (120, 120, 140)
        screw_radius = 8
        
        # Corners around board area (including scrollbar space)
        corners = [
            (self.ui_frame_padding, self.ui_top_bar + self.ui_frame_padding),  # top-left
            (self.ui_frame_padding + board_bg_width - 5, self.ui_top_bar + self.ui_frame_padding),  # top-right
            (self.ui_frame_padding, self.ui_top_bar + self.ui_frame_padding + board_bg_height - 5),  # bottom-left
            (self.ui_frame_padding + board_bg_width - 5, self.ui_top_bar + self.ui_frame_padding + board_bg_height - 5)  # bottom-right
        ]
        
        for x, y in corners:
            # Screw shadow
            pygame.draw.circle(self.window, (30, 30, 40), (x + 1, y + 1), screw_radius)
            # Screw body
            pygame.draw.circle(self.window, metal_color, (x, y), screw_radius)
            # Highlight
            pygame.draw.circle(self.window, metal_highlight, (x - 2, y - 2), 3)
    
    def draw_top_bar(self):
        """Vẽ thanh thông tin phía trên với 2 hàng: nút ở trên, thông tin ở dưới.
        
        Sử dụng ModernButton system với gradient, shadows, và animations.
        """
        # === ROW 1: MODERN BUTTONS (Hàng trên) ===
        # Update và vẽ tất cả buttons thông qua ButtonManager
        self.button_manager.update(pygame.mouse.get_pos())
        self.button_manager.draw(self.window)
        
        # === ROW 2: INFO (Bottom row) ===
        info_row_y = 60
        info_font = self.get_font( 32)
        
        # Left: Mines counter
        info_x = 15
        flagged_count = getattr(self, 'flagged_count', 0)
        mines_left = self.mine_count - flagged_count
        
        # Draw boom icon or emoji
        if self.boom_icon:
            icon_rect = self.boom_icon.get_rect(midleft=(info_x, info_row_y + 12))
            self.window.blit(self.boom_icon, icon_rect)
            mines_text = info_font.render(f"{mines_left}", True, WHITE)
            self.window.blit(mines_text, (info_x + 35, info_row_y))
        else:
            mines_text = info_font.render(f"💣 {mines_left}", True, WHITE)
            self.window.blit(mines_text, (info_x, info_row_y))
        
        # Timer (next to mines)
        if self.game_started and not self.game_over and self.start_time is not None:
            current_elapsed = int(time.time() - self.start_time)
            # Only update if changed (avoid spam)
            if current_elapsed != self.elapsed_time:
                self.elapsed_time = current_elapsed
        
        timer_x = info_x + 100
        
        # Draw timer icon or emoji
        if self.timer_icon:
            icon_rect = self.timer_icon.get_rect(midleft=(timer_x, info_row_y + 12))
            self.window.blit(self.timer_icon, icon_rect)
            timer_text = info_font.render(f"{self.elapsed_time}s", True, WHITE)
            self.window.blit(timer_text, (timer_x + 35, info_row_y))
        else:
            timer_text = info_font.render(f"⏱️ {self.elapsed_time}s", True, WHITE)
            self.window.blit(timer_text, (timer_x, info_row_y))
        
        # Center: Face indicator (replaces "CLASSIC" text)
        center_x = self.actual_win_width // 2
        center_y = info_row_y + 10
        
        # Try to draw face emoji first
        if self.color_scheme == 'classic':
            face_drawn = self.draw_face_indicator(center_x, center_y)
            
            # If face not available, fallback to text
            if not face_drawn:
                mode_name = "CLASSIC"
                try:
                    title_font = pygame.font.SysFont('impact', 56, bold=True)
                except:
                    title_font = self.get_font(60)
                
                # Draw text with 3D effect
                shadow_color = (80, 40, 0)
                outline_color = (120, 60, 20)
                main_color = (255, 255, 150)
                
                # Shadow
                shadow_text = title_font.render(mode_name, True, shadow_color)
                shadow_rect = shadow_text.get_rect(center=(center_x + 3, center_y + 3))
                self.window.blit(shadow_text, shadow_rect)
                
                # Outline
                for dx, dy in [(-2,0), (2,0), (0,-2), (0,2), (-1,-1), (1,-1), (-1,1), (1,1)]:
                    outline_text = title_font.render(mode_name, True, outline_color)
                    outline_rect = outline_text.get_rect(center=(center_x + dx, center_y + dy))
                    self.window.blit(outline_text, outline_rect)
                
                # Main text
                title_text = title_font.render(mode_name, True, main_color)
                title_rect = title_text.get_rect(center=(center_x, center_y))
                self.window.blit(title_text, title_rect)
        else:
            # Solver mode - keep original text display
            mode_name = "SOLVER"
            try:
                title_font = pygame.font.SysFont('impact', 56, bold=True)
            except:
                title_font = self.get_font(60)
            
            shadow_color = (60, 20, 10)
            outline_color = (100, 40, 20)
            main_color = (255, 200, 120)
            highlight_color = (255, 240, 200)
            
            # Shadow
            shadow_text = title_font.render(mode_name, True, shadow_color)
            shadow_rect = shadow_text.get_rect(center=(center_x + 4, center_y + 4))
            self.window.blit(shadow_text, shadow_rect)
            
            # Outline
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    if dx != 0 or dy != 0:
                        if dx*dx + dy*dy <= 16:
                            outline_text = title_font.render(mode_name, True, outline_color)
                            outline_rect = outline_text.get_rect(center=(center_x + dx, center_y + dy))
                            self.window.blit(outline_text, outline_rect)
            
            # Main text
            title_text = title_font.render(mode_name, True, main_color)
            title_rect = title_text.get_rect(center=(center_x, center_y))
            self.window.blit(title_text, title_rect)
            
            # Highlight
            highlight_text = title_font.render(mode_name, True, highlight_color)
            highlight_rect = highlight_text.get_rect(center=(center_x, center_y - 2))
            clip_rect = pygame.Rect(0, info_row_y - 20, self.actual_win_width, 15)
            self.window.set_clip(clip_rect)
            self.window.blit(highlight_text, highlight_rect)
            self.window.set_clip(None)
    
    def draw_bottom_bar(self):
        """Draw bottom hint bar with all controls."""
        bottom_y = self.actual_win_height - self.ui_bottom_bar
        font = self.get_font( 22)
        
        # Left: Mouse controls
        mouse_hint = "LEFT: Reveal  |  RIGHT: Flag  |  MIDDLE: Drag/Scroll"
        mouse_text = font.render(mouse_hint, True, (220, 220, 220))
        mouse_rect = mouse_text.get_rect(left=15, centery=bottom_y + 25)
        self.window.blit(mouse_text, mouse_rect)
        
        # Right: Keyboard shortcuts
        kb_hint = "[M]usic  [🔄]New  [ESC]Exit"
        kb_text = font.render(kb_hint, True, (220, 220, 220))
        kb_rect = kb_text.get_rect(right=self.actual_win_width - 15, centery=bottom_y + 25)
        self.window.blit(kb_text, kb_rect)
    
    def draw(self):
        """ Draws the whole board then updates display. """
        # Check peek timeout - ẩn peek nếu hết thời gian
        if self.peek_mode_active and self.peek_node and self.peek_start_time > 0:
            elapsed = time.time() - self.peek_start_time
            if elapsed >= self.peek_duration:
                # Hết thời gian peek - ẩn peek
                self.peek_node = None
                self.peek_start_time = 0
        
        # Update explosion animations
        self.update_screen_shake()
        self.update_shockwave()
        
        # Draw UI frame first
        self.draw_ui_frame()
        self.draw_top_bar()
        self.draw_bottom_bar()

        # Apply screen shake offset to board drawing
        shake_x = self.screen_shake_offset_x if self.screen_shake_active else 0
        shake_y = self.screen_shake_offset_y if self.screen_shake_active else 0

        # Set clipping area for board (prevent drawing outside viewport)
        clip_rect = pygame.Rect(
            self.board_offset_x,
            self.board_offset_y,
            self.viewport_width,
            self.viewport_height
        )
        self.window.set_clip(clip_rect)
        
        # Temporarily adjust offset for shake effect
        original_offset_x = self.offset_x
        original_offset_y = self.offset_y
        self.offset_x -= shake_x
        self.offset_y -= shake_y
        
        # goes through every node in the grid and draws it
        # Vẽ đầy đủ cả node và nội dung (số, cờ, bom)
        for row in self.board:
            for node in row:
                # Vẽ đúng theo state của node
                if node.is_revealed():
                    self.draw_revealed(node)  # Vẽ ô đã mở (có số)
                else:
                    self.draw_unrevealed(node)  # Vẽ ô chưa mở (có cờ nếu có)
        
        # Restore original offset
        self.offset_x = original_offset_x
        self.offset_y = original_offset_y
        
        # Remove clipping for scrollbars and UI elements
        self.window.set_clip(None)
        
        # Draw scrollbars on top (background đã vẽ trong draw_ui_frame)
        self.draw_scrollbars()
        
        # Draw shockwave effect (Bosung-inspired)
        self.draw_shockwave()
        
        # Draw notification (if any)
        self.draw_notification()
        
        # Update and draw pet companion 🐱
        if self.pet_enabled and hasattr(self, 'pet'):
            # Check for idle
            if time.time() - self.last_action_time > 10:
                if self.pet.state not in [PetState.SLEEPING, PetState.SAD]:
                    self.pet.on_idle_long()
            self.pet.update()
            self.pet.draw(self.window)
        
        self.update_display()

    # === GAME FUNCTIONS ===
    def flag(self, node: Node):
        """ Flags node, or unflags if node was already flagged. """
        if node.is_flagged():  # unflag if node is already flagged
            node.unreveal()
        else:  # node is unrevealed, flag it
            node.flag()
        self.update_node(node)  # draws node and updates display
        
        # Pet reaction 🐱
        if self.pet_enabled and hasattr(self, 'pet'):
            self.pet.on_flag()
            self.last_action_time = time.time()

    def reveal(self, node: Node, play_sound: bool = True):
        """ Reveals given node and flood fills area if needed. 
        
        Args:
            node: Node to reveal
            play_sound: Whether to play reveal sound effect (default True for user actions)
        """
        # Play reveal sound effect (glass break) khi user mở ô using SoundManager
        if play_sound:
            if hasattr(self, 'sound_manager') and self.sound_manager:
                self.sound_manager.play_sound('reveal')
            elif hasattr(self, 'reveal_sound') and self.reveal_sound:
                # Fallback to legacy method
                self.reveal_sound.play()
        
        # Pet reaction 🐱
        if self.pet_enabled and hasattr(self, 'pet'):
            self.last_action_time = time.time()
        
        # flood fill if revealed node is empty (zero)
        if node.value == 0:
            # NOTE: to change the type of flood fill you use, change this function
            self.level_order_floodfill(node)
        else:
            # Single cell reveal with shatter effect
            if self.animation_enabled and hasattr(self, 'animation_manager'):
                # Create shatter effect at cell position
                screen_x = self.get_cell_screen_x(node.col)
                screen_y = self.get_cell_screen_y(node.row)
                self.animation_manager.create_shatter_effect(
                    screen_x, screen_y, self.cell_size,
                    cell_color=(221, 221, 221)
                )
                
                # Run quick animation for single cell
                self._run_single_cell_shatter(node)
            else:
                # No animation - instant reveal
                self.reveal_node(node)
                self.update_display()
            
            # Pet reacts to revealed number 🐱
            if self.pet_enabled and hasattr(self, 'pet'):
                if node.value >= 4:  # High danger!
                    self.pet.on_near_mine()
                else:
                    self.pet.on_reveal_safe()

    # NOTE: helper function for chording, will also be used for solver
    def count_flags(self, node: Node):
        """ Counts number of adjacent flags. """
        flag_count = 0
        for adj in self.adjacent_nodes(node):
            if adj.is_flagged():
                flag_count += 1
        return flag_count

    def chord(self, node: Node):
        """ Chords given node. """
        flag_count = 0
        # counts flags and checks for incorrect placement as it counts
        for adj in self.adjacent_nodes(node):
            if adj.is_flagged():
                if not adj.is_mine():  # incorrect flag, exits function
                    return False
                flag_count += 1

        # if flags are correct, reveals all unrevealed tiles
        if flag_count == node.value:
            for adj in self.adjacent_nodes(node):
                if adj.is_unrevealed():  # specifically unrevealed, not also flagged
                    self.reveal(adj)  # reveals and draws node

        # updates all newly drawn nodes at once
        self.update_display()

    # flood fill algorithms ==
    def level_order_floodfill(self, start: Node):
        """ Flood fills board using level order traversal starting at given node 
        With cascade ripple animation effect.
        """
        queue = deque([start])  # append to enqueue and popleft to dequeue
        discovered = {start}  # hashset keeping track of already discovered nodes
        cells_to_reveal = []  # Collect all cells for animation
        
        # First pass: collect all cells to reveal
        while len(queue) > 0:
            curr = queue.popleft()
            
            # Add to reveal list
            cells_to_reveal.append((curr.col, curr.row, curr))
            
            if curr.value != 0:
                continue
            
            # Add adjacent nodes
            for adj in self.adjacent_nodes(curr):
                if adj not in discovered and adj.is_unrevealed():
                    queue.append(adj)
                    discovered.add(adj)
        
        # Pet reacts to cascade reveal 🐱
        if self.pet_enabled and hasattr(self, 'pet') and len(cells_to_reveal) > 3:
            self.pet.on_reveal_many(len(cells_to_reveal))
        
        # Queue cascade animation if enabled
        if self.animation_enabled and len(cells_to_reveal) > 1:
            origin_x, origin_y = start.col, start.row
            cell_coords = [(x, y) for x, y, _ in cells_to_reveal]
            self.animation_manager.queue_cascade_reveal(origin_x, origin_y, cell_coords)
            
            # Animated reveal loop
            self._run_cascade_animation(cells_to_reveal)
        else:
            # No animation - instant reveal
            for _, _, node in cells_to_reveal:
                self.reveal_node(node)
            self.update_display()
    
    def _run_cascade_animation(self, cells_to_reveal: list):
        """Run the cascade animation loop with shatter effects"""
        # Create lookup for cells
        cell_lookup = {(x, y): node for x, y, node in cells_to_reveal}
        revealed_cells = set()
        
        clock = pygame.time.Clock()
        
        while self.animation_manager.has_pending_animations():
            # Handle events to prevent freezing
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                # Skip animation on click
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # Instant reveal all remaining
                    for (x, y), node in cell_lookup.items():
                        if (x, y) not in revealed_cells:
                            self.reveal_node(node)
                    self.animation_manager.clear()
                    self.update_display()
                    return
            
            # Update animations
            newly_completed = self.animation_manager.update()
            
            # Update particles/fragments
            self.animation_manager.update_particles()
            
            # Reveal completed cells and create shatter effect
            for x, y in newly_completed:
                if (x, y) in cell_lookup and (x, y) not in revealed_cells:
                    node = cell_lookup[(x, y)]
                    
                    # Create shatter effect at cell position
                    screen_x = self.get_cell_screen_x(node.col)
                    screen_y = self.get_cell_screen_y(node.row)
                    self.animation_manager.create_shatter_effect(
                        screen_x, screen_y, self.cell_size,
                        cell_color=(221, 221, 221)  # Unrevealed cell color
                    )
                    
                    self.reveal_node(node)
                    revealed_cells.add((x, y))
            
            # Redraw with animation effects
            self.draw()
            
            # Draw particles on top
            self.animation_manager.draw_particles(self.window)
            
            pygame.display.flip()
            clock.tick(60)  # 60 FPS for smooth animation
        
        # Final update
        self.update_display()
    
    def _run_single_cell_shatter(self, node):
        """Run shatter animation for a single cell reveal"""
        # Reveal the cell immediately
        self.reveal_node(node)
        
        clock = pygame.time.Clock()
        max_frames = 30  # ~0.5 seconds at 60 FPS
        frame = 0
        
        while frame < max_frames and self.animation_manager.has_pending_animations():
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                # Skip on click
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.animation_manager.clear()
                    self.update_display()
                    return
            
            # Update particles
            self.animation_manager.update_particles()
            
            # Redraw
            self.draw()
            self.animation_manager.draw_particles(self.window)
            pygame.display.flip()
            
            clock.tick(60)
            frame += 1
        
        # Clear remaining particles and final update
        self.animation_manager.particles.clear()
        self.animation_manager.fragments.clear()
        self.update_display()
    
    def _run_explosion_animation(self):
        """Run explosion animation with screen shake"""
        if not hasattr(self, 'animation_manager'):
            return
        
        clock = pygame.time.Clock()
        max_frames = 55  # ~0.9 seconds at 60 FPS for enhanced effects
        frame = 0
        
        # Store original offset
        original_offset_x = self.offset_x if hasattr(self, 'offset_x') else 0
        original_offset_y = self.offset_y if hasattr(self, 'offset_y') else 0
        
        while frame < max_frames and self.animation_manager.has_pending_animations():
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
            
            # Update particles and shake
            self.animation_manager.update_particles()
            
            # Get shake offset and apply to board offset
            shake_x, shake_y = self.animation_manager.get_shake_offset()
            
            # Temporarily modify offset for shake effect
            if hasattr(self, 'offset_x'):
                self.offset_x = original_offset_x + shake_x
                self.offset_y = original_offset_y + shake_y
            
            # Draw normally (shake applied via offset)
            self.draw()
            
            # Capture screen for heat distortion effect (always use real distortion)
            screen_copy = self.window.copy()
            self.animation_manager.draw_particles(self.window, screen_copy)
            
            pygame.display.flip()
            clock.tick(60)
            frame += 1
        
        # Restore original offset
        if hasattr(self, 'offset_x'):
            self.offset_x = original_offset_x
            self.offset_y = original_offset_y
        
        # Clear all explosion effects
        self.animation_manager.particles.clear()
        self.animation_manager.fragments.clear()
        self.animation_manager.shockwaves.clear()
        self.animation_manager.flashes.clear()
        self.animation_manager.sparks.clear()
        self.animation_manager.embers.clear()
        self.animation_manager.heat_distortions.clear()
        self.animation_manager.screen_shake.stop()

    def blink_all_mines_infinite(self):
        """ Make ALL mines blink/flash infinitely when game is lost. """
        # Tìm tất cả các ô bom
        mine_nodes = []
        for row in self.board:
            for node in row:
                if node.is_mine():
                    mine_nodes.append(node)
        
        if not mine_nodes:
            return
        
        # NOTE: Âm thanh đã được phát trước đó ('boom' khi click, 'lose' trong level_order_loss)
        # Không cần phát thêm 'explosion' để tránh chồng chéo âm thanh
        
        # Reveal tất cả bom trước và set màu nền thành MINE color
        for node in mine_nodes:
            if not node.is_revealed():
                node.reveal()
            # Set background color to revealed mine color
            node.state = self.MINE
        
        # Vẽ tất cả bom lên màn hình
        for node in mine_nodes:
            self.draw_revealed(node)
        self.update_display()
        
        # Pause nhỏ để thấy boom effect
        pygame.time.delay(200)
        
        # Nhấp nháy vô hạn
        blink_state = True
        flash_colors = [
            (255, 50, 50),   # Đỏ sáng
            (255, 165, 0),   # Cam
            (255, 255, 0),   # Vàng
            (255, 50, 50),   # Đỏ sáng
        ]
        color_index = 0
        
        print("💣 Press R or 🔄 Refresh button for new game, N also works, ESC or Exit to menu 💣")
        
        running = True
        should_quit = False
        
        # Use clock instead of delay() to avoid consuming events
        clock = pygame.time.Clock()
        frame_count = 0
        blink_interval = 9  # Change color every 9 frames (at 60fps = ~0.15s)
        
        while running:
            # Kiểm tra events để có thể thoát
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    should_quit = True
                    break
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r or event.key == pygame.K_n:
                        print("⌨️  R/N pressed - starting new game")
                        running = False
                        break
                    elif event.key == pygame.K_ESCAPE:
                        # ESC to return to menu
                        print("⌨️  ESC pressed - returning to menu")
                        running = False
                        should_quit = True
                        break
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    # Check if click is on Exit button
                    if self.is_click_on_exit_button(mouse_pos):
                        print("🚪 Exit button clicked during game over")
                        running = False
                        should_quit = True
                        break
                    # Check if click is on Refresh button
                    elif self.is_click_on_refresh_button(mouse_pos):
                        print("🔄 Refresh button clicked during game over - generating new board")
                        running = False
                        # Don't set should_quit, we want to start a new game
                        break
            
            if not running:
                break
            
            # Update blink state every N frames
            frame_count += 1
            if frame_count >= blink_interval:
                frame_count = 0
                blink_state = not blink_state
                
                # Đổi màu tất cả bom
                if blink_state:
                    flash_color = flash_colors[color_index % len(flash_colors)]
                    for node in mine_nodes:
                        node.state = flash_color
                    color_index += 1
                else:
                    for node in mine_nodes:
                        node.state = self.MINE
                
                # Vẽ lại tất cả bom
                for node in mine_nodes:
                    self.draw_revealed(node)
                
                self.update_display()
            
            # Maintain 60 FPS (no delay, no event consuming!)
            clock.tick(60)
        
        return should_quit
    
    def level_order_loss(self, start: Node):
        """ Traverses the whole board and reveals everything, loss procedure.
        NOTE: If the way I implemented any of this confuses you, the reason for all of it is that the animation
        should be a level order traversal across the whole board, ignoring any already revealed tiles and
        traversing across them as if they don't exist, and revealing everything in its path, even mines. """
        
        # NOTE: Screen shake và shockwave đã được trigger bởi AnimationManager.trigger_explosion()
        # trong gui_user.py, không cần gọi lại ở đây để tránh lặp
        
        # Play defeat sound!
        if hasattr(self, 'sound_manager') and self.sound_manager:
            self.sound_manager.play_sound('lose')
        
        queue = deque([start])  # append to enqueue and popleft to dequeue
        discovered = {start}  # hashset keeping track of already discovered nodes

        while len(queue) > 0:
            breadth = len(queue)  # get length of current breadth of nodes

            # iterate breadth of nodes
            for _ in range(breadth):
                curr = queue.popleft()  # pop node to process

                # process node
                if curr.is_unrevealed() and not curr.is_flagged():  # ignores already revealed or flagged tiles
                    # reveal (modified reveal)
                    curr.state = self.LOSS_REVEALED if curr.value is not True else self.MINE
                    self.draw_revealed(curr)

                # add adjacent nodes
                for adj in self.adjacent_nodes(curr):
                    if adj not in discovered:
                        queue.append(adj)
                        discovered.add(adj)

            # displays whole breadth of newly drawn nodes together
            self.update_display()
            self.delay()

    def level_order_win(self, start: Node):
        """ Traverses the whole board and recolors all mines, win procedure. """
        # Play victory sound!
        if hasattr(self, 'sound_manager') and self.sound_manager:
            self.sound_manager.play_sound('win')
            print("🎉 Victory sound played!")
        
        # Pet excited on win! 🐱
        if self.pet_enabled and hasattr(self, 'pet'):
            self.pet.on_win()
        
        queue = deque([start])  # append to enqueue and popleft to dequeue
        discovered = {start}  # hashset keeping track of already discovered nodes

        while len(queue) > 0:
            breadth = len(queue)  # get length of current breadth of nodes

            # iterate breadth of nodes
            for _ in range(breadth):
                curr = queue.popleft()  # pop node to process

                # process node
                if curr.is_mine():
                    # reveal (modified reveal)
                    curr.state = self.WIN_MINE
                    self.draw_revealed(curr)

                # add adjacent nodes
                for adj in self.adjacent_nodes(curr):
                    if adj not in discovered:
                        queue.append(adj)
                        discovered.add(adj)

            # displays whole breadth of newly drawn nodes together
            self.delay()
            self.update_display()
        
        # Check if player qualifies for ranking (only in classic mode)
        print(f"🏆 Checking ranking: mode={self.color_scheme}, difficulty={self.difficulty_name}, time={self.elapsed_time:.1f}s")
        
        if self.color_scheme == 'classic' and self.difficulty_name:
            final_time = self.elapsed_time
            is_top_10 = self.check_if_top_10(final_time)
            print(f"   Is top 10? {is_top_10}")
            
            if is_top_10:
                # Clear events from animation before showing dialog
                pygame.event.clear()
                
                # Show name input dialog
                print(f"🎉 Congratulations! Opening name input dialog...")
                player_name = self.show_name_input_dialog()
                if player_name:  # None if cancelled
                    self.add_to_rankings(player_name, final_time)
                    self.show_notification(f"🏆 Ranked! Check leaderboard!")
                else:
                    print("⏭️  Player skipped ranking entry")
            else:
                print(f"⏭️  Time not fast enough for top 10")
        else:
            print(f"⚠️  Ranking check failed: mode={self.color_scheme}, difficulty={self.difficulty_name}")
