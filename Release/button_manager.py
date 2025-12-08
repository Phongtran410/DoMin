"""
🎮 Button Manager Module
Quản lý tập trung tất cả buttons trong game

Tách logic button ra khỏi gui_game.py để code sạch hơn
"""

import pygame
from typing import Optional, Callable, Dict
from modern_button import ModernButton, ButtonStyle, ButtonGroup
from button_config import ButtonConfig


class GameButtonManager:
    """
    Quản lý tất cả buttons trong game
    
    Responsibilities:
    - Tạo và khởi tạo buttons
    - Quản lý button group
    - Xử lý button events
    - Update và draw buttons
    - Maintain backward compatibility
    """
    
    def __init__(self, game_instance, window_width: int, color_scheme: str = 'classic'):
        """
        Khởi tạo button manager
        
        Args:
            game_instance: Instance của Minesweeper class
            window_width: Chiều rộng cửa sổ
            color_scheme: 'classic' hoặc 'solver'
        """
        self.game = game_instance
        self.window_width = window_width
        self.color_scheme = color_scheme
        
        # Button instances
        self.exit_button: Optional[ModernButton] = None
        self.refresh_button: Optional[ModernButton] = None
        self.save_button: Optional[ModernButton] = None
        self.hint_button: Optional[ModernButton] = None
        self.peek_button: Optional[ModernButton] = None
        self.sound_button: Optional[ModernButton] = None
        
        # Button group
        self.button_group = ButtonGroup()
        
        # Backward compatibility rects
        self.button_rects: Dict[str, Optional[pygame.Rect]] = {}
        
        # Initialize buttons
        self._create_buttons()
    
    def _create_buttons(self):
        """Tạo tất cả buttons dựa trên config"""
        # Lấy positions từ config
        positions = ButtonConfig.calculate_positions(self.window_width, self.color_scheme)
        
        # === EXIT BUTTON ===
        exit_cfg = positions['exit']
        self.exit_button = ModernButton(
            x=exit_cfg['x'],
            y=exit_cfg['y'],
            width=exit_cfg['width'],
            height=exit_cfg['height'],
            text=exit_cfg['text'],
            style=exit_cfg['style'],
            icon=self.game.exit_icon,
            callback=self._on_exit_click
        )
        self.button_group.add(self.exit_button)
        self.button_rects['exit'] = pygame.Rect(
            exit_cfg['x'], exit_cfg['y'], 
            exit_cfg['width'], exit_cfg['height']
        )
        
        # === REFRESH BUTTON ===
        refresh_cfg = positions['refresh']
        self.refresh_button = ModernButton(
            x=refresh_cfg['x'],
            y=refresh_cfg['y'],
            width=refresh_cfg['width'],
            height=refresh_cfg['height'],
            text=refresh_cfg['text'],
            style=refresh_cfg['style'],
            icon=self.game.refresh_icon,
            callback=self._on_refresh_click
        )
        self.button_group.add(self.refresh_button)
        self.button_rects['refresh'] = pygame.Rect(
            refresh_cfg['x'], refresh_cfg['y'],
            refresh_cfg['width'], refresh_cfg['height']
        )
        
        # === SAVE BUTTON (Classic only) ===
        if self.color_scheme == 'classic' and 'save' in positions:
            save_cfg = positions['save']
            self.save_button = ModernButton(
                x=save_cfg['x'],
                y=save_cfg['y'],
                width=save_cfg['width'],
                height=save_cfg['height'],
                text=save_cfg['text'],
                style=save_cfg['style'],
                icon=self.game.save_icon,
                callback=self._on_save_click
            )
            self.button_group.add(self.save_button)
            self.button_rects['save'] = pygame.Rect(
                save_cfg['x'], save_cfg['y'],
                save_cfg['width'], save_cfg['height']
            )
        else:
            self.save_button = None
            self.button_rects['save'] = None
        
        # === HINT BUTTON (Classic only) ===
        if self.color_scheme == 'classic' and 'hint' in positions:
            hint_cfg = positions['hint']
            self.hint_button = ModernButton(
                x=hint_cfg['x'],
                y=hint_cfg['y'],
                width=hint_cfg['width'],
                height=hint_cfg['height'],
                text=hint_cfg['text'],
                style=hint_cfg['style'],
                icon=self.game.hint_icon,
                callback=self._on_hint_click
            )
            self.button_group.add(self.hint_button)
            self.button_rects['hint'] = pygame.Rect(
                hint_cfg['x'], hint_cfg['y'],
                hint_cfg['width'], hint_cfg['height']
            )
        else:
            self.hint_button = None
            self.button_rects['hint'] = None
        
        # === PEEK BUTTON (Classic only) ===
        if self.color_scheme == 'classic' and 'peek' in positions:
            peek_cfg = positions['peek']
            self.peek_button = ModernButton(
                x=peek_cfg['x'],
                y=peek_cfg['y'],
                width=peek_cfg['width'],
                height=peek_cfg['height'],
                text=peek_cfg['text'],
                style=peek_cfg['style'],
                icon=self.game.peek_icon,
                callback=self._on_peek_click
            )
            self.button_group.add(self.peek_button)
            self.button_rects['peek'] = pygame.Rect(
                peek_cfg['x'], peek_cfg['y'],
                peek_cfg['width'], peek_cfg['height']
            )
        else:
            self.peek_button = None
            self.button_rects['peek'] = None
        
        # === SOUND BUTTON ===
        sound_cfg = positions['sound']
        sound_icon = self.game.sound_on_icon if self.game.music_enabled else self.game.sound_off_icon
        self.sound_button = ModernButton(
            x=sound_cfg['x'],
            y=sound_cfg['y'],
            width=sound_cfg['width'],
            height=sound_cfg['height'],
            text=sound_cfg['text'],
            style=sound_cfg['style'],
            icon=sound_icon,
            callback=self._on_sound_click
        )
        self.button_group.add(self.sound_button)
        self.button_rects['sound'] = pygame.Rect(
            sound_cfg['x'], sound_cfg['y'],
            sound_cfg['width'], sound_cfg['height']
        )
    
    # === CALLBACK METHODS ===
    
    def _on_exit_click(self):
        """Callback khi click Exit button"""
        print("🚪 Exit button clicked")
        # Logic exit sẽ được xử lý trong gui_user.py
    
    def _on_refresh_click(self):
        """Callback khi click Refresh button"""
        print("🔄 Refresh button clicked")
        self.game.new_game()
        self.game.draw()
    
    def _on_save_click(self):
        """Callback khi click Save button"""
        print("💾 Save button clicked")
        self.game.save_game()
    
    def _on_hint_click(self):
        """Callback khi click Hint button"""
        print("💡 Hint button clicked")
        self.game.get_hint()
        self.game.draw()
    
    def _on_peek_click(self):
        """Callback khi click Peek button"""
        print("👁️  Peek button clicked - toggling peek mode")
        self.game.toggle_peek_mode()
        self.game.draw()
    
    def _on_sound_click(self):
        """Callback khi click Sound button"""
        print("🔊 Sound button clicked")
        self.game.toggle_music()
        # Cập nhật icon trực tiếp
        sound_icon = self.game.sound_on_icon if self.game.music_enabled else self.game.sound_off_icon
        self.sound_button.icon = sound_icon
        # Force re-scale icon
        if sound_icon:
            import pygame
            icon_size = int(self.sound_button.rect.height * 0.8)
            try:
                self.sound_button.icon_scaled = pygame.transform.smoothscale(sound_icon.convert_alpha(), (icon_size, icon_size))
            except:
                self.sound_button.icon_scaled = pygame.transform.scale(sound_icon, (icon_size, icon_size))
        self.game.draw()
    
    # === PUBLIC METHODS ===
    
    def update(self, mouse_pos: tuple):
        """
        Update tất cả buttons
        
        Args:
            mouse_pos: Vị trí chuột (x, y)
        """
        self.button_group.update(mouse_pos)
    
    def draw(self, surface: pygame.Surface):
        """
        Vẽ tất cả buttons
        
        Args:
            surface: Surface để vẽ
        """
        self.button_group.draw(surface)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[ModernButton]:
        """
        Xử lý event cho buttons
        
        Args:
            event: Pygame event
            
        Returns:
            Button được click (nếu có)
        """
        return self.button_group.handle_event(event)
    
    # === BACKWARD COMPATIBILITY METHODS ===
    
    def is_click_on_exit_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Exit button"""
        return self.button_rects['exit'].collidepoint(pos) if self.button_rects['exit'] else False
    
    def is_click_on_refresh_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Refresh button"""
        return self.button_rects['refresh'].collidepoint(pos) if self.button_rects['refresh'] else False
    
    def is_click_on_save_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Save button"""
        return self.button_rects['save'].collidepoint(pos) if self.button_rects['save'] else False
    
    def is_click_on_hint_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Hint button"""
        return self.button_rects['hint'].collidepoint(pos) if self.button_rects['hint'] else False
    
    def is_click_on_peek_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Peek button"""
        return self.button_rects['peek'].collidepoint(pos) if self.button_rects['peek'] else False
    
    def is_click_on_sound_button(self, pos: tuple) -> bool:
        """Kiểm tra click vào Sound button"""
        return self.button_rects['sound'].collidepoint(pos) if self.button_rects['sound'] else False
    
    def get_button_rect(self, button_name: str) -> Optional[pygame.Rect]:
        """
        Lấy rect của button theo tên
        
        Args:
            button_name: Tên button ('exit', 'refresh', 'save', 'hint', 'sound')
            
        Returns:
            Rect của button hoặc None
        """
        return self.button_rects.get(button_name)
    
    def update_peek_button_state(self, is_active: bool):
        """Cập nhật trạng thái peek button (highlight khi active)"""
        if self.peek_button:
            # Có thể thêm visual feedback ở đây nếu cần
            pass
    
    def update_sound_icon(self):
        """Cập nhật icon của sound button theo trạng thái music"""
        if self.sound_button:
            sound_icon = self.game.sound_on_icon if self.game.music_enabled else self.game.sound_off_icon
            self.sound_button.icon = sound_icon
            self.sound_button._cache_surfaces()