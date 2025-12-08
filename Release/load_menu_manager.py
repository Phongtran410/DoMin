"""
Load Menu Manager - Quản lý giao diện Load Game
Sử dụng ModernButton system để cải thiện UX
"""

import pygame
import json
import os
from datetime import datetime
from modern_button import ModernButton, ButtonStyle, CHERNOBYL_FONT_PATH
from typing import List, Dict, Optional, Tuple
from path_helper import get_base_path, get_resource_path

def get_chernobyl_font(size):
    """Get Chernobyl font with fallback"""
    try:
        if CHERNOBYL_FONT_PATH:
            return pygame.font.Font(CHERNOBYL_FONT_PATH, size)
    except:
        pass
    return pygame.font.Font(None, size)


class SaveGameButton:
    """Button đại diện cho một saved game với delete button."""
    
    def __init__(self, save_data: Dict, index: int, x: int, y: int, width: int, height: int):
        """
        Khởi tạo SaveGameButton.
        
        Args:
            save_data: Dictionary chứa thông tin save game
            index: Index của save trong danh sách
            x, y: Vị trí button
            width, height: Kích thước button
        """
        self.save_data = save_data
        self.index = index
        
        # Main load button (chiếm 80% width)
        load_width = int(width * 0.8)
        self.load_button = ModernButton(
            x=x,
            y=y,
            width=load_width,
            height=height,
            text=self._format_save_text(),
            style=ButtonStyle.SUCCESS,
            font_size=28
        )
        
        # Delete button (chiếm 18% width, cách 2% từ load button) - Icon only style
        delete_x = x + load_width + int(width * 0.02)
        delete_width = int(width * 0.18)
        self.delete_button = ModernButton(
            x=delete_x,
            y=y,
            width=delete_width,
            height=height,
            text="",
            style=ButtonStyle.ICON,
            font_size=32
        )
        
        # Load delete icon
        self._load_delete_icon()
    
    def _format_save_text(self) -> str:
        """Format text hiển thị trên button."""
        try:
            timestamp = datetime.fromisoformat(self.save_data['timestamp'])
            time_str = timestamp.strftime('%Y-%m-%d %H:%M')
            
            rows = self.save_data.get('rows', '?')
            cols = self.save_data.get('cols', '?')
            elapsed = self.save_data.get('elapsed_time', 0)
            
            return f"Save {self.index + 1}: {rows}×{cols} | {time_str} | {elapsed}s"
        except:
            return f"Save {self.index + 1}"
    
    def _load_delete_icon(self):
        """Load delete icon."""
        try:
            icon_dir = get_resource_path('icon')
            delete_path = os.path.join(icon_dir, 'delete.png')
            if os.path.exists(delete_path):
                icon = pygame.image.load(delete_path)
                self.delete_button.icon = icon
                # Re-cache surfaces after setting icon
                self.delete_button._cache_surfaces()
        except Exception as e:
            print(f"⚠️  Could not load delete icon: {e}")
    
    def update(self, mouse_pos: Tuple[int, int]) -> None:
        """Update button states."""
        self.load_button.update(mouse_pos)
        self.delete_button.update(mouse_pos)
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw both buttons."""
        self.load_button.draw(surface)
        self.delete_button.draw(surface)
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> Optional[str]:
        """
        Xử lý click event.
        
        Returns:
            'load' nếu click vào load button
            'delete' nếu click vào delete button
            None nếu không click vào button nào
        """
        # Check collision with rects instead of using is_clicked
        if self.delete_button.rect.collidepoint(mouse_pos):
            return 'delete'
        elif self.load_button.rect.collidepoint(mouse_pos):
            return 'load'
        return None


class LoadMenuManager:
    """Quản lý giao diện Load Game với ModernButton system."""
    
    def __init__(self, screen_width: int, screen_height: int):
        """
        Khởi tạo LoadMenuManager.
        
        Args:
            screen_width: Chiều rộng màn hình
            screen_height: Chiều cao màn hình
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Scroll state
        self.scroll_offset = 0
        self.max_scroll = 0
        
        # Layout constants
        self.CONTENT_PADDING = 50  # Tăng padding để fit trong wooden board
        self.ITEM_HEIGHT = 70
        self.ITEM_SPACING = 10
        self.SCROLLBAR_WIDTH = 15
        
        # Calculate content area (fit inside wooden board)
        self.content_x = self.CONTENT_PADDING + 50  # Offset thêm cho wooden board
        self.content_y = 120
        self.content_width = screen_width - (self.CONTENT_PADDING * 2) - self.SCROLLBAR_WIDTH - 100
        self.content_height = 430  # Fixed height để fit trong wooden board
        
        # Save buttons
        self.save_buttons: List[SaveGameButton] = []
        
        # Back button
        back_width = 200
        back_height = 50
        self.back_button = ModernButton(
            x=(screen_width - back_width) // 2,
            y=screen_height - 70,
            width=back_width,
            height=back_height,
            text="← BACK",
            style=ButtonStyle.SECONDARY,
            font_size=28
        )
        
        # Load saved games
        self.saved_games = self._load_saved_games()
        self._create_save_buttons()
    
    def _load_saved_games(self) -> List[Dict]:
        """Load danh sách saved games từ file."""
        try:
            saves_file = get_resource_path(os.path.join('saves', 'saves.json'))
            with open(saves_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_games_to_file(self) -> bool:
        """
        Lưu danh sách saved games vào file.
        
        Returns:
            True nếu thành công, False nếu thất bại
        """
        try:
            saves_file = get_resource_path(os.path.join('saves', 'saves.json'))
            with open(saves_file, 'w') as f:
                json.dump(self.saved_games, f, indent=2)
            return True
        except IOError as e:
            print(f"❌ Error saving games: {e}")
            return False
    
    def _create_save_buttons(self) -> None:
        """Tạo buttons cho mỗi saved game."""
        self.save_buttons.clear()
        
        for i, save_data in enumerate(self.saved_games):
            y_pos = i * (self.ITEM_HEIGHT + self.ITEM_SPACING)
            
            button = SaveGameButton(
                save_data=save_data,
                index=i,
                x=0,  # Relative to content surface
                y=y_pos,
                width=self.content_width,
                height=self.ITEM_HEIGHT
            )
            self.save_buttons.append(button)
        
        # Update max scroll
        total_height = len(self.save_buttons) * (self.ITEM_HEIGHT + self.ITEM_SPACING)
        self.max_scroll = max(0, total_height - self.content_height)
    
    def update(self, mouse_pos: Tuple[int, int]) -> None:
        """
        Update tất cả buttons.
        
        Args:
            mouse_pos: Vị trí chuột hiện tại
        """
        # Update back button
        self.back_button.update(mouse_pos)
        
        # Update save buttons (adjust for scroll)
        for button in self.save_buttons:
            # Calculate screen position
            screen_y = self.content_y + button.load_button.rect.y - self.scroll_offset
            
            # Only update if visible
            if -self.ITEM_HEIGHT <= screen_y <= self.content_y + self.content_height:
                # Adjust mouse position for scroll
                adjusted_mouse = (
                    mouse_pos[0] - self.content_x,
                    mouse_pos[1] - self.content_y + self.scroll_offset
                )
                button.update(adjusted_mouse)
    
    def draw(self, surface: pygame.Surface) -> None:
        """
        Vẽ load menu.
        
        Args:
            surface: Surface để vẽ
        """
        # Create content surface for scrolling
        total_height = len(self.save_buttons) * (self.ITEM_HEIGHT + self.ITEM_SPACING) + 20
        content_surface = pygame.Surface((self.content_width, total_height), pygame.SRCALPHA)
        content_surface.fill((0, 0, 0, 0))
        
        # Draw save buttons on content surface
        for button in self.save_buttons:
            button.draw(content_surface)
        
        # Set clipping area
        clip_rect = pygame.Rect(
            self.content_x,
            self.content_y,
            self.content_width,
            self.content_height
        )
        surface.set_clip(clip_rect)
        
        # Blit content surface with scroll offset
        surface.blit(content_surface, (self.content_x, self.content_y - self.scroll_offset))
        
        # Remove clipping
        surface.set_clip(None)
        
        # Draw scrollbar if needed
        if self.max_scroll > 0:
            self._draw_scrollbar(surface)
        
        # Draw back button
        self.back_button.draw(surface)
        
        # Draw hints
        self._draw_hints(surface)
    
    def _draw_scrollbar(self, surface: pygame.Surface) -> None:
        """Vẽ scrollbar."""
        scrollbar_x = self.content_x + self.content_width + 10
        scrollbar_y = self.content_y
        scrollbar_height = self.content_height
        
        # Track
        track_rect = pygame.Rect(
            scrollbar_x,
            scrollbar_y,
            self.SCROLLBAR_WIDTH,
            scrollbar_height
        )
        pygame.draw.rect(surface, (60, 60, 60), track_rect, border_radius=7)
        
        # Handle
        total_height = len(self.save_buttons) * (self.ITEM_HEIGHT + self.ITEM_SPACING) + 20
        handle_height = max(30, int(scrollbar_height * (self.content_height / total_height)))
        handle_y = scrollbar_y + int((self.scroll_offset / self.max_scroll) * (scrollbar_height - handle_height))
        
        handle_rect = pygame.Rect(
            scrollbar_x + 2,
            handle_y,
            self.SCROLLBAR_WIDTH - 4,
            handle_height
        )
        pygame.draw.rect(surface, (150, 150, 150), handle_rect, border_radius=6)
    
    def _draw_hints(self, surface: pygame.Surface) -> None:
        """Vẽ hints cho người dùng."""
        font = get_chernobyl_font(24)
        
        hints = [
            "Click save to LOAD  •  Click 🗑️ to DELETE",
            "Use ↑↓ or Mouse Wheel to scroll"
        ]
        
        y_pos = self.content_y + self.content_height + 10
        for hint in hints:
            text = font.render(hint, True, (200, 150, 50))
            text_rect = text.get_rect(center=(self.screen_width // 2, y_pos))
            surface.blit(text, text_rect)
            y_pos += 25
    
    def handle_scroll(self, amount: int) -> None:
        """
        Xử lý scroll event.
        
        Args:
            amount: Số lượng scroll (âm = lên, dương = xuống)
        """
        self.scroll_offset += amount
        self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset))
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> Optional[Tuple[str, int]]:
        """
        Xử lý click event.
        
        Args:
            mouse_pos: Vị trí chuột
            
        Returns:
            ('back', None) nếu click back button
            ('load', index) nếu click load button
            ('delete', index) nếu click delete button
            None nếu không click vào button nào
        """
        # Check back button using rect collision
        if self.back_button.rect.collidepoint(mouse_pos):
            return ('back', None)
        
        # Check if click is within content area
        if not (self.content_x <= mouse_pos[0] <= self.content_x + self.content_width and
                self.content_y <= mouse_pos[1] <= self.content_y + self.content_height):
            return None
        
        # Check save buttons
        for i, button in enumerate(self.save_buttons):
            # Calculate screen position
            screen_y = self.content_y + button.load_button.rect.y - self.scroll_offset
            
            # Only check if visible
            if -self.ITEM_HEIGHT <= screen_y <= self.content_y + self.content_height:
                # Adjust mouse position for scroll
                adjusted_mouse = (
                    mouse_pos[0] - self.content_x,
                    mouse_pos[1] - self.content_y + self.scroll_offset
                )
                
                action = button.handle_click(adjusted_mouse)
                if action == 'load':
                    return ('load', i)
                elif action == 'delete':
                    return ('delete', i)
        
        return None
    
    def delete_save(self, index: int) -> bool:
        """
        Xóa một saved game.
        
        Args:
            index: Index của save cần xóa
            
        Returns:
            True nếu xóa thành công, False nếu thất bại
        """
        if 0 <= index < len(self.saved_games):
            print(f"🗑️  Deleting save {index + 1}...")
            self.saved_games.pop(index)
            
            if self._save_games_to_file():
                self._create_save_buttons()
                
                # Adjust scroll if needed
                self.scroll_offset = min(self.scroll_offset, self.max_scroll)
                
                print(f"✅ Save {index + 1} deleted successfully")
                return True
            else:
                print(f"❌ Failed to delete save {index + 1}")
                return False
        
        return False
    
    def get_save_data(self, index: int) -> Optional[Dict]:
        """
        Lấy dữ liệu của một saved game.
        
        Args:
            index: Index của save
            
        Returns:
            Dictionary chứa thông tin save hoặc None nếu không tồn tại
        """
        if 0 <= index < len(self.saved_games):
            return self.saved_games[index]
        return None
    
    def has_saves(self) -> bool:
        """Kiểm tra có saved games hay không."""
        return len(self.saved_games) > 0