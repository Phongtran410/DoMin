"""
Chế độ VS - Người chơi đấu với AI
Người chơi thi đấu trực tiếp với AI Solver trên cùng một bảng mìn
"""

import pygame
import random
import time
import os
from gui_solver import Solver
from gui_colors import *
from constants import *
from modern_button import ModernButton, ButtonStyle, ButtonGroup
from animation_manager import AnimationManager
from path_helper import get_base_path, get_resource_path


class VSMode(Solver):
    """Chế độ VS - Người chơi đấu với AI Solver với giao diện chia đôi màn hình"""
    
    def __init__(self, rows: int = 10, cols: int = 10, mine_spawn: float = 0.15, 
                 difficulty_level: str = 'medium', match_type: str = 'best_of_3',
                 win_height: int = 900):
        """Khởi tạo chế độ VS"""
        # Xác định kích thước bảng theo độ khó
        if difficulty_level == 'easy':
            rows, cols, mine_spawn = 9, 9, 0.12
        elif difficulty_level == 'medium':
            rows, cols, mine_spawn = 12, 12, 0.15
        elif difficulty_level == 'hard':
            rows, cols, mine_spawn = 16, 16, 0.18
        
        # Khởi tạo class cha
        super().__init__(rows, cols, mine_spawn, win_height, 
                        WIN_TITLE + " - VS MODE", 
                        color_scheme='classic')
        
        # Cấu hình
        self.difficulty_level = difficulty_level
        self.match_type = match_type
        
        # Hệ số tốc độ AI
        self.ai_speed_multiplier = {
            'easy': 0.5, 'medium': 1.0, 'hard': 2.0
        }[difficulty_level]
        
        # Theo dõi trận đấu
        self.rounds_needed = {
            'single': 1, 'best_of_3': 2, 'best_of_5': 3
        }[match_type]
        
        self.current_round = 1
        self.player_wins = 0
        self.ai_wins = 0
        self.round_history = []
        
        # Trạng thái
        self.round_started = False
        self.player_board_enabled = False
        self.game_over = False
        self.winner = None
        self.is_paused = False
        
        # Trạng thái đếm ngược
        self.countdown_active = False
        self.countdown_start_time = 0
        
        # AI handicap (delay at start based on difficulty)
        self.ai_handicap_moves = {'easy': 2, 'medium': 1, 'hard': 0}[difficulty_level]
        self.ai_can_move = False
        
        # Player stats
        self.player_start_time = None
        self.player_end_time = None
        self.player_move_count = 0
        self.player_mistakes = 0
        self.player_remaining_mines = self.mine_count
        
        # AI stats
        self.ai_start_time = None
        self.ai_end_time = None
        self.ai_move_count = 0
        self.ai_mistakes = 0
        self.ai_remaining_mines = self.mine_count
        self.ai_board_state = {}
        self.ai_flags = set()
        self.ai_mine_positions = set()  # Separate mines for AI board
        
        # Create AI board
        self.create_ai_board()
        
        # === NOTIFICATION SYSTEM ===
        self.notification_text = None
        self.notification_time = 0
        self.notification_duration = 2.0
        
        # === ANIMATION SYSTEM ===
        self.vs_animation_manager = AnimationManager()
        self.vs_animation_enabled = True
        
        # === OPTIMIZED LAYOUT CALCULATION ===
        # Layout structure (minimized padding for max board space):
        # [Task Bar: 60px] 
        # [Label: 30px]
        # [Board: maximized]
        # [Stats: 100px]
        
        self.task_bar_height = 60
        self.label_height = 30  # Compact labels
        self.stats_area_height = 100  # Compact stats
        self.board_spacing = 15  # Tighter spacing between boards
        
        # Minimal padding
        board_padding = 8
        
        # Calculate available space for boards
        vertical_used = self.task_bar_height + self.label_height + self.stats_area_height + board_padding * 2
        available_height = self.actual_win_height - vertical_used
        
        # Calculate board width (50% each with spacing between)
        horizontal_padding = board_padding * 2
        available_width = (self.actual_win_width - horizontal_padding - self.board_spacing) // 2
        
        # === MAXIMIZE CELL SIZE TO FIT PERFECTLY ===
        # Calculate optimal cell size to fill the space
        max_cell_width = available_width // self.cols
        max_cell_height = available_height // self.rows
        
        # Use the smaller of the two to ensure board fits both ways
        optimal_cell_size = min(max_cell_width, max_cell_height)
        
        # Apply optimal size (minimum 20px for visibility)
        self.cell_size = max(20, optimal_cell_size)
        print(f"📐 Optimized cell size: {self.cell_size}px (fit: {self.cols}x{self.rows} grid)")
        
        # Calculate actual board dimensions
        self.actual_board_width = self.cols * self.cell_size
        self.actual_board_height = self.rows * self.cell_size
        
        # Set viewport to exactly match board (no wasted space)
        self.board_viewport_width = self.actual_board_width
        self.board_viewport_height = self.actual_board_height
        
        # Calculate total width needed for both boards
        total_boards_width = self.board_viewport_width * 2 + self.board_spacing
        
        # Center both boards horizontally
        boards_start_x = (self.actual_win_width - total_boards_width) // 2
        
        # Center boards vertically in available space
        boards_start_y = self.task_bar_height + self.label_height + \
                        (available_height - self.board_viewport_height) // 2
        
        # Position player board (left)
        self.player_board_x = boards_start_x
        self.player_board_y = boards_start_y
        
        # Position AI board (right)
        self.ai_board_x = boards_start_x + self.board_viewport_width + self.board_spacing
        self.ai_board_y = boards_start_y
        
        # === RESET OFFSET FOR VS MODE ===
        self.offset_x = 0
        self.offset_y = 0
        
        # No centering offset needed - viewport matches board exactly
        self.board_offset_x = 0
        self.board_offset_y = 0
        
        # Debug: Print layout info
        self._print_layout_debug()
        
        # === RELOAD CELL IMAGES FOR VS MODE CELL SIZE ===
        self._reload_cell_images_for_vs()
        
        # === LOAD VS MODE UI RESOURCES (after layout is calculated) ===
        self._load_vs_mode_resources()
    
    def _print_layout_debug(self):
        """Print layout information for debugging"""
        print(f"\n🎮 VS Layout: {self.rows}×{self.cols} | Cell: {self.cell_size}px | Board: {self.board_viewport_width}×{self.board_viewport_height}px")
    
    def _reload_cell_images_for_vs(self):
        """Reload cell images scaled for VS mode cell size"""
        import os
        cells_dir = os.path.join('images', 'cells')
        
        # Calculate proper image size for VS mode cells (60% of cell)
        img_size = max(12, int(self.cell_size * 0.6))
        
        self.vs_cell_images = {}
        
        # Load and scale images
        try:
            mine_path = os.path.join(cells_dir, 'mine.png')
            if os.path.exists(mine_path):
                img = pygame.image.load(mine_path)
                self.vs_cell_images['mine'] = pygame.transform.smoothscale(img, (img_size, img_size))
            
            flag_path = os.path.join(cells_dir, 'flag.png')
            if os.path.exists(flag_path):
                img = pygame.image.load(flag_path)
                self.vs_cell_images['flag'] = pygame.transform.smoothscale(img, (img_size, img_size))
            
            # Load numbers
            numbers_dir = os.path.join(cells_dir, 'numbers')
            for i in range(1, 9):
                num_path = os.path.join(numbers_dir, f'{i}.png')
                if os.path.exists(num_path):
                    img = pygame.image.load(num_path)
                    self.vs_cell_images[i] = pygame.transform.smoothscale(img, (img_size, img_size))
            
            print(f"✅ VS Mode: Reloaded {len(self.vs_cell_images)} cell images at {img_size}px")
        except Exception as e:
            print(f"⚠️  VS Mode cell images error: {e}")
    
    def _load_vs_mode_resources(self):
        """Load UI resources for VS Mode from classic mode assets"""
        # === LOAD UI ICONS ===
        icon_dir = get_resource_path('icon')
        ui_elements_dir = get_resource_path('ui_elements')
        
        # Timer icon
        self.vs_timer_icon = None
        try:
            timer_path = os.path.join(icon_dir, 'timer.png')
            if os.path.exists(timer_path):
                self.vs_timer_icon = pygame.image.load(timer_path)
                self.vs_timer_icon = pygame.transform.scale(self.vs_timer_icon, (24, 24))
        except Exception as e:
            print(f"⚠️  Could not load timer icon: {e}")
        
        # Boom icon for mine count
        self.vs_boom_icon = None
        try:
            boom_path = os.path.join(icon_dir, 'boom.png')
            if os.path.exists(boom_path):
                self.vs_boom_icon = pygame.image.load(boom_path)
                self.vs_boom_icon = pygame.transform.scale(self.vs_boom_icon, (24, 24))
        except Exception as e:
            print(f"⚠️  Could not load boom icon: {e}")
        
        # Music icons (from images folder)
        self.vs_sound_on_icon = None
        self.vs_sound_off_icon = None
        try:
            images_dir = get_resource_path('images')
            music_on_path = os.path.join(images_dir, 'music on.png')
            if os.path.exists(music_on_path):
                self.vs_sound_on_icon = pygame.image.load(music_on_path)
                self.vs_sound_on_icon = pygame.transform.scale(self.vs_sound_on_icon, (28, 28))
            
            music_off_path = os.path.join(images_dir, 'music off.png')
            if os.path.exists(music_off_path):
                self.vs_sound_off_icon = pygame.image.load(music_off_path)
                self.vs_sound_off_icon = pygame.transform.scale(self.vs_sound_off_icon, (28, 28))
        except Exception as e:
            print(f"⚠️  Could not load music icons: {e}")
        
        # === CREATE MODERN BUTTONS ===
        self._init_vs_buttons()
    
    def _init_vs_buttons(self):
        """Initialize modern styled buttons for VS Mode"""
        self.vs_button_group = ButtonGroup()
        
        # Task bar rect for positioning
        task_bar_rect = pygame.Rect(
            self.ui_frame_padding,
            self.ui_frame_padding,
            self.actual_win_width - self.ui_frame_padding * 2,
            self.task_bar_height
        )
        
        # EXIT button (right side)
        self.vs_exit_button = ModernButton(
            x=task_bar_rect.right - 80,
            y=task_bar_rect.centery - 18,
            width=65,
            height=36,
            text="EXIT",
            style=ButtonStyle.DANGER,
            callback=None
        )
        self.vs_button_group.add(self.vs_exit_button)
        
        # SOUND button (next to exit) - Icon only style
        sound_icon = self.vs_sound_on_icon if (hasattr(self, 'music_enabled') and self.music_enabled) else self.vs_sound_off_icon
        self.vs_sound_button = ModernButton(
            x=task_bar_rect.right - 125,
            y=task_bar_rect.centery - 18,
            width=40,
            height=36,
            text="",
            style=ButtonStyle.ICON,
            icon=sound_icon,
            callback=None
        )
        self.vs_button_group.add(self.vs_sound_button)
        
        # SAVE button (next to sound)
        self.vs_save_button = ModernButton(
            x=task_bar_rect.right - 195,
            y=task_bar_rect.centery - 18,
            width=65,
            height=36,
            text="💾 SAVE",
            style=ButtonStyle.SUCCESS,
            callback=None
        )
        self.vs_button_group.add(self.vs_save_button)
    
    def show_notification(self, text):
        """Show a temporary notification message"""
        self.notification_text = text
        self.notification_time = time.time()
    
    def draw_notification(self):
        """Draw notification if active"""
        if not self.notification_text:
            return
        if time.time() - self.notification_time >= self.notification_duration:
            self.notification_text = None
            return
        
        # Calculate fade effect
        elapsed = time.time() - self.notification_time
        alpha_factor = 1.0 - (elapsed / self.notification_duration)
        
        # Notification background
        notif_width = 350
        notif_height = 60
        notif_x = (self.actual_win_width - notif_width) // 2
        notif_y = self.actual_win_height - 100
        
        # Create semi-transparent surface
        notif_surface = pygame.Surface((notif_width, notif_height), pygame.SRCALPHA)
        
        # Background with fade
        bg_alpha = int(200 * alpha_factor)
        pygame.draw.rect(notif_surface, (30, 30, 30, bg_alpha), 
                        notif_surface.get_rect(), border_radius=12)
        
        # Border
        border_alpha = int(255 * alpha_factor)
        pygame.draw.rect(notif_surface, (100, 200, 100, border_alpha), 
                        notif_surface.get_rect(), width=2, border_radius=12)
        
        # Text
        font = pygame.font.Font(None, 28)
        text_surf = font.render(self.notification_text, True, WHITE)
        text_rect = text_surf.get_rect(center=(notif_width // 2, notif_height // 2))
        notif_surface.blit(text_surf, text_rect)
        
        self.window.blit(notif_surface, (notif_x, notif_y))
    
    def run_countdown(self):
        """Run 3-2-1-GO countdown before round starts"""
        clock = pygame.time.Clock()
        countdown_duration = 800  # ms per number
        
        for count in [3, 2, 1, "GO!"]:
            start_time = pygame.time.get_ticks()
            
            while pygame.time.get_ticks() - start_time < countdown_duration:
                # Handle events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        return False
                
                # Draw game screen
                self.draw_vs_screen()
                
                # Draw countdown overlay
                self.draw_countdown_overlay(count, (pygame.time.get_ticks() - start_time) / countdown_duration)
                
                pygame.display.flip()
                clock.tick(60)
        
        return True
    
    def draw_countdown_overlay(self, count, progress):
        """Draw countdown number with animation"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.window.blit(overlay, (0, 0))
        
        # Calculate scale animation (start big, shrink)
        scale = 1.5 - (progress * 0.5)
        
        # Center position
        center_x = self.actual_win_width // 2
        center_y = self.actual_win_height // 2
        
        # Draw count - use explicit RGB tuples
        if count == "GO!":
            base_size = 120
            color = (0, 255, 0)  # GREEN
        else:
            base_size = 180
            color = (255, 255, 255) if count > 1 else (255, 200, 100)  # WHITE or orange
        
        font_size = int(base_size * scale)
        font = pygame.font.Font(None, font_size)
        
        # Shadow
        shadow_text = font.render(str(count), True, (30, 30, 30))
        shadow_rect = shadow_text.get_rect(center=(center_x + 4, center_y + 4))
        self.window.blit(shadow_text, shadow_rect)
        
        # Main text
        text = font.render(str(count), True, color)
        text_rect = text.get_rect(center=(center_x, center_y))
        self.window.blit(text, text_rect)
        
        # Draw ring around number (simple version without alpha)
        ring_radius = int(100 * scale)
        if ring_radius > 10:
            # Use simple color without alpha for compatibility
            pygame.draw.circle(self.window, color, (center_x, center_y), ring_radius, 4)
    
    def toggle_pause(self):
        """Toggle pause state"""
        if not self.round_started or self.game_over:
            return
        
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.show_notification("⏸️ PAUSED - Press P to resume")
            print("⏸️ Game paused")
        else:
            self.show_notification("▶️ RESUMED")
            print("▶️ Game resumed")
    
    def draw_pause_overlay(self):
        """Draw pause overlay"""
        if not self.is_paused:
            return
        
        # Dark overlay
        overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.window.blit(overlay, (0, 0))
        
        # Pause panel
        panel_width, panel_height = 300, 150
        panel_x = (self.actual_win_width - panel_width) // 2
        panel_y = (self.actual_win_height - panel_height) // 2
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        
        # Panel background
        pygame.draw.rect(self.window, (40, 45, 55), panel_rect, border_radius=15)
        pygame.draw.rect(self.window, (100, 110, 130), panel_rect, width=3, border_radius=15)
        
        # Pause text
        title_font = pygame.font.Font(None, 56)
        title = title_font.render("⏸️ PAUSED", True, WHITE)
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 50))
        self.window.blit(title, title_rect)
        
        # Hint
        hint_font = pygame.font.Font(None, 28)
        hint = hint_font.render("Press P to resume", True, (180, 180, 180))
        hint_rect = hint.get_rect(center=(panel_x + panel_width // 2, panel_y + 100))
        self.window.blit(hint, hint_rect)
    
    def draw_vs_logo(self):
        """Draw animated VS logo between the two boards"""
        # Position between boards
        center_x = self.actual_win_width // 2
        center_y = self.player_board_y + self.board_viewport_height // 2
        
        # Pulsing animation
        pulse = abs((pygame.time.get_ticks() % 2000) - 1000) / 1000.0
        
        # VS circle background
        circle_radius = 35 + int(5 * pulse)
        
        # Glow effect
        glow_surface = pygame.Surface((circle_radius * 3, circle_radius * 3), pygame.SRCALPHA)
        glow_alpha = int(100 + 50 * pulse)
        pygame.draw.circle(glow_surface, (255, 200, 50, glow_alpha), 
                          (circle_radius * 1.5, circle_radius * 1.5), circle_radius + 10)
        glow_rect = glow_surface.get_rect(center=(center_x, center_y))
        self.window.blit(glow_surface, glow_rect)
        
        # Main circle
        pygame.draw.circle(self.window, (60, 60, 80), (center_x, center_y), circle_radius)
        pygame.draw.circle(self.window, (255, 200, 50), (center_x, center_y), circle_radius, 3)
        
        # VS text
        vs_font = pygame.font.Font(None, 36)
        vs_text = vs_font.render("VS", True, (255, 200, 50))
        vs_rect = vs_text.get_rect(center=(center_x, center_y))
        self.window.blit(vs_text, vs_rect)
    
    def create_ai_board(self):
        """Create AI board with DIFFERENT random mine layout for fairness"""
        import random
        
        # Generate random mine positions for AI (different from player)
        all_positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        
        # Exclude the first drop position if it exists (same safe start)
        if hasattr(self, 'first_drop') and self.first_drop:
            first_row, first_col = self.first_drop
            # Exclude first drop and adjacent cells
            excluded = set()
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = first_row + dr, first_col + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        excluded.add((nr, nc))
            available = [pos for pos in all_positions if pos not in excluded]
        else:
            available = all_positions
        
        # Random select mine positions for AI
        self.ai_mine_positions = set(random.sample(available, min(self.mine_count, len(available))))
        
        # Calculate values for each cell based on AI mines
        self.ai_board_state = {}
        for row in range(self.rows):
            for col in range(self.cols):
                coord = (row, col)
                if coord in self.ai_mine_positions:
                    value = -1  # Mine
                else:
                    # Count adjacent mines
                    adjacent_mines = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = row + dr, col + dc
                            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                                if (nr, nc) in self.ai_mine_positions:
                                    adjacent_mines += 1
                    value = adjacent_mines
                
                self.ai_board_state[coord] = {
                    'revealed': False,
                    'flagged': False,
                    'value': value
                }
        
        print(f"🎲 AI board created with {len(self.ai_mine_positions)} random mines (different from player)")
    
    # === SAVE/LOAD FUNCTIONS ===
    def save_vs_game(self):
        """Save VS Mode game state to file."""
        from datetime import datetime
        import json
        
        try:
            saves_dir = get_resource_path('saves')
            os.makedirs(saves_dir, exist_ok=True)
            saves_file = os.path.join(saves_dir, 'vs_saves.json')
            
            # Load existing saves
            try:
                with open(saves_file, 'r') as f:
                    saves = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                saves = []
            
            # Create save data
            save_data = {
                'timestamp': datetime.now().isoformat(),
                'rows': self.rows,
                'cols': self.cols,
                'mine_spawn': self.mine_spawn,
                'difficulty_level': self.difficulty_level,
                'match_type': self.match_type,
                'current_round': self.current_round,
                'player_wins': self.player_wins,
                'ai_wins': self.ai_wins,
                'round_history': self.round_history,
                # Board state (for current round if in progress)
                'board_state': self._serialize_board(),
                'ai_board_state': {str(k): v for k, v in self.ai_board_state.items()},
                'ai_mine_positions': [list(pos) for pos in self.ai_mine_positions],
                # Game stats (Fix #2: Save complete stats)
                'player_move_count': self.player_move_count,
                'ai_move_count': self.ai_move_count,
                'player_mistakes': self.player_mistakes,
                'ai_mistakes': self.ai_mistakes,
                'player_remaining_mines': self.player_remaining_mines,
                'ai_remaining_mines': self.ai_remaining_mines,
                'round_started': self.round_started,
                'game_over': self.game_over,
            }
            
            # Add to saves (max 5 saves)
            saves.insert(0, save_data)
            saves = saves[:5]
            
            # Save to file
            with open(saves_file, 'w') as f:
                json.dump(saves, f, indent=2)
            
            print(f"✅ VS Game saved!")
            self.show_notification("💾 Game Saved!")
            return True
        except Exception as e:
            print(f"❌ Error saving VS game: {e}")
            return False
    
    def _serialize_board(self):
        """Serialize player board state."""
        board_data = []
        for row in range(self.rows):
            row_data = []
            for col in range(self.cols):
                node = self.board[row][col]
                row_data.append({
                    'revealed': node.is_revealed(),
                    'flagged': node.is_flagged(),
                    'value': node.value if not node.is_mine() else -1,
                    'is_mine': node.is_mine()
                })
            board_data.append(row_data)
        return board_data
    
    def load_vs_game(self, save_data):
        """Load VS Mode game state from save data."""
        import ast
        try:
            # Restore match state
            self.current_round = save_data.get('current_round', 1)
            self.player_wins = save_data.get('player_wins', 0)
            self.ai_wins = save_data.get('ai_wins', 0)
            self.round_history = save_data.get('round_history', [])
            
            # Restore AI mine positions (different from player)
            ai_mine_positions = save_data.get('ai_mine_positions', [])
            self.ai_mine_positions = {tuple(pos) for pos in ai_mine_positions}
            
            # Restore game stats (Fix #2: Load complete stats)
            self.player_move_count = save_data.get('player_move_count', 0)
            self.ai_move_count = save_data.get('ai_move_count', 0)
            self.player_mistakes = save_data.get('player_mistakes', 0)
            self.ai_mistakes = save_data.get('ai_mistakes', 0)
            self.player_remaining_mines = save_data.get('player_remaining_mines', self.mine_count)
            self.ai_remaining_mines = save_data.get('ai_remaining_mines', self.mine_count)
            self.round_started = save_data.get('round_started', False)
            self.game_over = save_data.get('game_over', False)
            
            # Restore player board
            board_data = save_data.get('board_state', [])
            if board_data:
                for row in range(min(len(board_data), self.rows)):
                    for col in range(min(len(board_data[row]), self.cols)):
                        cell = board_data[row][col]
                        node = self.board[row][col]
                        
                        # Set mine
                        if cell.get('is_mine', False):
                            node.value = True
                        else:
                            node.value = cell.get('value', 0)
                        
                        # Set state
                        if cell.get('revealed', False):
                            node.reveal()
                        elif cell.get('flagged', False):
                            node.flag()
            
            # Restore AI board state (Fix #3: Use ast.literal_eval for safer parsing)
            ai_state = save_data.get('ai_board_state', {})
            self.ai_board_state = {}
            for key, value in ai_state.items():
                try:
                    # Try ast.literal_eval first (handles both "(1, 2)" and "(1,2)")
                    coord = ast.literal_eval(key)
                except (ValueError, SyntaxError):
                    # Fallback to manual parsing
                    coord = tuple(map(int, key.strip('()').replace(' ', '').split(',')))
                self.ai_board_state[coord] = value
            
            print(f"✅ VS Game loaded! Round {self.current_round}, Score: {self.player_wins}-{self.ai_wins}")
            return True
        except Exception as e:
            print(f"❌ Error loading VS game: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def play_vs_mode(self):
        """Main entry point"""
        pygame.init()
        
        while self.player_wins < self.rounds_needed and self.ai_wins < self.rounds_needed:
            print(f"\n{'='*60}")
            print(f"🎮 ROUND {self.current_round}")
            print(f"   Player: {self.player_wins} | AI: {self.ai_wins}")
            print(f"{'='*60}\n")
            
            round_result = self.play_round()
            
            if round_result == 'quit':
                break
            
            if round_result == 'player':
                self.player_wins += 1
            elif round_result == 'ai':
                self.ai_wins += 1
            
            self.round_history.append({
                'round': self.current_round,
                'winner': round_result,
                'player_time': (self.player_end_time - self.player_start_time) if (self.player_end_time and self.player_start_time) else None,
                'ai_time': (self.ai_end_time - self.ai_start_time) if (self.ai_end_time and self.ai_start_time) else None,
                'player_moves': self.player_move_count,
                'ai_moves': self.ai_move_count
            })
            
            if self.player_wins >= self.rounds_needed or self.ai_wins >= self.rounds_needed:
                self.show_match_result()
                break
            
            self.current_round += 1
            self.reset_round()
        
        pygame.display.quit()
        print("✅ VS Mode ended")
    
    def play_round(self):
        """Play one round"""
        # Reset state
        self.round_started = False
        self.player_board_enabled = False
        self.game_over = False
        self.winner = None
        self.is_paused = False
        self.ai_can_move = False  # AI waits for handicap
        
        # Draw initial
        self.draw_vs_screen()
        pygame.display.flip()
        
        # Wait for START
        start_result = self.wait_for_start_button()
        if start_result == 'quit':
            return 'quit'
        
        # Run countdown animation
        if not self.run_countdown():
            return 'quit'
        
        # Start round
        self.round_started = True
        self.player_board_enabled = True
        
        # Reset stats (timer starts after first move)
        self.player_start_time = None  # Will be set on first move
        self.ai_start_time = None      # Will be set on first move
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_mistakes = 0
        self.ai_mistakes = 0
        
        # Run game
        result = self.run_simultaneous_game()
        return result
    
    def wait_for_start_button(self):
        """Wait for START button"""
        clock = pygame.time.Clock()
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return 'quit'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Check START button
                    start_rect = self.get_start_button_rect()
                    if start_rect.collidepoint(mouse_pos):
                        return 'start'
                    
                    # Check EXIT
                    if self.is_click_on_exit_button(mouse_pos):
                        return 'quit'
                    
                    # Check SOUND
                    if self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self.update_sound_button_icon()
                    
                    # Check SAVE
                    if self.is_click_on_save_button(mouse_pos):
                        self.save_vs_game()
            
            self.draw_vs_screen()
            self.draw_start_button()
            pygame.display.flip()
            clock.tick(60)
    
    def get_start_button_rect(self):
        """Get START button rect"""
        button_width, button_height = 120, 50
        button_x = self.actual_win_width // 2 - button_width // 2
        button_y = self.task_bar_height // 2 - button_height // 2 + self.ui_frame_padding
        return pygame.Rect(button_x, button_y, button_width, button_height)
    
    def draw_start_button(self):
        """Draw START button with modern animated styling"""
        if self.round_started:
            return
        
        rect = self.get_start_button_rect()
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = rect.collidepoint(mouse_pos)
        
        # Pulsing animation
        pulse = abs((pygame.time.get_ticks() % 1000) - 500) / 500.0
        
        # Base colors
        if is_hovered:
            base_color = (80, 220, 80)
            border_color = (150, 255, 150)
        else:
            base_color = (60 + int(30 * pulse), 160 + int(40 * pulse), 60)
            border_color = (100 + int(50 * pulse), 230 + int(25 * pulse), 100)
        
        # Draw shadow
        shadow_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.width, rect.height)
        pygame.draw.rect(self.window, (20, 40, 20), shadow_rect, border_radius=12)
        
        # Draw gradient background
        for i in range(rect.height):
            progress = i / rect.height
            color = (
                int(base_color[0] * (1 - progress * 0.3)),
                int(base_color[1] * (1 - progress * 0.2)),
                int(base_color[2] * (1 - progress * 0.3))
            )
            pygame.draw.line(self.window, color,
                           (rect.left + 5, rect.top + i),
                           (rect.right - 5, rect.top + i))
        
        # Draw rounded border
        pygame.draw.rect(self.window, border_color, rect, width=3, border_radius=12)
        
        # Draw text with shadow
        font = pygame.font.Font(None, 38)
        
        # Text shadow
        shadow_text = font.render("▶ START", True, (20, 60, 20))
        shadow_text_rect = shadow_text.get_rect(center=(rect.centerx + 2, rect.centery + 2))
        self.window.blit(shadow_text, shadow_text_rect)
        
        # Main text
        text = font.render("▶ START", True, WHITE)
        text_rect = text.get_rect(center=rect.center)
        self.window.blit(text, text_rect)
    
    def reset_round(self):
        """Reset for new round"""
        self.new_game()
        self.create_ai_board()
        self.player_remaining_mines = self.mine_count
        self.ai_remaining_mines = self.mine_count
        self.ai_can_move = False  # Reset AI handicap
        self.is_paused = False
    
    def run_simultaneous_game(self):
        """Run game with player and AI simultaneously"""
        clock = pygame.time.Clock()
        
        # Wait for player's first move
        first_move_result = self.wait_for_first_move()
        if first_move_result == 'quit':
            return 'quit'
        
        # AI starts at same position
        if self.first_drop:
            self.ai_first_move(self.first_drop)
        
        # Check AI handicap - AI can start moving after player makes enough moves
        if self.player_move_count >= self.ai_handicap_moves:
            self.ai_can_move = True
        
        # Main game loop
        while not self.game_over:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'quit'
                    elif event.key == pygame.K_p:  # Pause toggle
                        self.toggle_pause()
                    elif event.key == pygame.K_s:  # Save game
                        self.save_vs_game()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.is_paused:
                        continue  # Ignore clicks when paused
                    
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if self.is_click_on_exit_button(mouse_pos):
                        return 'quit'
                    if self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self.update_sound_button_icon()
                        continue
                    if self.is_click_on_save_button(mouse_pos):
                        self.save_vs_game()
                        continue
                    
                    # Player actions
                    if event.button == 1:  # Left click
                        self.handle_player_click(mouse_pos)
                    elif event.button == 3:  # Right click
                        self.handle_player_flag(mouse_pos)
            
            # Check AI handicap - enable AI after player makes enough moves
            if not self.ai_can_move and self.player_move_count >= self.ai_handicap_moves:
                self.ai_can_move = True
                if self.ai_handicap_moves > 0:
                    self.show_notification(f"🤖 AI is now active!")
            
            # AI move (only if not paused and handicap cleared)
            if not self.is_paused and self.ai_can_move and not self.ai_finished():
                self.ai_make_move()
            
            # Check end (only if not paused)
            if not self.is_paused and self.check_round_end():
                self.game_over = True
                self.show_round_result()
                pygame.time.wait(3000)
                return self.winner
            
            # Draw
            self.draw_vs_screen()
            
            # Draw pause overlay if paused
            self.draw_pause_overlay()
            
            pygame.display.flip()
            clock.tick(60)  # 60 FPS for smooth animations
        
        return self.winner if self.winner else 'quit'
    
    def wait_for_first_move(self):
        """Wait for player's first move"""
        clock = pygame.time.Clock()
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return 'quit'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if self.is_click_on_exit_button(mouse_pos):
                        return 'quit'
                    if self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self.update_sound_button_icon()
                        continue
                    if self.is_click_on_save_button(mouse_pos):
                        self.save_vs_game()
                        continue
                    
                    if self.is_click_on_player_board(mouse_pos):
                        node = self.get_clicked_node_from_pos(mouse_pos)
                        if node:
                            self.first_drop = node.get_coord()
                            node = self.generate_empty_drop(node)
                            # Recreate AI board after regeneration
                            self.create_ai_board()
                            # Start timer on first move
                            self.player_start_time = time.time()
                            self.ai_start_time = time.time()
                            self.reveal(node)
                            self.player_move_count += 1
                            return 'started'
            
            self.draw_vs_screen()
            pygame.display.flip()
            clock.tick(60)
    
    def handle_player_click(self, mouse_pos):
        """Handle player left click (reveal) with animation effects"""
        if not self.player_board_enabled or self.game_over:
            return
        if not self.is_click_on_player_board(mouse_pos):
            return
        
        node = self.get_clicked_node_from_pos(mouse_pos)
        if not node or node.is_flagged() or node.is_revealed():
            return
        
        # Calculate screen position for effects
        cell_screen_x = self.player_board_x + node.col * self.cell_size
        cell_screen_y = self.player_board_y + node.row * self.cell_size
        
        if node.is_mine():
            node.exploded = True
            node.reveal()
            self.player_end_time = time.time()
            self.player_mistakes += 1
            self.winner = 'ai'
            self.game_over = True
            
            # Explosion effect with screen shake
            if self.vs_animation_enabled:
                self.vs_animation_manager.trigger_explosion(
                    cell_screen_x, cell_screen_y, self.cell_size,
                    shake_intensity=15, shake_duration=0.3
                )
                self._run_vs_explosion_animation()
            
            # Play boom sound
            if hasattr(self, 'sound_manager') and self.sound_manager:
                self.sound_manager.play_sound('boom')
            elif hasattr(self, 'boom_sound') and self.boom_sound:
                self.boom_sound.play()
            self.reveal_all_player_mines()
        else:
            # Shatter effect for normal reveal
            if self.vs_animation_enabled:
                self.vs_animation_manager.create_shatter_effect(
                    cell_screen_x, cell_screen_y, self.cell_size,
                    cell_color=(200, 200, 200)
                )
            
            self.reveal(node)
            self.player_move_count += 1
            
            # Play reveal sound
            if hasattr(self, 'sound_manager') and self.sound_manager:
                self.sound_manager.play_sound('reveal')
            
            if self.is_win():
                self.player_end_time = time.time()
                self.winner = 'player'
                self.game_over = True
    
    def handle_player_flag(self, mouse_pos):
        """Handle player right click (flag)"""
        if not self.player_board_enabled or self.game_over:
            return
        if not self.is_click_on_player_board(mouse_pos):
            return
        
        node = self.get_clicked_node_from_pos(mouse_pos)
        if not node or node.is_revealed():
            return
        
        self.flag(node)
        if node.is_flagged():
            self.player_remaining_mines -= 1
        else:
            self.player_remaining_mines += 1
        
        if self.is_win():
            self.player_end_time = time.time()
            self.winner = 'player'
            self.game_over = True
    
    def is_click_on_player_board(self, mouse_pos):
        """Check if click on player board"""
        x, y = mouse_pos
        return (self.player_board_x <= x <= self.player_board_x + self.board_viewport_width and
                self.player_board_y <= y <= self.player_board_y + self.board_viewport_height)
    
    def get_clicked_node_from_pos(self, mouse_pos):
        """Get node from mouse position"""
        x, y = mouse_pos
        # Convert to board-relative coordinates
        board_x = x - self.player_board_x - self.board_offset_x
        board_y = y - self.player_board_y - self.board_offset_y
        
        # Convert to cell coordinates
        row = int(board_y // self.cell_size)
        col = int(board_x // self.cell_size)
        
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.board[row][col]
        return None
    
    def reveal_all_player_mines(self):
        """Reveal all mines on player board"""
        for node in self.loop_all_nodes():
            if node.is_mine():
                node.reveal()
    
    def _run_vs_explosion_animation(self):
        """Run explosion animation with screen shake for VS mode"""
        if not self.vs_animation_enabled:
            return
        
        clock = pygame.time.Clock()
        max_frames = 45  # ~0.75 seconds at 60 FPS for enhanced effects
        frame = 0
        
        while frame < max_frames and self.vs_animation_manager.has_pending_animations():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
            
            # Update particles and shake
            self.vs_animation_manager.update_particles()
            
            # Draw with shake
            shake_x, shake_y = self.vs_animation_manager.get_shake_offset()
            
            # Draw screen
            self.draw_vs_screen()
            
            # Capture screen for heat distortion effect (always use real distortion)
            screen_copy = self.window.copy()
            self.vs_animation_manager.draw_particles(self.window, screen_copy)
            
            pygame.display.flip()
            clock.tick(60)
            frame += 1
        
        # Clear all explosion effects
        self.vs_animation_manager.particles.clear()
        self.vs_animation_manager.fragments.clear()
        self.vs_animation_manager.shockwaves.clear()
        self.vs_animation_manager.flashes.clear()
        self.vs_animation_manager.sparks.clear()
        self.vs_animation_manager.embers.clear()
        self.vs_animation_manager.heat_distortions.clear()
        self.vs_animation_manager.screen_shake.stop()
    
    def reveal(self, node, play_sound: bool = True):
        """Override parent's reveal to not draw directly to window.
        VS Mode handles drawing separately via draw_vs_screen().
        """
        # Play reveal sound effect
        if play_sound:
            if hasattr(self, 'sound_manager') and self.sound_manager:
                self.sound_manager.play_sound('reveal')
            elif hasattr(self, 'reveal_sound') and self.reveal_sound:
                self.reveal_sound.play()
        
        # Flood fill if revealed node is empty (zero)
        if node.value == 0:
            self.vs_floodfill(node)
        else:
            # Just reveal without drawing (VS mode draws separately)
            node.reveal()
            self.revealed_count += 1
    
    def vs_floodfill(self, start):
        """Flood fill for VS mode - reveals nodes without drawing to window"""
        from collections import deque
        queue = deque([start])
        discovered = {start}
        
        while len(queue) > 0:
            curr = queue.popleft()
            
            # Reveal node (without drawing)
            curr.reveal()
            self.revealed_count += 1
            
            if curr.value != 0:
                continue
            
            # Add adjacent nodes
            for adj in self.adjacent_nodes(curr):
                if adj not in discovered and adj.is_unrevealed():
                    queue.append(adj)
                    discovered.add(adj)
    
    def ai_first_move(self, coord):
        """AI's first move"""
        self.ai_board_state[coord]['revealed'] = True
        self.ai_move_count += 1
        
        # Flood fill if 0
        if self.ai_board_state[coord]['value'] == 0:
            self.ai_reveal_flood(coord)
    
    def ai_make_move(self):
        """AI makes one move"""
        if self.game_over:
            return
        
        # AI speed
        delay = SOLVER_WAIT / self.ai_speed_multiplier
        time.sleep(delay)
        
        # Strategy 1: Flag obvious mines
        if self.ai_flag_obvious_mines():
            return
        
        # Strategy 2: Reveal safe cells
        safe_moves = self.find_safe_moves_ai()
        if safe_moves:
            coord = random.choice(list(safe_moves))
            self.ai_reveal_cell(coord)
            return
        
        # Strategy 3: Educated guess (frontier)
        frontier = self.get_ai_frontier()
        if frontier:
            coord = random.choice(list(frontier))
            self.ai_reveal_cell(coord)
            return
        
        # Strategy 4: Random guess
        unrevealed = self.get_ai_unrevealed()
        if unrevealed:
            coord = random.choice(list(unrevealed))
            self.ai_reveal_cell(coord)
    
    def ai_flag_obvious_mines(self):
        """Flag obvious mines"""
        flagged = False
        
        for coord, state in self.ai_board_state.items():
            if not state['revealed'] or state['value'] <= 0:
                continue
            
            neighbors = self.get_ai_neighbors(coord)
            unrevealed = [n for n in neighbors if not self.ai_board_state[n]['revealed'] 
                         and not self.ai_board_state[n]['flagged']]
            flagged_count = sum(1 for n in neighbors if self.ai_board_state[n]['flagged'])
            
            mines_left = state['value'] - flagged_count
            if mines_left > 0 and len(unrevealed) == mines_left:
                for n in unrevealed:
                    self.ai_board_state[n]['flagged'] = True
                    self.ai_remaining_mines -= 1
                    flagged = True
        
        return flagged
    
    def find_safe_moves_ai(self):
        """Find safe moves for AI"""
        safe = set()
        
        for coord, state in self.ai_board_state.items():
            if not state['revealed'] or state['value'] <= 0:
                continue
            
            neighbors = self.get_ai_neighbors(coord)
            unrevealed = [n for n in neighbors if not self.ai_board_state[n]['revealed']
                         and not self.ai_board_state[n]['flagged']]
            flagged_count = sum(1 for n in neighbors if self.ai_board_state[n]['flagged'])
            
            if flagged_count == state['value']:
                safe.update(unrevealed)
        
        return safe
    
    def ai_reveal_cell(self, coord):
        """AI reveals a cell"""
        if self.ai_board_state[coord]['revealed'] or self.ai_board_state[coord]['flagged']:
            return
        
        if coord in self.ai_mine_positions:
            # AI hit mine
            self.ai_board_state[coord]['revealed'] = True
            self.ai_end_time = time.time()
            self.ai_mistakes += 1
            self.winner = 'player'
            self.game_over = True
            self.reveal_all_ai_mines()
        else:
            # Safe
            self.ai_board_state[coord]['revealed'] = True
            self.ai_move_count += 1
            
            if self.ai_board_state[coord]['value'] == 0:
                self.ai_reveal_flood(coord)
            
            if self.ai_check_win():
                self.ai_end_time = time.time()
                self.winner = 'ai'
                self.game_over = True
    
    def ai_reveal_flood(self, start_coord):
        """Flood fill for AI"""
        queue = [start_coord]
        visited = {start_coord}
        
        while queue:
            coord = queue.pop(0)
            neighbors = self.get_ai_neighbors(coord)
            
            for n in neighbors:
                if n in visited:
                    continue
                if self.ai_board_state[n]['revealed'] or self.ai_board_state[n]['flagged']:
                    continue
                
                self.ai_board_state[n]['revealed'] = True
                visited.add(n)
                
                if self.ai_board_state[n]['value'] == 0:
                    queue.append(n)
    
    def get_ai_neighbors(self, coord):
        """Get neighbors"""
        row, col = coord
        neighbors = []
        
        for dr, dc in ADJACENT_COORDS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                neighbors.append((nr, nc))
        
        return neighbors
    
    def get_ai_frontier(self):
        """Get frontier cells"""
        frontier = set()
        
        for coord, state in self.ai_board_state.items():
            if state['revealed']:
                neighbors = self.get_ai_neighbors(coord)
                for n in neighbors:
                    if not self.ai_board_state[n]['revealed'] and not self.ai_board_state[n]['flagged']:
                        frontier.add(n)
        
        return frontier
    
    def get_ai_unrevealed(self):
        """Get all unrevealed"""
        return [coord for coord, state in self.ai_board_state.items() 
                if not state['revealed'] and not state['flagged']]
    
    def ai_finished(self):
        """Check if AI finished"""
        return self.ai_check_win() or self.game_over
    
    def ai_check_win(self):
        """Check if AI won"""
        revealed_count = sum(1 for state in self.ai_board_state.values() if state['revealed'])
        return revealed_count == self.rows * self.cols - self.mine_count
    
    def reveal_all_ai_mines(self):
        """Reveal all AI mines"""
        for coord in self.ai_mine_positions:
            self.ai_board_state[coord]['revealed'] = True
    
    def check_round_end(self):
        """Check if round ended"""
        # Player finished
        if self.is_win() and not self.player_end_time:
            self.player_end_time = time.time()
            if not self.ai_check_win():
                self.winner = 'player'
                return True
        
        # AI finished
        if self.ai_check_win() and not self.ai_end_time:
            self.ai_end_time = time.time()
            if not self.is_win():
                self.winner = 'ai'
                return True
        
        # Both finished - compare
        if self.player_end_time and self.ai_end_time:
            player_score = self.calculate_score('player')
            ai_score = self.calculate_score('ai')
            self.winner = 'player' if player_score > ai_score else 'ai'
            return True
        
        return self.game_over
    
    def calculate_score(self, who):
        """Calculate score"""
        if who == 'player':
            if not self.player_end_time or not self.player_start_time:
                return 0
            time_taken = self.player_end_time - self.player_start_time
            moves = self.player_move_count
            mistakes = self.player_mistakes
        else:
            if not self.ai_end_time or not self.ai_start_time:
                return 0
            time_taken = self.ai_end_time - self.ai_start_time
            moves = self.ai_move_count
            mistakes = self.ai_mistakes
        
        # Scoring
        score = 1000
        score += max(0, 500 - int(time_taken * 10))
        score += max(0, 300 - moves * 2)
        score -= mistakes * 100
        
        return score
    
    def show_round_result(self):
        """Show round result with enhanced visuals"""
        # Draw result overlay with gradient
        overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
        
        # Gradient overlay
        for i in range(self.actual_win_height):
            progress = i / self.actual_win_height
            alpha = int(150 + 50 * progress)
            overlay.fill((0, 0, 0, alpha), (0, i, self.actual_win_width, 1))
        
        self.window.blit(overlay, (0, 0))
        
        # Winner panel
        panel_width, panel_height = 500, 200
        panel_x = (self.actual_win_width - panel_width) // 2
        panel_y = (self.actual_win_height - panel_height) // 2
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        
        # Panel background with gradient
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        if self.winner == 'player':
            base_color = (20, 60, 30)
            border_color = GREEN
        else:
            base_color = (20, 30, 60)
            border_color = (100, 150, 255)
        
        for i in range(panel_height):
            progress = i / panel_height
            color = (
                int(base_color[0] * (1 + progress * 0.5)),
                int(base_color[1] * (1 + progress * 0.5)),
                int(base_color[2] * (1 + progress * 0.5)),
                220
            )
            pygame.draw.line(panel_surface, color, (0, i), (panel_width, i))
        
        self.window.blit(panel_surface, (panel_x, panel_y))
        
        # Panel border with glow
        pygame.draw.rect(self.window, border_color, panel_rect, width=4, border_radius=15)
        
        # Winner text
        title_font = pygame.font.Font(None, 56)
        subtitle_font = pygame.font.Font(None, 32)
        
        if self.winner == 'player':
            title = title_font.render("🏆 PLAYER WINS!", True, GREEN)
            subtitle = subtitle_font.render("Congratulations!", True, WHITE)
        else:
            title = title_font.render("🤖 AI WINS!", True, (100, 150, 255))
            subtitle = subtitle_font.render("Better luck next time!", True, WHITE)
        
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 70))
        subtitle_rect = subtitle.get_rect(center=(panel_x + panel_width // 2, panel_y + 120))
        
        self.window.blit(title, title_rect)
        self.window.blit(subtitle, subtitle_rect)
        
        # Next round hint
        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("Next round starting...", True, (180, 180, 180))
        hint_rect = hint.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 30))
        self.window.blit(hint, hint_rect)
        
        pygame.display.flip()
    
    def show_match_result(self):
        """Show final match result with enhanced visuals"""
        clock = pygame.time.Clock()
        
        # Determine match winner
        match_winner = 'player' if self.player_wins >= self.rounds_needed else 'ai'
        
        # Animation loop
        start_time = pygame.time.get_ticks()
        show_duration = 5000  # 5 seconds
        
        while pygame.time.get_ticks() - start_time < show_duration:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        return
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    return
            
            # Draw background
            self.window.fill(DARK_GRAY)
            
            # Draw overlay with gradient
            overlay = pygame.Surface((self.actual_win_width, self.actual_win_height), pygame.SRCALPHA)
            for i in range(self.actual_win_height):
                progress = i / self.actual_win_height
                alpha = int(200 + 30 * progress)
                overlay.fill((0, 0, 0, alpha), (0, i, self.actual_win_width, 1))
            self.window.blit(overlay, (0, 0))
            
            # Winner panel (larger for final result)
            panel_width, panel_height = 600, 350
            panel_x = (self.actual_win_width - panel_width) // 2
            panel_y = (self.actual_win_height - panel_height) // 2
            panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
            
            # Panel background with gradient
            panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
            if match_winner == 'player':
                base_color = (20, 80, 40)
                border_color = GREEN
            else:
                base_color = (20, 40, 80)
                border_color = (100, 150, 255)
            
            for i in range(panel_height):
                progress = i / panel_height
                color = (
                    int(base_color[0] * (1 + progress * 0.5)),
                    int(base_color[1] * (1 + progress * 0.5)),
                    int(base_color[2] * (1 + progress * 0.5)),
                    240
                )
                pygame.draw.line(panel_surface, color, (0, i), (panel_width, i))
            
            self.window.blit(panel_surface, (panel_x, panel_y))
            
            # Animated border glow
            pulse = abs((pygame.time.get_ticks() % 1000) - 500) / 500.0
            glow_width = 4 + int(2 * pulse)
            pygame.draw.rect(self.window, border_color, panel_rect, width=glow_width, border_radius=20)
            
            # Match Result Title
            title_font = pygame.font.Font(None, 48)
            title = title_font.render("MATCH COMPLETE", True, WHITE)
            title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 50))
            self.window.blit(title, title_rect)
            
            # Winner announcement
            winner_font = pygame.font.Font(None, 64)
            if match_winner == 'player':
                winner_text = winner_font.render("🏆 YOU WIN! 🏆", True, GREEN)
            else:
                winner_text = winner_font.render("🤖 AI WINS! 🤖", True, (100, 150, 255))
            winner_rect = winner_text.get_rect(center=(panel_x + panel_width // 2, panel_y + 140))
            self.window.blit(winner_text, winner_rect)
            
            # Final score
            score_font = pygame.font.Font(None, 42)
            score_text = score_font.render(f"Final Score: {self.player_wins} - {self.ai_wins}", True, WHITE)
            score_rect = score_text.get_rect(center=(panel_x + panel_width // 2, panel_y + 220))
            self.window.blit(score_text, score_rect)
            
            # Continue hint
            hint_font = pygame.font.Font(None, 24)
            hint = hint_font.render("Press any key or click to continue...", True, (150, 150, 150))
            hint_rect = hint.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 30))
            self.window.blit(hint, hint_rect)
            
            pygame.display.flip()
            clock.tick(60)
    
    def draw_vs_screen(self):
        """Draw VS mode split-screen interface with Classic mode styling"""
        # Draw gradient background (Classic Bosung theme)
        self.draw_gradient_background()
        
        # Draw decorative frame
        self.draw_decorative_frame()
        
        # Draw task bar
        self.draw_task_bar()
        
        # Draw player board (left)
        self.draw_player_board()
        
        # Draw AI board (right)
        self.draw_ai_board()
        
        # Draw VS logo between boards (only during gameplay)
        if self.round_started and not self.game_over:
            self.draw_vs_logo()
        
        # Draw stats overlays
        self.draw_stats_overlay()
        
        # Draw metal corner screws (decorative)
        self.draw_corner_screws()
        
        # Draw notification (if any)
        self.draw_notification()
        
        # Update and draw animation particles
        if self.vs_animation_enabled and hasattr(self, 'vs_animation_manager'):
            self.vs_animation_manager.update_particles()
            self.vs_animation_manager.draw_particles(self.window)
    
    def draw_gradient_background(self):
        """Draw gradient background like Classic mode"""
        # VS Mode theme - Purple/Teal gradient (similar to Bosung but unique)
        bg_top = (72, 62, 138)      # Darker purple
        bg_bottom = (45, 100, 120)  # Teal
        
        for y in range(self.actual_win_height):
            ratio = y / self.actual_win_height
            r = int(bg_top[0] * (1 - ratio) + bg_bottom[0] * ratio)
            g = int(bg_top[1] * (1 - ratio) + bg_bottom[1] * ratio)
            b = int(bg_top[2] * (1 - ratio) + bg_bottom[2] * ratio)
            pygame.draw.line(self.window, (r, g, b), (0, y), (self.actual_win_width, y))
    
    def draw_decorative_frame(self):
        """Draw decorative wooden frame around the game area"""
        # Frame colors (light purple from Bosung theme)
        frame_color = (195, 195, 229)  # Light purple
        frame_dark = (150, 150, 190)   # Darker purple for shadow
        frame_highlight = (220, 220, 245)  # Highlight
        
        # Top frame bar
        top_bar = pygame.Rect(0, 0, self.actual_win_width, self.task_bar_height + self.ui_frame_padding * 2)
        pygame.draw.rect(self.window, frame_color, top_bar)
        
        # 3D effect on top bar
        pygame.draw.line(self.window, frame_highlight, (0, 0), (self.actual_win_width, 0), 2)
        pygame.draw.line(self.window, frame_dark, (0, top_bar.height - 1), (self.actual_win_width, top_bar.height - 1), 2)
        
        # Bottom frame bar 
        bottom_height = 140  # Height for stats area
        bottom_bar = pygame.Rect(0, self.actual_win_height - bottom_height, self.actual_win_width, bottom_height)
        pygame.draw.rect(self.window, frame_color, bottom_bar)
        
        # 3D effect on bottom bar
        pygame.draw.line(self.window, frame_highlight, (0, bottom_bar.top), (self.actual_win_width, bottom_bar.top), 2)
        pygame.draw.line(self.window, frame_dark, (0, self.actual_win_height - 1), (self.actual_win_width, self.actual_win_height - 1), 2)
        
        # Left and right side frames
        side_width = self.ui_frame_padding
        # Left side
        pygame.draw.rect(self.window, frame_color, (0, top_bar.height, side_width, self.actual_win_height - top_bar.height - bottom_height))
        pygame.draw.line(self.window, frame_highlight, (0, top_bar.height), (0, self.actual_win_height - bottom_height), 2)
        
        # Right side
        pygame.draw.rect(self.window, frame_color, (self.actual_win_width - side_width, top_bar.height, side_width, self.actual_win_height - top_bar.height - bottom_height))
        pygame.draw.line(self.window, frame_dark, (self.actual_win_width - 1, top_bar.height), (self.actual_win_width - 1, self.actual_win_height - bottom_height), 2)
    
    def draw_corner_screws(self):
        """Draw decorative metal corner screws like Classic mode"""
        metal_color = (80, 80, 100)
        metal_highlight = (140, 140, 160)
        screw_radius = 6
        
        # Corner positions
        corners = [
            (15, 15),  # Top-left
            (self.actual_win_width - 15, 15),  # Top-right
            (15, self.actual_win_height - 15),  # Bottom-left
            (self.actual_win_width - 15, self.actual_win_height - 15),  # Bottom-right
        ]
        
        for cx, cy in corners:
            # Outer circle
            pygame.draw.circle(self.window, metal_color, (cx, cy), screw_radius)
            # Inner highlight
            pygame.draw.circle(self.window, metal_highlight, (cx - 1, cy - 1), screw_radius - 2)
            # Cross mark (screw head)
            pygame.draw.line(self.window, (50, 50, 70), (cx - 3, cy), (cx + 3, cy), 2)
            pygame.draw.line(self.window, (50, 50, 70), (cx, cy - 3), (cx, cy + 3), 2)
    
    def is_click_on_exit_button(self, pos):
        """Check if click on EXIT button"""
        if hasattr(self, 'vs_exit_button') and self.vs_exit_button:
            return self.vs_exit_button.rect.collidepoint(pos)
        # Fallback to old method
        task_bar_rect = pygame.Rect(
            self.ui_frame_padding,
            self.ui_frame_padding,
            self.actual_win_width - self.ui_frame_padding * 2,
            self.task_bar_height
        )
        exit_button_x = task_bar_rect.right - 80
        exit_button_y = task_bar_rect.centery - 20
        exit_button_rect = pygame.Rect(exit_button_x, exit_button_y, 60, 40)
        return exit_button_rect.collidepoint(pos)
    
    def is_click_on_sound_button(self, pos):
        """Check if click on SOUND button"""
        if hasattr(self, 'vs_sound_button') and self.vs_sound_button:
            return self.vs_sound_button.rect.collidepoint(pos)
        return False
    
    def is_click_on_save_button(self, pos):
        """Check if click on SAVE button"""
        if hasattr(self, 'vs_save_button') and self.vs_save_button:
            return self.vs_save_button.rect.collidepoint(pos)
        return False
    
    def update_sound_button_icon(self):
        """Update sound button icon based on music state"""
        if hasattr(self, 'vs_sound_button') and self.vs_sound_button:
            sound_icon = self.vs_sound_on_icon if (hasattr(self, 'music_enabled') and self.music_enabled) else self.vs_sound_off_icon
            self.vs_sound_button.icon = sound_icon
            self.vs_sound_button._cache_surfaces()
    
    def draw_task_bar(self):
        """Draw top task bar with Classic Bosung styling"""
        # Task bar background - inset panel effect
        task_bar_rect = pygame.Rect(
            self.ui_frame_padding + 10,
            self.ui_frame_padding + 5,
            self.actual_win_width - self.ui_frame_padding * 2 - 20,
            self.task_bar_height - 10
        )
        
        # Draw inset background (darker than frame)
        pygame.draw.rect(self.window, (140, 140, 180), task_bar_rect, border_radius=8)
        
        # Draw gradient overlay
        for i in range(task_bar_rect.height):
            progress = i / task_bar_rect.height
            alpha = int(50 * (1 - progress))
            overlay = pygame.Surface((task_bar_rect.width, 1), pygame.SRCALPHA)
            overlay.fill((255, 255, 255, alpha))
            self.window.blit(overlay, (task_bar_rect.left, task_bar_rect.top + i))
        
        # Draw 3D inset border
        pygame.draw.rect(self.window, (100, 100, 140), task_bar_rect, width=2, border_radius=8)
        # Inner highlight (bottom-right)
        pygame.draw.line(self.window, (180, 180, 210), 
                        (task_bar_rect.left + 5, task_bar_rect.bottom - 2),
                        (task_bar_rect.right - 5, task_bar_rect.bottom - 2), 1)
        pygame.draw.line(self.window, (180, 180, 210),
                        (task_bar_rect.right - 2, task_bar_rect.top + 5),
                        (task_bar_rect.right - 2, task_bar_rect.bottom - 5), 1)
        
        # === LEFT SECTION: Player Score ===
        left_section_x = task_bar_rect.left + 20
        
        # Player score badge
        score_font = pygame.font.Font(None, 32)
        player_score_text = score_font.render(f"👤 {self.player_wins}", True, GREEN)
        self.window.blit(player_score_text, (left_section_x, task_bar_rect.centery - 12))
        
        # === CENTER SECTION: Round Info ===
        center_x = self.actual_win_width // 2
        
        # Round number with styling
        round_font = pygame.font.Font(None, 42)
        round_text = round_font.render(f"ROUND {self.current_round}", True, WHITE)
        round_rect = round_text.get_rect(center=(center_x, task_bar_rect.centery - 10))
        self.window.blit(round_text, round_rect)
        
        # Match type indicator
        match_font = pygame.font.Font(None, 22)
        match_type_text = self.match_type.replace('_', ' ').upper()
        match_text = match_font.render(f"({match_type_text})", True, (180, 180, 180))
        match_rect = match_text.get_rect(center=(center_x, task_bar_rect.centery + 15))
        self.window.blit(match_text, match_rect)
        
        # === RIGHT SECTION: AI Score + Buttons ===
        right_section_x = task_bar_rect.right - 150
        
        # AI score badge
        ai_score_text = score_font.render(f"🤖 {self.ai_wins}", True, (100, 150, 255))
        ai_score_rect = ai_score_text.get_rect(right=right_section_x - 10, centery=task_bar_rect.centery)
        self.window.blit(ai_score_text, ai_score_rect)
        
        # Draw modern buttons (exit, sound)
        if hasattr(self, 'vs_button_group'):
            mouse_pos = pygame.mouse.get_pos()
            self.vs_button_group.update(mouse_pos)
            self.vs_button_group.draw(self.window)
    
    def draw_player_board(self):
        """Draw player's board (left side) using Classic mode styling"""
        # Create a temporary surface for player board with classic background
        board_surface = pygame.Surface((self.board_viewport_width, self.board_viewport_height))
        board_surface.fill((192, 192, 192))  # Classic Windows gray background
        
        # Draw outer 3D border for the entire board area (inset style)
        pygame.draw.rect(board_surface, (128, 128, 128), (0, 0, self.board_viewport_width, 3))  # Top shadow
        pygame.draw.rect(board_surface, (128, 128, 128), (0, 0, 3, self.board_viewport_height))  # Left shadow
        pygame.draw.rect(board_surface, (255, 255, 255), (0, self.board_viewport_height - 3, self.board_viewport_width, 3))  # Bottom highlight
        pygame.draw.rect(board_surface, (255, 255, 255), (self.board_viewport_width - 3, 0, 3, self.board_viewport_height))  # Right highlight
        
        # Draw board on surface with centering offset
        for node in self.loop_all_nodes():
            row, col = node.get_coord()
            # Apply centering offset to center board in viewport
            x = col * self.cell_size + self.board_offset_x
            y = row * self.cell_size + self.board_offset_y
            
            # Skip if outside viewport
            if x + self.cell_size < 0 or x > self.board_viewport_width:
                continue
            if y + self.cell_size < 0 or y > self.board_viewport_height:
                continue
            
            # Draw cell
            self.draw_node_on_surface(board_surface, node, x, y)
        
        # Blit to window
        self.window.blit(board_surface, (self.player_board_x, self.player_board_y))
        
        # Draw border
        border_rect = pygame.Rect(
            self.player_board_x - 2,
            self.player_board_y - 2,
            self.board_viewport_width + 4,
            self.board_viewport_height + 4
        )
        pygame.draw.rect(self.window, (50, 180, 100), border_rect, width=4, border_radius=8)
        
        # Label badge (above board)
        label_font = pygame.font.Font(None, 28)
        label_text = label_font.render("👤 PLAYER", True, WHITE)
        label_rect = label_text.get_rect(
            centerx=self.player_board_x + self.board_viewport_width // 2,
            centery=self.player_board_y - 18
        )
        # Draw badge background
        badge_rect = label_rect.inflate(20, 10)
        pygame.draw.rect(self.window, (50, 150, 80), badge_rect, border_radius=12)
        pygame.draw.rect(self.window, (70, 180, 100), badge_rect, width=2, border_radius=12)
        self.window.blit(label_text, label_rect)
    
    def draw_ai_board(self):
        """Draw AI's board (right side) using Classic mode styling"""
        # Create surface with classic background
        board_surface = pygame.Surface((self.board_viewport_width, self.board_viewport_height))
        board_surface.fill((192, 192, 192))  # Classic Windows gray background
        
        # Draw outer 3D border for the entire board area (inset style)
        pygame.draw.rect(board_surface, (128, 128, 128), (0, 0, self.board_viewport_width, 3))  # Top shadow
        pygame.draw.rect(board_surface, (128, 128, 128), (0, 0, 3, self.board_viewport_height))  # Left shadow
        pygame.draw.rect(board_surface, (255, 255, 255), (0, self.board_viewport_height - 3, self.board_viewport_width, 3))  # Bottom highlight
        pygame.draw.rect(board_surface, (255, 255, 255), (self.board_viewport_width - 3, 0, 3, self.board_viewport_height))  # Right highlight
        
        # Draw AI board with centering offset
        for coord, state in self.ai_board_state.items():
            row, col = coord
            # Apply centering offset to center board in viewport
            x = col * self.cell_size + self.board_offset_x
            y = row * self.cell_size + self.board_offset_y
            
            # Skip if outside
            if x + self.cell_size < 0 or x > self.board_viewport_width:
                continue
            if y + self.cell_size < 0 or y > self.board_viewport_height:
                continue
            
            # Draw AI cell
            self.draw_ai_cell(board_surface, coord, state, x, y)
        
        # Blit
        self.window.blit(board_surface, (self.ai_board_x, self.ai_board_y))
        
        # Border
        border_rect = pygame.Rect(
            self.ai_board_x - 2,
            self.ai_board_y - 2,
            self.board_viewport_width + 4,
            self.board_viewport_height + 4
        )
        pygame.draw.rect(self.window, (80, 130, 220), border_rect, width=4, border_radius=8)
        
        # Label badge (above board)
        label_font = pygame.font.Font(None, 28)
        label_text = label_font.render("🤖 AI", True, WHITE)
        label_rect = label_text.get_rect(
            centerx=self.ai_board_x + self.board_viewport_width // 2,
            centery=self.ai_board_y - 18
        )
        # Draw badge background
        badge_rect = label_rect.inflate(20, 10)
        pygame.draw.rect(self.window, (60, 100, 180), badge_rect, border_radius=12)
        pygame.draw.rect(self.window, (80, 130, 220), badge_rect, width=2, border_radius=12)
        self.window.blit(label_text, label_rect)
    
    def draw_node_on_surface(self, surface, node, x, y):
        """Draw a single node on surface - optimized for VS mode cell size"""
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
        
        # Adaptive border width based on cell size
        border_width = max(1, min(3, self.cell_size // 10))
        
        # Use Classic mode colors
        if node.is_revealed():
            bg_color = self.MINE if node.is_mine() else self.REVEALED
        elif node.is_flagged():
            bg_color = self.FLAG
        else:
            bg_color = self.UNREVEALED
        
        # Draw background
        pygame.draw.rect(surface, bg_color, rect)
        
        # Draw 3D border (simplified for small cells)
        if node.is_revealed():
            pygame.draw.line(surface, (100, 100, 100), (x, y), (x + self.cell_size, y), 1)
            pygame.draw.line(surface, (100, 100, 100), (x, y), (x, y + self.cell_size), 1)
        else:
            # Raised border
            for i in range(border_width):
                pygame.draw.line(surface, (255, 255, 255), (x + i, y + i), (x + self.cell_size - i, y + i), 1)
                pygame.draw.line(surface, (255, 255, 255), (x + i, y + i), (x + i, y + self.cell_size - i), 1)
                pygame.draw.line(surface, (90, 90, 90), (x + i, y + self.cell_size - 1 - i), (x + self.cell_size - i, y + self.cell_size - 1 - i), 1)
                pygame.draw.line(surface, (90, 90, 90), (x + self.cell_size - 1 - i, y + i), (x + self.cell_size - 1 - i, y + self.cell_size - i), 1)
        
        # Content - Use VS mode scaled images
        if node.is_revealed():
            if node.is_mine():
                if hasattr(self, 'vs_cell_images') and 'mine' in self.vs_cell_images:
                    img = self.vs_cell_images['mine']
                    surface.blit(img, img.get_rect(center=rect.center))
                else:
                    self._draw_simple_mine(surface, rect)
            elif node.value > 0:
                if hasattr(self, 'vs_cell_images') and node.value in self.vs_cell_images:
                    img = self.vs_cell_images[node.value]
                    surface.blit(img, img.get_rect(center=rect.center))
                else:
                    self._draw_number(surface, rect, node.value)
        elif node.is_flagged():
            if hasattr(self, 'vs_cell_images') and 'flag' in self.vs_cell_images:
                img = self.vs_cell_images['flag']
                surface.blit(img, img.get_rect(center=rect.center))
            else:
                self._draw_simple_flag(surface, rect)
    
    def _draw_number(self, surface, rect, value):
        """Draw number with appropriate size"""
        colors = {1: (0, 0, 255), 2: (0, 128, 0), 3: (255, 0, 0), 4: (0, 0, 128),
                  5: (128, 0, 0), 6: (0, 128, 128), 7: (0, 0, 0), 8: (128, 128, 128)}
        font_size = max(12, int(self.cell_size * 0.6))
        font = pygame.font.Font(None, font_size)
        text = font.render(str(value), True, colors.get(value, (0, 0, 0)))
        surface.blit(text, text.get_rect(center=rect.center))
    
    def _draw_simple_mine(self, surface, rect):
        """Draw simple mine circle"""
        radius = max(3, self.cell_size // 4)
        pygame.draw.circle(surface, (0, 0, 0), rect.center, radius)
    
    def _draw_simple_flag(self, surface, rect):
        """Draw simple flag"""
        font_size = max(10, int(self.cell_size * 0.5))
        font = pygame.font.Font(None, font_size)
        text = font.render("F", True, (255, 0, 0))
        surface.blit(text, text.get_rect(center=rect.center))
    
    def draw_ai_cell(self, surface, coord, state, x, y):
        """Draw AI cell - optimized for VS mode cell size"""
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
        
        # Adaptive border width
        border_width = max(1, min(3, self.cell_size // 10))
        
        # Determine background color
        if state['revealed']:
            bg_color = self.MINE if coord in self.ai_mine_positions else self.REVEALED
        elif state['flagged']:
            bg_color = self.FLAG
        else:
            bg_color = self.UNREVEALED
        
        # Draw background
        pygame.draw.rect(surface, bg_color, rect)
        
        # Draw 3D border (simplified)
        if state['revealed']:
            pygame.draw.line(surface, (100, 100, 100), (x, y), (x + self.cell_size, y), 1)
            pygame.draw.line(surface, (100, 100, 100), (x, y), (x, y + self.cell_size), 1)
        else:
            for i in range(border_width):
                pygame.draw.line(surface, (255, 255, 255), (x + i, y + i), (x + self.cell_size - i, y + i), 1)
                pygame.draw.line(surface, (255, 255, 255), (x + i, y + i), (x + i, y + self.cell_size - i), 1)
                pygame.draw.line(surface, (90, 90, 90), (x + i, y + self.cell_size - 1 - i), (x + self.cell_size - i, y + self.cell_size - 1 - i), 1)
                pygame.draw.line(surface, (90, 90, 90), (x + self.cell_size - 1 - i, y + i), (x + self.cell_size - 1 - i, y + self.cell_size - i), 1)
        
        # Content - Use VS mode scaled images
        if state['revealed']:
            if coord in self.ai_mine_positions:
                if hasattr(self, 'vs_cell_images') and 'mine' in self.vs_cell_images:
                    img = self.vs_cell_images['mine']
                    surface.blit(img, img.get_rect(center=rect.center))
                else:
                    self._draw_simple_mine(surface, rect)
            elif state['value'] > 0:
                if hasattr(self, 'vs_cell_images') and state['value'] in self.vs_cell_images:
                    img = self.vs_cell_images[state['value']]
                    surface.blit(img, img.get_rect(center=rect.center))
                else:
                    self._draw_number(surface, rect, state['value'])
        elif state['flagged']:
            if hasattr(self, 'vs_cell_images') and 'flag' in self.vs_cell_images:
                img = self.vs_cell_images['flag']
                surface.blit(img, img.get_rect(center=rect.center))
            else:
                self._draw_simple_flag(surface, rect)
    
    def draw_stats_overlay(self):
        """Draw stats overlay for both players"""
        # Player stats (below player board)
        self.draw_player_stats()
        
        # AI stats (below AI board)
        self.draw_ai_stats()
    
    def draw_player_stats(self):
        """Draw player statistics using Classic mode styling (Bosung theme)"""
        # Frame colors from Classic mode (Bosung theme)
        frame_color = (195, 195, 229)  # Light purple
        frame_dark = (150, 150, 190)
        frame_highlight = (220, 220, 245)
        player_accent = (50, 180, 100)  # Green accent for player
        
        # Center stats below board
        stats_width = min(300, self.board_viewport_width - 10)
        stats_height = 95
        stats_x = self.player_board_x + (self.board_viewport_width - stats_width) // 2
        stats_y = self.player_board_y + self.board_viewport_height + 25
        
        stats_rect = pygame.Rect(stats_x, stats_y, stats_width, stats_height)
        
        # Draw panel background (same as Classic frame)
        pygame.draw.rect(self.window, frame_color, stats_rect, border_radius=8)
        
        # 3D border effect (Classic Windows style)
        pygame.draw.line(self.window, frame_highlight, 
                        (stats_rect.left + 2, stats_rect.top + 1),
                        (stats_rect.right - 2, stats_rect.top + 1), 2)
        pygame.draw.line(self.window, frame_highlight,
                        (stats_rect.left + 1, stats_rect.top + 2),
                        (stats_rect.left + 1, stats_rect.bottom - 2), 2)
        pygame.draw.line(self.window, frame_dark,
                        (stats_rect.left + 2, stats_rect.bottom - 2),
                        (stats_rect.right - 2, stats_rect.bottom - 2), 2)
        pygame.draw.line(self.window, frame_dark,
                        (stats_rect.right - 2, stats_rect.top + 2),
                        (stats_rect.right - 2, stats_rect.bottom - 2), 2)
        
        # Player accent bar (top)
        accent_rect = pygame.Rect(stats_x + 4, stats_y + 4, stats_width - 8, 22)
        pygame.draw.rect(self.window, player_accent, accent_rect, border_radius=4)
        
        # Title
        title_font = self.get_font(20)
        title_text = title_font.render("👤 PLAYER", True, WHITE)
        title_rect = title_text.get_rect(center=accent_rect.center)
        self.window.blit(title_text, title_rect)
        
        # Stats content using Classic mode style (dark text on light background)
        info_font = self.get_font(24)
        text_color = (60, 60, 80)  # Dark text for readability
        
        y_offset = stats_y + 32
        left_col = stats_x + 12
        right_col = stats_x + stats_width // 2 + 5
        
        # Row 1: Time and Moves
        # Time (with icon like Classic mode)
        if self.player_start_time:
            elapsed = (self.player_end_time or time.time()) - self.player_start_time
            time_str = f"{elapsed:.1f}s"
        else:
            time_str = "0.0s"
        
        if hasattr(self, 'timer_icon') and self.timer_icon:
            self.window.blit(self.timer_icon, (left_col, y_offset))
            time_text = info_font.render(time_str, True, text_color)
            self.window.blit(time_text, (left_col + 30, y_offset + 2))
        else:
            time_text = info_font.render(f"⏱️ {time_str}", True, text_color)
            self.window.blit(time_text, (left_col, y_offset))
        
        # Moves
        moves_text = info_font.render(f"🎯 {self.player_move_count}", True, text_color)
        self.window.blit(moves_text, (right_col, y_offset))
        
        y_offset += 28
        
        # Row 2: Mines and Errors
        # Mines left (with icon like Classic mode)
        if hasattr(self, 'boom_icon') and self.boom_icon:
            self.window.blit(self.boom_icon, (left_col, y_offset))
            mines_text = info_font.render(f"{self.player_remaining_mines}", True, text_color)
            self.window.blit(mines_text, (left_col + 30, y_offset + 2))
        else:
            mines_text = info_font.render(f"💣 {self.player_remaining_mines}", True, text_color)
            self.window.blit(mines_text, (left_col, y_offset))
        
        # Mistakes
        mistake_color = (200, 50, 50) if self.player_mistakes > 0 else text_color
        mistakes_text = info_font.render(f"❌ {self.player_mistakes}", True, mistake_color)
        self.window.blit(mistakes_text, (right_col, y_offset))
    
    def draw_ai_stats(self):
        """Draw AI statistics using Classic mode styling (Bosung theme)"""
        # Frame colors from Classic mode (Bosung theme)
        frame_color = (195, 195, 229)  # Light purple
        frame_dark = (150, 150, 190)
        frame_highlight = (220, 220, 245)
        ai_accent = (80, 130, 220)  # Blue accent for AI
        ai_accent_waiting = (220, 160, 60)  # Orange when waiting
        
        # Center stats below board
        stats_width = min(300, self.board_viewport_width - 10)
        stats_height = 95
        stats_x = self.ai_board_x + (self.board_viewport_width - stats_width) // 2
        stats_y = self.ai_board_y + self.board_viewport_height + 25
        
        stats_rect = pygame.Rect(stats_x, stats_y, stats_width, stats_height)
        
        # Draw panel background (same as Classic frame)
        pygame.draw.rect(self.window, frame_color, stats_rect, border_radius=8)
        
        # 3D border effect (Classic Windows style)
        pygame.draw.line(self.window, frame_highlight, 
                        (stats_rect.left + 2, stats_rect.top + 1),
                        (stats_rect.right - 2, stats_rect.top + 1), 2)
        pygame.draw.line(self.window, frame_highlight,
                        (stats_rect.left + 1, stats_rect.top + 2),
                        (stats_rect.left + 1, stats_rect.bottom - 2), 2)
        pygame.draw.line(self.window, frame_dark,
                        (stats_rect.left + 2, stats_rect.bottom - 2),
                        (stats_rect.right - 2, stats_rect.bottom - 2), 2)
        pygame.draw.line(self.window, frame_dark,
                        (stats_rect.right - 2, stats_rect.top + 2),
                        (stats_rect.right - 2, stats_rect.bottom - 2), 2)
        
        # AI accent bar (top) - changes color based on state
        accent_rect = pygame.Rect(stats_x + 4, stats_y + 4, stats_width - 8, 22)
        
        title_font = self.get_font(20)
        if self.round_started and not self.ai_can_move:
            # AI waiting (handicap) - orange
            moves_left = max(0, self.ai_handicap_moves - self.player_move_count)
            pygame.draw.rect(self.window, ai_accent_waiting, accent_rect, border_radius=4)
            title_text = title_font.render(f"🤖 AI ⏳ {moves_left}", True, WHITE)
        elif self.round_started and self.ai_can_move:
            # AI active - blue with glow
            pygame.draw.rect(self.window, ai_accent, accent_rect, border_radius=4)
            title_text = title_font.render("🤖 AI ⚡", True, WHITE)
        else:
            # AI idle
            pygame.draw.rect(self.window, ai_accent, accent_rect, border_radius=4)
            title_text = title_font.render("🤖 AI", True, WHITE)
        
        title_rect = title_text.get_rect(center=accent_rect.center)
        self.window.blit(title_text, title_rect)
        
        # Stats content using Classic mode style (dark text on light background)
        info_font = self.get_font(24)
        text_color = (60, 60, 80)  # Dark text for readability
        
        y_offset = stats_y + 32
        left_col = stats_x + 12
        right_col = stats_x + stats_width // 2 + 5
        
        # Row 1: Time and Moves
        if self.ai_start_time:
            elapsed = (self.ai_end_time or time.time()) - self.ai_start_time
            time_str = f"{elapsed:.1f}s"
        else:
            time_str = "0.0s"
        
        if hasattr(self, 'timer_icon') and self.timer_icon:
            self.window.blit(self.timer_icon, (left_col, y_offset))
            time_text = info_font.render(time_str, True, text_color)
            self.window.blit(time_text, (left_col + 30, y_offset + 2))
        else:
            time_text = info_font.render(f"⏱️ {time_str}", True, text_color)
            self.window.blit(time_text, (left_col, y_offset))
        
        # Moves
        moves_text = info_font.render(f"🎯 {self.ai_move_count}", True, text_color)
        self.window.blit(moves_text, (right_col, y_offset))
        
        y_offset += 28
        
        # Row 2: Mines and Errors
        if hasattr(self, 'boom_icon') and self.boom_icon:
            self.window.blit(self.boom_icon, (left_col, y_offset))
            mines_text = info_font.render(f"{self.ai_remaining_mines}", True, text_color)
            self.window.blit(mines_text, (left_col + 30, y_offset + 2))
        else:
            mines_text = info_font.render(f"💣 {self.ai_remaining_mines}", True, text_color)
            self.window.blit(mines_text, (left_col, y_offset))
        
        # Mistakes
        mistake_color = (200, 50, 50) if self.ai_mistakes > 0 else text_color
        mistakes_text = info_font.render(f"❌ {self.ai_mistakes}", True, mistake_color)
        self.window.blit(mistakes_text, (right_col, y_offset))
