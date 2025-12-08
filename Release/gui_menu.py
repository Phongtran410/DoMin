"""
Minesweeper Menu - Giao diện Menu Chính
Cửa sổ menu chính với các chế độ chơi
"""

import pygame
import sys
import os
from gui_colors import *
from load_menu_manager import LoadMenuManager
from path_helper import get_base_path, get_resource_path

class Menu:
    # Đường dẫn font cấp class
    CUSTOM_FONT_PATH = None
    
    @classmethod
    def init_fonts(cls):
        """Khởi tạo font tùy chỉnh - Chernobyl font"""
        if cls.CUSTOM_FONT_PATH is None:
            try:
                font_path = get_resource_path(os.path.join('Font', 'Chernobyl.otf'))
                if os.path.exists(font_path):
                    cls.CUSTOM_FONT_PATH = font_path
                    print(f"✅ Loaded Chernobyl font: {font_path}")
            except Exception as e:
                print(f"⚠️ Could not load Chernobyl font: {e}")
    
    @staticmethod
    def get_font(size):
        """Lấy font với size cho trước"""
        if Menu.CUSTOM_FONT_PATH:
            try:
                return pygame.font.Font(Menu.CUSTOM_FONT_PATH, size)
            except:
                # Dùng font mặc định pygame nếu không load được
                return pygame.font.Font(None, size)
        # Dùng font mặc định nếu không có font tùy chỉnh
        return pygame.font.Font(None, size)
    
    def __init__(self):
        """Khởi tạo cửa sổ menu"""
        pygame.init()
        
        # Init fonts nếu chưa
        Menu.init_fonts()
        
        # Cài đặt cửa sổ - RESIZABLE để người dùng có thể resize
        self.width = 900
        self.height = 650
        self.min_width = 800   # Minimum width
        self.min_height = 600  # Minimum height
        self.window = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("Minesweeper - Menu")
        print(f"✅ Menu window created: {self.width}x{self.height} (resizable)")
        
        # Fonts - Dùng font tùy chỉnh Fz-Donsky
        self.title_font = Menu.get_font(80)
        self.button_font = Menu.get_font(42)
        self.subtitle_font = Menu.get_font(26)
        self.tutorial_font = Menu.get_font(26)
        self.tutorial_title_font = Menu.get_font(32)
        
        # Load icon delete cho load menu
        self.delete_icon = None
        try:
            icon_dir = get_resource_path('icon')
            delete_path = os.path.join(icon_dir, 'delete.png')
            if os.path.exists(delete_path):
                self.delete_icon = pygame.image.load(delete_path)
                self.delete_icon = pygame.transform.scale(self.delete_icon, (24, 24))
                print(f"✅ Menu: Loaded delete icon")
        except Exception as e:
            print(f"⚠️  Menu: Could not load delete icon: {e}")
        
        # Load ảnh background
        self.background_image = None
        try:
            img_dir = get_resource_path('img')
            bg_path = os.path.join(img_dir, 'back_ground_best.jpg')
            if os.path.exists(bg_path):
                bg_img = pygame.image.load(bg_path)
                # Scale về kích thước menu
                self.background_image = pygame.transform.scale(bg_img, (self.width, self.height))
                print(f"✅ Menu: Đã load ảnh background")
        except Exception as e:
            print(f"⚠️  Menu: Không thể load ảnh background: {e}")
        
        # Load ảnh button tùy chỉnh từ Vecteezy UI
        self.button_images = {}
        self.use_custom_buttons = False
        try:
            ui_dir = get_resource_path('ui_elements')
            if os.path.exists(ui_dir):
                # Load button images
                button_blue = os.path.join(ui_dir, 'button_blue_long.png')
                button_green = os.path.join(ui_dir, 'button_green.png')
                
                if os.path.exists(button_blue):
                    self.button_images['blue'] = pygame.image.load(button_blue)
                    self.use_custom_buttons = False  # Tắt tạm - buttons cần crop lại
                    print(f"✅ Menu: Đã load button xanh (tạm thời tắt)")
                
                if os.path.exists(button_green):
                    self.button_images['green'] = pygame.image.load(button_green)
                    print(f"✅ Menu: Đã load button xanh lá")
        except Exception as e:
            print(f"⚠️  Menu: Không thể load button tùy chỉnh: {e}")
            self.use_custom_buttons = False
        
        # Màu sắc - Phong cách game Cartoon
        self.wood_frame_color = (180, 100, 50)  # Gỗ nâu cam
        self.wood_dark = (140, 75, 35)  # Gỗ tối
        self.metal_corner = (120, 140, 160)  # Kim loại xám xanh
        self.button_text_color = WHITE
        
        # Kích thước khung bảng gỗ
        self.board_width = 700  # Thu nhỏ để tỷ lệ đẹp hơn
        self.board_height = 720  # Tăng để fit 7 nút (thêm VS MODE)
        self.board_x = (self.width - self.board_width) // 2
        self.board_y = 50
        
        # Buttons - Phong cách Cartoon
        button_width = 380  # Thu nhỏ để vừa bảng
        button_height = 65  # Hơi nhỏ hơn
        button_x = (self.width - button_width) // 2
        start_y = 160  # Bắt đầu cao hơn để vừa 6 nút
        spacing = 82  # Khoảng cách lớn hơn một chút
        
        self.buttons = [
            {
                'rect': pygame.Rect(button_x, start_y, button_width, button_height),
                'text': 'PLAY',
                'subtitle': 'Classic Mode - You Play',
                'mode': 'classic',
                'color': (80, 120, 170)  # Blue
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing, button_width, button_height),
                'text': 'VS MODE',
                'subtitle': 'Player vs AI Solver',
                'mode': 'vs',
                'color': (200, 80, 120)  # Pink-Red
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing * 2, button_width, button_height),
                'text': 'LOAD GAME',
                'subtitle': 'Continue Saved Game',
                'mode': 'load',
                'color': (100, 180, 100)  # Green
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing * 3, button_width, button_height),
                'text': 'SOLVER',
                'subtitle': 'Watch AI Play',
                'mode': 'solver',
                'color': (180, 100, 60)  # Orange-brown
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing * 4, button_width, button_height),
                'text': 'RANKINGS',
                'subtitle': 'View Leaderboard',
                'mode': 'rankings',
                'color': (200, 160, 50)  # Gold
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing * 5, button_width, button_height),
                'text': 'TUTORIAL',
                'subtitle': 'How to Play',
                'mode': 'tutorial',
                'color': (140, 80, 140)  # Purple
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing * 6, button_width, button_height),
                'text': 'EXIT',
                'subtitle': 'Quit Game',
                'mode': 'exit',
                'color': (180, 60, 60)  # Red
            }
        ]
        
        self.hovered_button = None
        self.selected_mode = None
    
    def draw_gradient_background(self):
        """Vẽ background - dùng ảnh nếu có, không thì dùng màu đơn."""
        if self.background_image:
            # Dùng ảnh background
            self.window.blit(self.background_image, (0, 0))
        else:
            # Fallback: màu xanh nhạt đơn giản
            self.window.fill((200, 230, 255))
    
    def draw_wooden_board(self):
        """Vẽ khung bảng gỗ (phong cách cartoon)."""
        # Nền bảng chính (gỗ sáng)
        board_rect = pygame.Rect(self.board_x, self.board_y, self.board_width, self.board_height)
        pygame.draw.rect(self.window, self.wood_frame_color, board_rect, border_radius=15)
        
        # Viền trong (đường viền gỗ tối)
        inner_border = 12
        inner_rect = pygame.Rect(
            self.board_x + inner_border,
            self.board_y + inner_border,
            self.board_width - inner_border * 2,
            self.board_height - inner_border * 2
        )
        pygame.draw.rect(self.window, self.wood_dark, inner_rect, width=6, border_radius=10)
        
        # Góc kim loại (trang trí đinh vít)
        corner_size = 25
        corners = [
            (self.board_x + 20, self.board_y + 20),  # Trên-trái
            (self.board_x + self.board_width - 45, self.board_y + 20),  # Trên-phải
            (self.board_x + 20, self.board_y + self.board_height - 45),  # Dưới-trái
            (self.board_x + self.board_width - 45, self.board_y + self.board_height - 45)  # Dưới-phải
        ]
        for corner in corners:
            # Vòng ngoài
            pygame.draw.circle(self.window, self.metal_corner, corner, corner_size // 2)
            # Vòng trong (chi tiết đinh vít)
            pygame.draw.circle(self.window, (90, 105, 120), corner, corner_size // 3)
            # Dấu chéo
            pygame.draw.line(self.window, (70, 80, 90), 
                           (corner[0] - 6, corner[1]), 
                           (corner[0] + 6, corner[1]), 2)
            pygame.draw.line(self.window, (70, 80, 90), 
                           (corner[0], corner[1] - 6), 
                           (corner[0], corner[1] + 6), 2)
    
    def draw_button(self, button, is_hovered):
        """Vẽ nút phong cách cartoon (dùng ảnh tùy chỉnh nếu có)."""
        # Lấy vị trí nút
        x, y, w, h = button['rect'].x, button['rect'].y, button['rect'].width, button['rect'].height
        
        # Dùng ảnh nút tùy chỉnh nếu có
        if self.use_custom_buttons and 'blue' in self.button_images:
            # Xác định loại ảnh nút
            button_type = 'green' if button['mode'] == 'exit' else 'blue'
            
            if button_type in self.button_images:
                # Scale ảnh nút cho vừa
                button_img = pygame.transform.scale(self.button_images[button_type], (w, h))
                
                # Vẽ bóng cho hiệu ứng 3D
                if not is_hovered:
                    shadow_offset = 5
                    shadow_surf = pygame.Surface((w, h), pygame.SRCALPHA)
                    shadow_surf.fill((0, 0, 0, 80))
                    self.window.blit(shadow_surf, (x + shadow_offset, y + shadow_offset))
                
                # Vẽ ảnh nút (nâng lên một chút khi hover)
                button_y = y if is_hovered else y - 3
                self.window.blit(button_img, (x, button_y))
                
                # Thêm hiệu ứng phát sáng khi hover
                if is_hovered:
                    glow_surf = pygame.Surface((w, h), pygame.SRCALPHA)
                    glow_surf.fill((255, 255, 255, 30))
                    self.window.blit(glow_surf, (x, button_y))
                
                # Vẽ chữ lên trên với độ tương phản tốt hơn
                text_y_offset = 0 if is_hovered else -3
                
                # Bóng chữ để dễ đọc hơn
                text_shadow = self.button_font.render(button['text'], True, (0, 0, 0))
                shadow_rect = text_shadow.get_rect(center=(x + w // 2 + 2, y + h // 2 - 8 + text_y_offset))
                self.window.blit(text_shadow, shadow_rect)
                
                # Chữ chính
                text_surface = self.button_font.render(button['text'], True, WHITE)
                text_rect = text_surface.get_rect(center=(x + w // 2, y + h // 2 - 10 + text_y_offset))
                self.window.blit(text_surface, text_rect)
                
                # Phụ đề
                subtitle_surface = self.subtitle_font.render(button['subtitle'], True, (240, 240, 240))
                subtitle_rect = subtitle_surface.get_rect(center=(x + w // 2, y + h // 2 + 20 + text_y_offset))
                self.window.blit(subtitle_surface, subtitle_rect)
                
                return  # Xong với nút tùy chỉnh
        
        # Fallback: Vẽ nút thông thường
        # Hiệu ứng bóng 3D (lớp tối phía dưới)
        if not is_hovered:
            shadow_offset = 6
            shadow_rect = pygame.Rect(x + shadow_offset, y + shadow_offset, w, h)
            shadow_color = tuple(max(0, c - 60) for c in button['color'])
            pygame.draw.rect(self.window, shadow_color, shadow_rect, border_radius=12)
        
        # Màu chính của nút (sáng hơn khi hover)
        main_color = tuple(min(255, c + 30) for c in button['color']) if is_hovered else button['color']
        main_rect = pygame.Rect(x, y if is_hovered else y - 3, w, h)
        pygame.draw.rect(self.window, main_color, main_rect, border_radius=12)
        
        # Highlight trên cùng (hiệu ứng 3D)
        highlight_h = h // 3
        highlight_rect = pygame.Rect(x + 4, y + 4 if is_hovered else y + 1, w - 8, highlight_h)
        highlight_color = tuple(min(255, c + 40) for c in main_color)
        pygame.draw.rect(self.window, highlight_color, highlight_rect, border_radius=8)
        
        # Border
        border_color = (255, 220, 100) if is_hovered else (80, 60, 40)
        pygame.draw.rect(self.window, border_color, main_rect, width=4, border_radius=12)
        
        # Button text - centered
        text_surface = self.button_font.render(button['text'], True, WHITE)
        text_rect = text_surface.get_rect(center=(x + w // 2, y + h // 2 - 10 + (0 if is_hovered else -3)))
        self.window.blit(text_surface, text_rect)
        
        # Subtitle
        subtitle_surface = self.subtitle_font.render(button['subtitle'], True, (230, 230, 230))
        subtitle_rect = subtitle_surface.get_rect(center=(x + w // 2, y + h // 2 + 20 + (0 if is_hovered else -3)))
        self.window.blit(subtitle_surface, subtitle_rect)
    
    def draw(self):
        """Draw the menu screen."""
        # Draw gradient background
        self.draw_gradient_background()
        
        # Draw wooden board frame
        self.draw_wooden_board()
        
        # Title banner (colorful header like in the image)
        banner_width = 380
        banner_height = 60
        banner_x = (self.width - banner_width) // 2
        banner_y = self.board_y - 35
        
        # Banner shadow
        pygame.draw.rect(self.window, (100, 150, 50), 
                        pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height), 
                        border_radius=8)
        # Banner main
        pygame.draw.rect(self.window, (140, 200, 80), 
                        pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                        border_radius=8)
        # Banner highlight
        pygame.draw.rect(self.window, (170, 230, 110), 
                        pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20), 
                        border_radius=5)
        # Banner border
        pygame.draw.rect(self.window, (80, 120, 40), 
                        pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                        width=4, border_radius=8)
        
        # Title text
        title_surface = self.title_font.render("MENU", True, WHITE)
        title_rect = title_surface.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
        self.window.blit(title_surface, title_rect)
        
        # Draw all buttons với hitbox lớn hơn để dễ click
        mouse_pos = pygame.mouse.get_pos()
        HITBOX_PADDING = 8  # pixels thêm mỗi bên cho menu buttons (lớn hơn taskbar)
        for i, button in enumerate(self.buttons):
            # Tạo hitbox lớn hơn visual button
            hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
            is_hovered = hitbox.collidepoint(mouse_pos)
            if is_hovered:
                self.hovered_button = i
            self.draw_button(button, is_hovered)
        
        pygame.display.flip()
    
    def show_difficulty_select(self, mode_name):
        """Display difficulty selection screen."""
        running = True
        
        # Difficulty settings: (rows, cols, mine_spawn, display_name, description)
        # Optimized for modern screens (1920x1080 typical)
        if mode_name == 'vs':
            # VS mode - smaller boards for split screen
            difficulties = {
                'easy': (9, 9, 0.12, 'EASY', 'Beginner • 9×9 • AI Speed: Slow'),
                'medium': (12, 12, 0.15, 'MEDIUM', 'Intermediate • 12×12 • AI Speed: Normal'),
                'hard': (16, 16, 0.18, 'HARD', 'Expert • 16×16 • AI Speed: Fast')
            }
        else:
            # Classic/Solver mode - standard minesweeper sizes
            difficulties = {
                'easy': (9, 9, 0.12, 'EASY', 'Beginner • 9×9 • ~10 mines'),
                'normal': (16, 16, 0.16, 'NORMAL', 'Intermediate • 16×16 • ~40 mines'),
                'hard': (20, 24, 0.18, 'HARD', 'Expert • 20×24 • ~86 mines')
            }
        
        # Create difficulty buttons (vertical list)
        button_width = 450
        button_height = 100
        button_x = (self.width - button_width) // 2
        start_y = 180
        spacing = 120
        
        diff_buttons = []
        colors = [
            (100, 180, 100),  # Green - Easy
            (100, 150, 200),  # Blue - Medium  
            (200, 140, 70)    # Orange - Hard
        ]
        
        for i, (key, (rows, cols, mines, name, desc)) in enumerate(difficulties.items()):
            y = start_y + (i * spacing)
            diff_buttons.append({
                'rect': pygame.Rect(button_x, y, button_width, button_height),
                'key': key,
                'name': name,
                'description': desc,
                'color': colors[i],
                'rows': rows,
                'cols': cols,
                'mines': mines
            })
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None  # Back to menu
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1)
                    mouse_pos = pygame.mouse.get_pos()
                    HITBOX_PADDING = 8  # pixels thêm mỗi bên
                    for button in diff_buttons:
                        # Tạo hitbox lớn hơn visual button
                        hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                        if hitbox.collidepoint(mouse_pos):
                            return {
                                'key': button['key'],  # Add difficulty key for ranking
                                'rows': button['rows'],
                                'cols': button['cols'],
                                'mines': button['mines']
                            }
            
            # Draw difficulty screen
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title banner
            banner_width = 500
            banner_height = 70
            banner_x = (self.width - banner_width) // 2
            banner_y = 50
            
            # Banner color based on mode
            if mode_name == 'classic':
                banner_color = (80, 140, 200)  # Blue
                banner_dark = (50, 90, 140)
            else:
                banner_color = (220, 140, 60)  # Orange
                banner_dark = (160, 90, 30)
            
            # Banner shadow
            pygame.draw.rect(self.window, banner_dark, 
                            pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height), 
                            border_radius=8)
            # Banner main
            pygame.draw.rect(self.window, banner_color, 
                            pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                            border_radius=8)
            # Banner highlight
            bright_color = tuple(min(255, c + 50) for c in banner_color)
            pygame.draw.rect(self.window, bright_color, 
                            pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20), 
                            border_radius=5)
            
            # Title text
            if mode_name == 'classic':
                mode_title = "CLASSIC"
            elif mode_name == 'vs':
                mode_title = "VS MODE"
            else:
                mode_title = "SOLVER"
            title = self.title_font.render(mode_title, True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
            self.window.blit(title, title_rect)
            
            # Subtitle
            subtitle = self.subtitle_font.render("Choose Your Challenge", True, (220, 220, 220))
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, banner_y + banner_height + 25))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw difficulty buttons (using same 3D style) với hitbox lớn hơn
            mouse_pos = pygame.mouse.get_pos()
            HITBOX_PADDING = 8  # pixels thêm mỗi bên
            
            for button in diff_buttons:
                hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                is_hovered = hitbox.collidepoint(mouse_pos)
                
                temp_button = {
                    'rect': button['rect'],
                    'text': button['name'],
                    'subtitle': button['description'],
                    'color': button['color']
                }
                self.draw_button(temp_button, is_hovered)
            
            # Back hint
            back_y = self.height - 60
            back_text = self.subtitle_font.render("Press ESC to go back", True, SOFT_ORANGE)
            back_rect = back_text.get_rect(center=(self.width // 2, back_y))
            self.window.blit(back_text, back_rect)
            
            pygame.display.flip()
    
    def show_vs_mode_setup(self):
        """Display VS mode setup screen with difficulty and match type selection."""
        running = True
        selected_difficulty = None
        selected_match_type = None
        
        # Step 1: Select difficulty
        difficulty_settings = {
            'easy': (9, 9, 0.12, 'EASY', 'Beginner • 9×9 • AI Speed: Slow'),
            'medium': (12, 12, 0.15, 'MEDIUM', 'Intermediate • 12×12 • AI Speed: Normal'),
            'hard': (16, 16, 0.18, 'HARD', 'Expert • 16×16 • AI Speed: Fast')
        }
        
        # Create difficulty buttons
        button_width = 450
        button_height = 100
        button_x = (self.width - button_width) // 2
        start_y = 180
        spacing = 120
        
        diff_buttons = []
        colors = [
            (100, 180, 100),  # Green - Easy
            (100, 150, 200),  # Blue - Medium  
            (200, 140, 70)    # Orange - Hard
        ]
        
        for i, (key, (rows, cols, mines, name, desc)) in enumerate(difficulty_settings.items()):
            y = start_y + (i * spacing)
            diff_buttons.append({
                'rect': pygame.Rect(button_x, y, button_width, button_height),
                'key': key,
                'name': name,
                'description': desc,
                'color': colors[i],
                'rows': rows,
                'cols': cols,
                'mines': mines
            })
        
        # Select difficulty
        while running and selected_difficulty is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1)
                    mouse_pos = pygame.mouse.get_pos()
                    HITBOX_PADDING = 8
                    for button in diff_buttons:
                        hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                        if hitbox.collidepoint(mouse_pos):
                            selected_difficulty = button
                            break
            
            # Draw difficulty selection
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title
            banner_width = 500
            banner_height = 70
            banner_x = (self.width - banner_width) // 2
            banner_y = 50
            banner_color = (200, 80, 120)  # Pink-Red for VS
            banner_dark = (140, 50, 80)
            
            pygame.draw.rect(self.window, banner_dark, 
                            pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height), 
                            border_radius=8)
            pygame.draw.rect(self.window, banner_color, 
                            pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                            border_radius=8)
            bright_color = tuple(min(255, c + 50) for c in banner_color)
            pygame.draw.rect(self.window, bright_color, 
                            pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20), 
                            border_radius=5)
            
            title = self.title_font.render("🆚 VS MODE", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
            self.window.blit(title, title_rect)
            
            subtitle = self.subtitle_font.render("Step 1: Choose Difficulty", True, (220, 220, 220))
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, banner_y + banner_height + 25))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw difficulty buttons
            mouse_pos = pygame.mouse.get_pos()
            HITBOX_PADDING = 8
            for button in diff_buttons:
                hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                is_hovered = hitbox.collidepoint(mouse_pos)
                
                temp_button = {
                    'rect': button['rect'],
                    'text': button['name'],
                    'subtitle': button['description'],
                    'color': button['color']
                }
                self.draw_button(temp_button, is_hovered)
            
            back_y = start_y + (3 * spacing) + 30
            back_text = self.subtitle_font.render("Press ESC to return to menu", True, SOFT_ORANGE)
            back_rect = back_text.get_rect(center=(self.width // 2, back_y))
            self.window.blit(back_text, back_rect)
            
            pygame.display.flip()
        
        if selected_difficulty is None:
            return None
        
        # Step 2: Select match type
        match_types = [
            {'key': 'single', 'name': 'SINGLE ROUND', 'desc': 'One round winner takes all', 'color': (100, 180, 100)},
            {'key': 'best_of_3', 'name': 'BEST OF 3', 'desc': 'First to 2 wins', 'color': (100, 150, 200)},
            {'key': 'best_of_5', 'name': 'BEST OF 5', 'desc': 'First to 3 wins', 'color': (200, 140, 70)}
        ]
        
        match_buttons = []
        for i, match_type in enumerate(match_types):
            y = start_y + (i * spacing)
            match_buttons.append({
                'rect': pygame.Rect(button_x, y, button_width, button_height),
                **match_type
            })
        
        while running and selected_match_type is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1)
                    mouse_pos = pygame.mouse.get_pos()
                    HITBOX_PADDING = 8
                    for button in match_buttons:
                        hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                        if hitbox.collidepoint(mouse_pos):
                            selected_match_type = button['key']
                            break
            
            # Draw match type selection
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title
            pygame.draw.rect(self.window, banner_dark, 
                            pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height), 
                            border_radius=8)
            pygame.draw.rect(self.window, banner_color, 
                            pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                            border_radius=8)
            pygame.draw.rect(self.window, bright_color, 
                            pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20), 
                            border_radius=5)
            
            title = self.title_font.render("🆚 VS MODE", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
            self.window.blit(title, title_rect)
            
            subtitle = self.subtitle_font.render("Step 2: Choose Match Type", True, (220, 220, 220))
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, banner_y + banner_height + 25))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw match type buttons
            mouse_pos = pygame.mouse.get_pos()
            HITBOX_PADDING = 8
            for button in match_buttons:
                hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                is_hovered = hitbox.collidepoint(mouse_pos)
                
                temp_button = {
                    'rect': button['rect'],
                    'text': button['name'],
                    'subtitle': button['desc'],
                    'color': button['color']
                }
                self.draw_button(temp_button, is_hovered)
            
            back_text = self.subtitle_font.render("Press ESC to go back", True, SOFT_ORANGE)
            back_rect = back_text.get_rect(center=(self.width // 2, back_y))
            self.window.blit(back_text, back_rect)
            
            pygame.display.flip()
        
        if selected_match_type is None:
            return None
        
        # Return combined settings
        return {
            'key': selected_difficulty['key'],
            'rows': selected_difficulty['rows'],
            'cols': selected_difficulty['cols'],
            'mines': selected_difficulty['mines'],
            'match_type': selected_match_type
        }
    
    def show_load_type_selection(self):
        """Display selection between Classic Load and VS Mode Load."""
        running = True
        clock = pygame.time.Clock()
        
        # Create buttons
        button_width = 400
        button_height = 100
        button_x = (self.width - button_width) // 2
        start_y = 200
        spacing = 130
        
        load_buttons = [
            {
                'rect': pygame.Rect(button_x, start_y, button_width, button_height),
                'mode': 'classic',
                'text': 'CLASSIC',
                'subtitle': '📂 Continue your solo game',
                'color': (100, 150, 200)  # Blue
            },
            {
                'rect': pygame.Rect(button_x, start_y + spacing, button_width, button_height),
                'mode': 'vs',
                'text': 'VS MODE',
                'subtitle': '🤖 Continue VS AI match',
                'color': (200, 140, 70)  # Orange
            }
        ]
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'menu'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    HITBOX_PADDING = 8
                    for button in load_buttons:
                        hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                        if hitbox.collidepoint(mouse_pos):
                            return button['mode']
            
            # Draw
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title banner
            banner_width = 500
            banner_height = 70
            banner_x = (self.width - banner_width) // 2
            banner_y = 60
            
            pygame.draw.rect(self.window, (50, 90, 140),
                           pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height),
                           border_radius=8)
            pygame.draw.rect(self.window, (80, 140, 200),
                           pygame.Rect(banner_x, banner_y, banner_width, banner_height),
                           border_radius=8)
            pygame.draw.rect(self.window, (130, 190, 250),
                           pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20),
                           border_radius=5)
            
            title = self.title_font.render("LOAD GAME", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
            self.window.blit(title, title_rect)
            
            # Subtitle
            subtitle = self.subtitle_font.render("Choose game type to load", True, SOFT_ORANGE)
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, banner_y + banner_height + 30))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw buttons
            mouse_pos = pygame.mouse.get_pos()
            HITBOX_PADDING = 8
            for button in load_buttons:
                hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                is_hovered = hitbox.collidepoint(mouse_pos)
                self.draw_button(button, is_hovered)
            
            # Back hint
            back_text = self.subtitle_font.render("Press ESC to go back", True, SOFT_ORANGE)
            back_rect = back_text.get_rect(center=(self.width // 2, self.height - 60))
            self.window.blit(back_text, back_rect)
            
            pygame.display.flip()
            clock.tick(60)
        
        return 'menu'
    
    def show_load_menu(self):
        """Display load game menu - first show type selection."""
        # First show type selection
        load_type = self.show_load_type_selection()
        
        if load_type == 'quit':
            return 'quit'
        elif load_type == 'menu':
            return 'menu'
        elif load_type == 'vs':
            return self.show_vs_load_menu()
        else:
            return self.show_classic_load_menu()
    
    def show_classic_load_menu(self):
        """Display classic mode load game menu."""
        from gui_user import User
        
        # Create LoadMenuManager
        load_manager = LoadMenuManager(self.width, self.height)
        
        # Check if there are any saves
        if not load_manager.has_saves():
            print("⚠️  No saved games found")
            return 'menu'
        
        running = True
        selected_save = None
        clock = pygame.time.Clock()
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'menu'
                    elif event.key == pygame.K_UP:
                        load_manager.handle_scroll(-30)
                    elif event.key == pygame.K_DOWN:
                        load_manager.handle_scroll(30)
                elif event.type == pygame.MOUSEWHEEL:
                    # Mouse wheel scrolling ONLY - không xử lý click
                    load_manager.handle_scroll(-event.y * 30)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1), không xử lý wheel click
                    mouse_pos = pygame.mouse.get_pos()
                    result = load_manager.handle_click(mouse_pos)
                    
                    if result:
                        action, index = result
                        
                        if action == 'back':
                            return 'menu'
                        elif action == 'delete':
                            # Delete save
                            if load_manager.delete_save(index):
                                # Check if all saves deleted
                                if not load_manager.has_saves():
                                    print("⚠️  All saves deleted")
                                    return 'menu'
                        elif action == 'load':
                            # Load save
                            selected_save = index
                            running = False
            
            # Update
            mouse_pos = pygame.mouse.get_pos()
            load_manager.update(mouse_pos)
            
            # Draw
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title
            title = self.title_font.render("LOAD GAME", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, 50))
            self.window.blit(title, title_rect)
            
            # Subtitle
            subtitle = self.subtitle_font.render("Choose a save to continue", True, SOFT_ORANGE)
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, 85))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw load manager
            load_manager.draw(self.window)
            
            pygame.display.flip()
            clock.tick(60)
        
        # Load selected save
        if selected_save is not None:
            print(f"📂 Loading save {selected_save+1}...")
            save_data = load_manager.get_save_data(selected_save)
            
            if save_data:
                difficulty_name = save_data.get('difficulty_name', None)
                ms = User(save_data['rows'], save_data['cols'], save_data['mine_spawn'], difficulty_name=difficulty_name)
                if ms.load_game(selected_save):
                    ms.draw()
                    pygame.display.flip()
                    ms.play()
                # After playing, reinit for menu
                pygame.init()
                self.window = pygame.display.set_mode((self.width, self.height))
                pygame.display.set_caption("Minesweeper - Menu")
        
        return 'menu'
    
    def show_vs_load_menu(self):
        """Display VS mode load game menu."""
        from gui_vs_mode import VSMode
        import json
        
        # Load VS saves
        saves_file = get_resource_path(os.path.join('saves', 'vs_saves.json'))
        try:
            with open(saves_file, 'r') as f:
                vs_saves = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            vs_saves = []
        
        if not vs_saves:
            print("⚠️  No VS Mode saved games found")
            return 'menu'
        
        running = True
        clock = pygame.time.Clock()
        scroll_offset = 0
        
        # Layout
        content_x = 100
        content_y = 150
        content_width = self.width - 200
        content_height = 400
        item_height = 80
        item_spacing = 10
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'menu'
                elif event.type == pygame.MOUSEWHEEL:
                    total_height = len(vs_saves) * (item_height + item_spacing)
                    max_scroll = max(0, total_height - content_height)
                    scroll_offset -= event.y * 30
                    scroll_offset = max(0, min(max_scroll, scroll_offset))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Back button
                    back_rect = pygame.Rect((self.width - 200) // 2, self.height - 70, 200, 50)
                    if back_rect.collidepoint(mouse_pos):
                        return 'menu'
                    
                    # Check save buttons
                    for i, save in enumerate(vs_saves):
                        y_pos = content_y + i * (item_height + item_spacing) - scroll_offset
                        if content_y <= y_pos <= content_y + content_height - item_height:
                            item_rect = pygame.Rect(content_x, y_pos, content_width - 100, item_height)
                            delete_rect = pygame.Rect(content_x + content_width - 90, y_pos, 80, item_height)
                            
                            if delete_rect.collidepoint(mouse_pos):
                                # Delete save
                                vs_saves.pop(i)
                                with open(saves_file, 'w') as f:
                                    json.dump(vs_saves, f, indent=2)
                                if not vs_saves:
                                    return 'menu'
                                break
                            elif item_rect.collidepoint(mouse_pos):
                                # Load save - return tuple directly (don't quit display here)
                                print(f"📂 Loading VS save {i+1}...")
                                return ('vs_load', save)
            
            # Draw
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title
            title = self.title_font.render("VS MODE SAVES", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, 60))
            self.window.blit(title, title_rect)
            
            subtitle = self.subtitle_font.render("Select a save to continue", True, SOFT_ORANGE)
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, 100))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw saves
            mouse_pos = pygame.mouse.get_pos()
            clip_rect = pygame.Rect(content_x - 10, content_y, content_width + 20, content_height)
            self.window.set_clip(clip_rect)
            
            for i, save in enumerate(vs_saves):
                y_pos = content_y + i * (item_height + item_spacing) - scroll_offset
                
                if y_pos + item_height < content_y or y_pos > content_y + content_height:
                    continue
                
                # Save item background
                item_rect = pygame.Rect(content_x, y_pos, content_width - 100, item_height)
                is_hovered = item_rect.collidepoint(mouse_pos)
                color = (80, 140, 180) if is_hovered else (60, 100, 140)
                pygame.draw.rect(self.window, color, item_rect, border_radius=10)
                pygame.draw.rect(self.window, (100, 160, 200), item_rect, width=2, border_radius=10)
                
                # Save info
                font = pygame.font.Font(None, 28)
                text = f"Save {i+1}: {save.get('rows', '?')}×{save.get('cols', '?')} | "
                text += f"Round {save.get('current_round', '?')} | "
                text += f"Score: {save.get('player_wins', 0)} - {save.get('ai_wins', 0)}"
                text_surf = font.render(text, True, WHITE)
                self.window.blit(text_surf, (content_x + 15, y_pos + 15))
                
                # Timestamp
                timestamp = save.get('timestamp', 'Unknown')
                if timestamp != 'Unknown':
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(timestamp)
                        timestamp = dt.strftime('%Y-%m-%d %H:%M')
                    except:
                        pass
                time_surf = font.render(f"📅 {timestamp}", True, (180, 180, 180))
                self.window.blit(time_surf, (content_x + 15, y_pos + 45))
                
                # Delete button
                delete_rect = pygame.Rect(content_x + content_width - 90, y_pos, 80, item_height)
                del_hovered = delete_rect.collidepoint(mouse_pos)
                del_color = (200, 80, 80) if del_hovered else (150, 60, 60)
                pygame.draw.rect(self.window, del_color, delete_rect, border_radius=10)
                del_text = font.render("🗑️", True, WHITE)
                del_text_rect = del_text.get_rect(center=delete_rect.center)
                self.window.blit(del_text, del_text_rect)
            
            self.window.set_clip(None)
            
            # Back button
            back_rect = pygame.Rect((self.width - 200) // 2, self.height - 70, 200, 50)
            back_hovered = back_rect.collidepoint(mouse_pos)
            back_color = (100, 100, 100) if back_hovered else (70, 70, 70)
            pygame.draw.rect(self.window, back_color, back_rect, border_radius=10)
            back_text = pygame.font.Font(None, 32).render("← BACK", True, WHITE)
            back_text_rect = back_text.get_rect(center=back_rect.center)
            self.window.blit(back_text, back_text_rect)
            
            pygame.display.flip()
            clock.tick(60)
        
        return 'menu'
    
    def show_rankings(self):
        """Display rankings leaderboard with tabs for each difficulty."""
        import json
        import os
        
        # Load rankings from JSON
        save_dir = get_resource_path('saves')
        ranking_file = os.path.join(save_dir, 'rankings.json')
        
        default_rankings = {
            'easy': [],
            'normal': [],
            'hard': []
        }
        
        if os.path.exists(ranking_file):
            try:
                with open(ranking_file, 'r', encoding='utf-8') as f:
                    rankings = json.load(f)
                    # Migrate old 'medium' to 'normal' if exists
                    if 'medium' in rankings and 'normal' not in rankings:
                        rankings['normal'] = rankings['medium']
                    # Ensure all keys exist
                    for key in ['easy', 'normal', 'hard']:
                        if key not in rankings:
                            rankings[key] = []
            except:
                rankings = default_rankings
        else:
            rankings = default_rankings
        
        # UI state
        selected_tab = 'easy'
        scroll_offset = 0
        running = True
        clock = pygame.time.Clock()
        
        # Tab layout
        tab_width = 180
        tab_height = 60
        tab_y = 120
        
        tabs = [
            {'key': 'easy', 'name': 'EASY', 'color': (100, 180, 100)},
            {'key': 'normal', 'name': 'NORMAL', 'color': (100, 150, 200)},
            {'key': 'hard', 'name': 'HARD', 'color': (200, 140, 70)}
        ]
        
        tab_x_start = (self.width - (len(tabs) * tab_width)) // 2
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'menu'
                    elif event.key == pygame.K_UP:
                        scroll_offset = max(0, scroll_offset - 30)
                    elif event.key == pygame.K_DOWN:
                        current_rankings = rankings[selected_tab]
                        item_height = 45
                        content_height = 330
                        total_height = len(current_rankings) * item_height + 20
                        max_scroll = max(0, total_height - content_height)
                        scroll_offset = min(max_scroll, scroll_offset + 30)
                elif event.type == pygame.MOUSEWHEEL:
                    current_rankings = rankings[selected_tab]
                    item_height = 45
                    content_height = 330
                    total_height = len(current_rankings) * item_height + 20
                    max_scroll = max(0, total_height - content_height)
                    scroll_offset -= event.y * 30
                    scroll_offset = max(0, min(max_scroll, scroll_offset))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1)
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # Check tab clicks
                    for i, tab in enumerate(tabs):
                        tab_rect = pygame.Rect(tab_x_start + i * tab_width, tab_y, tab_width, tab_height)
                        if tab_rect.collidepoint(mouse_pos):
                            selected_tab = tab['key']
                            scroll_offset = 0  # Reset scroll when changing tabs
                            break
            
            # Draw
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title
            title = self.title_font.render("🏆 RANKINGS", True, (255, 215, 0))
            title_rect = title.get_rect(center=(self.width // 2, 50))
            self.window.blit(title, title_rect)
            
            # Subtitle
            subtitle = self.subtitle_font.render("Top 10 Players by Difficulty", True, SOFT_ORANGE)
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, 85))
            self.window.blit(subtitle, subtitle_rect)
            
            # Draw tabs
            for i, tab in enumerate(tabs):
                tab_rect = pygame.Rect(tab_x_start + i * tab_width, tab_y, tab_width, tab_height)
                
                # Tab background
                if tab['key'] == selected_tab:
                    # Active tab - brighter
                    pygame.draw.rect(self.window, tab['color'], tab_rect, border_radius=10)
                    pygame.draw.rect(self.window, WHITE, tab_rect, width=3, border_radius=10)
                else:
                    # Inactive tab - darker
                    dark_color = tuple(int(c * 0.6) for c in tab['color'])
                    pygame.draw.rect(self.window, dark_color, tab_rect, border_radius=10)
                    pygame.draw.rect(self.window, (150, 150, 150), tab_rect, width=2, border_radius=10)
                
                # Tab text
                tab_font = Menu.get_font( 32 if tab['key'] == selected_tab else 28)
                tab_text = tab_font.render(tab['name'], True, WHITE)
                tab_text_rect = tab_text.get_rect(center=tab_rect.center)
                self.window.blit(tab_text, tab_text_rect)
            
            # Content area
            content_x = self.board_x + 30
            content_y_start = tab_y + tab_height + 20
            content_width = self.board_width - 60
            content_height = 330
            
            # Get current rankings
            current_rankings = rankings[selected_tab]
            
            # Calculate scrolling
            item_height = 45
            total_height = len(current_rankings) * item_height + 20
            max_scroll = max(0, total_height - content_height)
            
            # Create content surface
            content_surface = pygame.Surface((content_width, total_height), pygame.SRCALPHA)
            content_surface.fill((0, 0, 0, 0))
            
            # Draw rankings
            if len(current_rankings) == 0:
                # No rankings yet
                no_data_font = Menu.get_font( 36)
                no_data_text = no_data_font.render("No rankings yet!", True, (180, 180, 180))
                no_data_rect = no_data_text.get_rect(center=(content_width // 2, content_height // 2))
                content_surface.blit(no_data_text, no_data_rect)
            else:
                # Draw each ranking entry
                rank_font = Menu.get_font( 32)
                name_font = Menu.get_font( 36)
                time_font = Menu.get_font( 32)
                date_font = Menu.get_font( 24)
                
                for i, entry in enumerate(current_rankings):
                    entry_y = i * item_height
                    
                    # Background
                    entry_rect = pygame.Rect(10, entry_y, content_width - 20, 42)
                    if i < 3:
                        # Top 3 - special colors
                        medal_colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]  # Gold, Silver, Bronze
                        bg_color = medal_colors[i] + (100,)
                    else:
                        bg_color = (60, 60, 60, 150)
                    
                    pygame.draw.rect(content_surface, bg_color, entry_rect, border_radius=8)
                    pygame.draw.rect(content_surface, (150, 150, 150), entry_rect, width=2, border_radius=8)
                    
                    # Rank
                    rank_text = rank_font.render(f"#{i+1}", True, WHITE if i >= 3 else (50, 50, 50))
                    rank_rect = rank_text.get_rect(left=entry_rect.left + 15, centery=entry_rect.centery)
                    content_surface.blit(rank_text, rank_rect)
                    
                    # Name
                    name_text = name_font.render(entry['name'], True, WHITE if i >= 3 else (50, 50, 50))
                    name_rect = name_text.get_rect(left=entry_rect.left + 80, centery=entry_rect.centery - 5)
                    content_surface.blit(name_text, name_rect)
                    
                    # Time
                    time_seconds = entry['time']
                    time_str = f"{int(time_seconds // 60):02d}:{int(time_seconds % 60):02d}"
                    time_text = time_font.render(time_str, True, (100, 255, 100) if i >= 3 else (20, 120, 20))
                    time_rect = time_text.get_rect(right=entry_rect.right - 15, centery=entry_rect.centery)
                    content_surface.blit(time_text, time_rect)
            
            # Blit content surface with clipping
            clip_rect = pygame.Rect(content_x, content_y_start, content_width, content_height)
            self.window.set_clip(clip_rect)
            self.window.blit(content_surface, (content_x, content_y_start - scroll_offset))
            self.window.set_clip(None)
            
            # Draw scrollbar if needed
            if total_height > content_height:
                scrollbar_x = content_x + content_width + 5
                scrollbar_y = content_y_start
                scrollbar_width = 12
                scrollbar_height = content_height
                
                # Scrollbar track
                pygame.draw.rect(self.window, (80, 80, 80), 
                               (scrollbar_x, scrollbar_y, scrollbar_width, scrollbar_height), 
                               border_radius=6)
                
                # Scrollbar handle
                handle_height = max(30, int(content_height * content_height / total_height))
                handle_y = scrollbar_y + int(scroll_offset * (scrollbar_height - handle_height) / max_scroll)
                pygame.draw.rect(self.window, (180, 180, 180), 
                               (scrollbar_x, handle_y, scrollbar_width, handle_height), 
                               border_radius=6)
            
            # Back hint
            hint_font = Menu.get_font( 28)
            hint_text = hint_font.render("Press ESC to go back", True, (200, 200, 200))
            hint_rect = hint_text.get_rect(center=(self.width // 2, self.height - 30))
            self.window.blit(hint_text, hint_rect)
            
            pygame.display.flip()
            clock.tick(60)
        
        return 'menu'
    
    def show_tutorial(self):
        """Display tutorial screen with game rules."""
        running = True
        scroll_offset = 0  # Vertical scroll offset
        max_scroll = 0     # Maximum scroll value
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
                        return 'menu'  # Back to menu
                    elif event.key == pygame.K_UP:
                        scroll_offset = max(0, scroll_offset - 30)
                    elif event.key == pygame.K_DOWN:
                        scroll_offset = min(max_scroll, scroll_offset + 30)
                elif event.type == pygame.MOUSEWHEEL:
                    # Scroll with mouse wheel
                    scroll_offset -= event.y * 30
                    scroll_offset = max(0, min(max_scroll, scroll_offset))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Check if click is outside scrollable area (to close)
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if mouse_x < self.board_x or mouse_x > self.board_x + self.board_width:
                        return 'menu'
            
            # Draw tutorial screen
            self.draw_gradient_background()
            self.draw_wooden_board()
            
            # Title banner (purple for tutorial)
            banner_width = 500
            banner_height = 70
            banner_x = (self.width - banner_width) // 2
            banner_y = 40
            banner_color = (180, 100, 180)  # Purple
            banner_dark = (120, 60, 120)
            
            # Banner shadow
            pygame.draw.rect(self.window, banner_dark, 
                            pygame.Rect(banner_x + 4, banner_y + 4, banner_width, banner_height), 
                            border_radius=8)
            # Banner main
            pygame.draw.rect(self.window, banner_color, 
                            pygame.Rect(banner_x, banner_y, banner_width, banner_height), 
                            border_radius=8)
            # Banner highlight
            pygame.draw.rect(self.window, (210, 140, 210), 
                            pygame.Rect(banner_x + 10, banner_y + 5, banner_width - 20, 20), 
                            border_radius=5)
            
            # Title text
            title = self.title_font.render("TUTORIAL", True, WHITE)
            title_rect = title.get_rect(center=(self.width // 2, banner_y + banner_height // 2))
            self.window.blit(title, title_rect)
            
            # Tutorial content
            tutorial_text = [
                "🎯 OBJECTIVE:",
                "   • Reveal all cells without hitting a mine!",
                "   • You WIN when all safe cells are revealed",
                "   • You LOSE if you reveal a mine - BOOM! 💣",
                "",
                "🎮 BASIC CONTROLS:",
                "   • LEFT CLICK: Reveal a cell",
                "   • RIGHT CLICK: Place/remove flag (mark mine)",
                "   • Click FACE BUTTON: New game",
                "",
                "🔢 UNDERSTANDING NUMBERS:",
                "   • Number shows mines around that cell (1-8)",
                "   • '1' = 1 mine nearby, '8' = 8 mines nearby!",
                "   • Empty cell = 0 mines, auto-reveals around",
                "",
                "🚩 FLAG SYSTEM:",
                "   • Mark cells you think have mines",
                "   • Can't place more flags than total mines",
                "   • Right-click again to remove flag",
                "   • Flags help track, but aren't required to win!",
                "",
                "💡 AUTO-REVEAL (Propagation):",
                "   • If cell has 0 mines around, surrounding cells open",
                "   • Continues until numbers are found",
                "   • Helps clear safe areas quickly!",
                "",
                "🎯 WINNING STRATEGY:",
                "   • Look for patterns: 1-2-1 means corner mines",
                "   • Use logic, not guessing!",
                "   • Flag obvious mines first",
                "   • Count remaining mines at top",
                "",
                "⌨️  KEYBOARD SHORTCUTS:",
                "   • R: New game (same difficulty)",
                "   • N: New game (alternative)",
                "   • H: Hint (Classic mode)",
                "   • M: Toggle background music",
                "   • S: Toggle sound effects",
                "   • ESC: Return to menu",
                "",
                "😊 FACE EMOTIONS:",
                "   • 😊 Happy: Normal play",
                "   • 😮 Surprised: Clicking/holding",
                "   • 😎 Cool: You won!",
                "   • 😵 Dead: Hit a mine!",
                "",
                "🌊 SPECIAL EFFECTS:",
                "   • Screen shake when mine explodes",
                "   • Shockwave expands from explosion",
                "   • Submarine sonar sounds on reveal",
                "   • Underwater explosion sounds",
                "",
                "🎮 GAME MODES:",
                "   • CLASSIC: Play solo, save scores",
                "   • SOLVER: Watch AI play & learn",
                "   • VS MODE: Race against AI!",
                "",
                "📊 DIFFICULTY LEVELS:",
                "   • EASY: 9×9, ~10 mines (beginner)",
                "   • NORMAL: 16×16, ~40 mines (intermediate)",
                "   • HARD: 20×24, ~86 mines (expert!)",
                "",
                "💎 PRO TIPS:",
                "   • Start from corners for safety",
                "   • Mark mines immediately when sure",
                "   • Don't guess - use logic!",
                "   • Practice patterns on Easy first",
                "",
                "← Press ESC to return to menu"
            ]
            
            # Define scrollable content area (responsive to window size)
            content_start_y = banner_y + banner_height + 20
            content_area_height = max(300, self.board_y + self.board_height - content_start_y - 20)
            left_margin = self.board_x + 30
            right_margin = self.board_x + self.board_width - 50
            
            # Calculate required height first
            temp_y = 10
            for line in tutorial_text:
                if line.startswith("🎯") or line.startswith("🎮") or line.startswith("🔢") or line.startswith("⌨️") or line.startswith("🚩") or line.startswith("💡") or line.startswith("😊") or line.startswith("🌊") or line.startswith("📊") or line.startswith("💎"):
                    temp_y += 35
                elif line == "":
                    temp_y += 10
                else:
                    temp_y += 28
            
            # Create surface for scrollable content (dynamic height)
            required_height = max(2000, temp_y + 100)
            content_surface = pygame.Surface((self.board_width - 60, required_height), pygame.SRCALPHA)
            content_surface.fill((0, 0, 0, 0))
            
            # Draw content on surface
            y_offset = 10
            for line in tutorial_text:
                # Check if line is a section header (with emoji)
                if any(line.startswith(emoji) for emoji in ["🎯", "🎮", "🔢", "⌨️", "🚩", "💡", "😊", "🌊", "📊", "💎"]):
                    color = YELLOW
                    font = self.tutorial_title_font
                elif line.startswith("←"):
                    color = SOFT_ORANGE
                    font = self.tutorial_font
                else:
                    color = WHITE
                    font = self.tutorial_font
                
                text_surface = font.render(line, True, color)
                content_surface.blit(text_surface, (0, y_offset))
                
                # Spacing: headers get more space
                if any(line.startswith(emoji) for emoji in ["🎯", "🎮", "🔢", "⌨️", "🚩", "💡", "😊", "🌊", "📊", "💎"]):
                    y_offset += 35
                elif line == "":
                    y_offset += 10
                else:
                    y_offset += 28
            
            # Calculate total content height and max scroll
            total_content_height = y_offset + 20
            max_scroll = max(0, total_content_height - content_area_height)
            
            # Set clipping rect for content area
            content_clip = pygame.Rect(self.board_x, content_start_y, self.board_width, content_area_height)
            self.window.set_clip(content_clip)
            
            # Blit scrollable content
            self.window.blit(content_surface, (left_margin, content_start_y - scroll_offset))
            
            # Remove clipping
            self.window.set_clip(None)
            
            # Draw scrollbar indicator (only if content is scrollable)
            if max_scroll > 0:
                scrollbar_x = self.board_x + self.board_width - 25
                scrollbar_width = 8
                scrollbar_height = max(50, int(content_area_height * content_area_height / total_content_height))
                scrollbar_y_offset = int(scroll_offset * (content_area_height - scrollbar_height) / max_scroll)
                scrollbar_y = content_start_y + scrollbar_y_offset
                
                # Scrollbar background
                pygame.draw.rect(self.window, (100, 70, 50), 
                               (scrollbar_x, content_start_y, scrollbar_width, content_area_height),
                               border_radius=4)
                
                # Scrollbar thumb
                pygame.draw.rect(self.window, (220, 180, 140),
                               (scrollbar_x, scrollbar_y, scrollbar_width, scrollbar_height),
                               border_radius=4)
                
                # Scroll hint at bottom (if not at bottom)
                if scroll_offset < max_scroll - 10:
                    hint_y = content_start_y + content_area_height - 30
                    hint_text = self.subtitle_font.render("↓ Scroll for more ↓", True, (255, 215, 0))
                    hint_rect = hint_text.get_rect(center=(self.board_x + self.board_width // 2, hint_y))
                    # Semi-transparent background
                    bg_rect = hint_rect.inflate(20, 10)
                    bg_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
                    bg_surf.fill((100, 70, 50, 200))
                    self.window.blit(bg_surf, bg_rect)
                    self.window.blit(hint_text, hint_rect)
            
            pygame.display.flip()
    
    def run(self):
        """Main menu loop - returns selected mode."""
        clock = pygame.time.Clock()
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.selected_mode = 'quit'
                    running = False
                
                elif event.type == pygame.VIDEORESIZE:
                    # Handle window resize
                    self.width = max(self.min_width, event.w)
                    self.height = max(self.min_height, event.h)
                    self.window = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    # Reload background để scale lại
                    if hasattr(self, 'background_image') and self.background_image:
                        bg_path = os.path.join('img', 'back_ground_best.jpg')
                        if os.path.exists(bg_path):
                            bg_img = pygame.image.load(bg_path)
                            self.background_image = pygame.transform.scale(bg_img, (self.width, self.height))
                    print(f"↔️  Window resized to: {self.width}x{self.height}")
                
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Chỉ xử lý LEFT CLICK (button 1), bỏ qua scroll wheel (4, 5)
                    mouse_pos = pygame.mouse.get_pos()
                    HITBOX_PADDING = 8  # pixels thêm mỗi bên
                    for button in self.buttons:
                        # Tạo hitbox lớn hơn visual button
                        hitbox = button['rect'].inflate(HITBOX_PADDING * 2, HITBOX_PADDING * 2)
                        if hitbox.collidepoint(mouse_pos):
                            print(f"🖱️  Button clicked: mode='{button['mode']}', text='{button['text']}'")
                            if button['mode'] == 'exit':
                                # Exit button clicked
                                print("👋 Exit button clicked - Goodbye!")
                                self.selected_mode = 'quit'
                                running = False
                            elif button['mode'] == 'tutorial':
                                result = self.show_tutorial()
                                if result == 'quit':
                                    self.selected_mode = 'quit'
                                    running = False
                                # If 'menu', continue the loop
                            elif button['mode'] == 'load':
                                result = self.show_load_menu()
                                if result == 'quit':
                                    self.selected_mode = 'quit'
                                    running = False
                                elif isinstance(result, tuple) and result[0] == 'vs_load':
                                    # VS Mode load - return directly
                                    pygame.display.quit()
                                    return result
                                # If 'menu', continue the loop
                            elif button['mode'] == 'rankings':
                                result = self.show_rankings()
                                if result == 'quit':
                                    self.selected_mode = 'quit'
                                    running = False
                                # If 'menu', continue the loop
                            elif button['mode'] == 'vs':
                                # VS mode - show difficulty and match type selection
                                difficulty = self.show_vs_mode_setup()
                                if difficulty is not None:
                                    pygame.display.quit()
                                    return ('vs', difficulty)
                                # If None, user pressed ESC, continue showing menu
                            elif button['mode'] == 'classic' or button['mode'] == 'solver':
                                # Classic and Solver modes - show difficulty selection
                                print(f"🎮 Showing difficulty selection for mode: {button['mode']}")
                                difficulty = self.show_difficulty_select(button['mode'])
                                if difficulty is not None:
                                    # Return both mode and difficulty
                                    print(f"✅ Difficulty selected: {difficulty}")
                                    pygame.display.quit()
                                    return (button['mode'], difficulty)
                                else:
                                    print("⚠️  No difficulty selected (ESC pressed)")
                                # If None, user pressed ESC, continue showing menu
                            break
            
            self.draw()
            clock.tick(60)
        
        # Don't quit pygame here - let the caller handle it
        # This allows the game to reuse the pygame context
        pygame.display.quit()  # Only close the window, not pygame
        return (self.selected_mode, None)  # Return tuple for consistency


# Test menu standalone
if __name__ == '__main__':
    menu = Menu()
    mode = menu.run()
    print(f"Selected mode: {mode}")

