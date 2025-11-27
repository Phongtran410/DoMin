"""
🎨 Modern Button System for Pygame
Hệ thống button hiện đại với hiệu ứng mượt mà, responsive và dễ tái sử dụng

Features:
- Gradient backgrounds
- Smooth hover/press animations
- Box shadow và glow effects
- Icon support
- Responsive sizing
- Accessibility (focus states)
- High performance (optimized rendering)
"""

import pygame
import math
import os
from typing import Tuple, Optional, Callable
from enum import Enum

# Global font path for Chernobyl font
CHERNOBYL_FONT_PATH = None

def _init_chernobyl_font():
    """Initialize Chernobyl font path"""
    global CHERNOBYL_FONT_PATH
    if CHERNOBYL_FONT_PATH is None:
        try:
            font_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Font')
            font_path = os.path.join(font_dir, 'Chernobyl.otf')
            if os.path.exists(font_path):
                CHERNOBYL_FONT_PATH = font_path
        except:
            pass

# Initialize on module load
_init_chernobyl_font()


class ButtonStyle(Enum):
    """Các style button có sẵn"""
    PRIMARY = "primary"      # Xanh dương - hành động chính
    SUCCESS = "success"      # Xanh lá - thành công
    DANGER = "danger"        # Đỏ - nguy hiểm/xóa
    WARNING = "warning"      # Cam/vàng - cảnh báo
    INFO = "info"           # Xanh nhạt - thông tin
    SECONDARY = "secondary"  # Xám - hành động phụ
    CUSTOM = "custom"       # Tùy chỉnh màu
    ICON = "icon"           # Chỉ hiển thị icon, không có nền


class ModernButton:
    """
    Button hiện đại với đầy đủ hiệu ứng
    
    Example:
        # Tạo button đơn giản
        btn = ModernButton(x=100, y=100, width=200, height=50, 
                          text="PLAY", style=ButtonStyle.PRIMARY)
        
        # Tạo button với icon
        icon = pygame.image.load("icon.png")
        btn = ModernButton(x=100, y=100, width=200, height=50,
                          text="SAVE", icon=icon, style=ButtonStyle.SUCCESS)
        
        # Vẽ và kiểm tra click
        btn.draw(screen)
        if btn.is_clicked(event):
            print("Button clicked!")
    """
    
    # Color schemes cho từng style
    STYLE_COLORS = {
        ButtonStyle.PRIMARY: {
            'base': (52, 152, 219),      # Xanh dương
            'hover': (41, 128, 185),
            'pressed': (33, 97, 140),
            'shadow': (26, 82, 118),
            'text': (255, 255, 255)
        },
        ButtonStyle.SUCCESS: {
            'base': (46, 204, 113),      # Xanh lá
            'hover': (39, 174, 96),
            'pressed': (30, 130, 76),
            'shadow': (25, 111, 61),
            'text': (255, 255, 255)
        },
        ButtonStyle.DANGER: {
            'base': (231, 76, 60),       # Đỏ
            'hover': (192, 57, 43),
            'pressed': (153, 45, 34),
            'shadow': (120, 40, 31),
            'text': (255, 255, 255)
        },
        ButtonStyle.WARNING: {
            'base': (241, 196, 15),      # Vàng
            'hover': (243, 156, 18),
            'pressed': (211, 84, 0),
            'shadow': (175, 96, 26),
            'text': (255, 255, 255)
        },
        ButtonStyle.INFO: {
            'base': (52, 172, 224),      # Xanh nhạt
            'hover': (41, 128, 185),
            'pressed': (33, 97, 140),
            'shadow': (26, 82, 118),
            'text': (255, 255, 255)
        },
        ButtonStyle.SECONDARY: {
            'base': (149, 165, 166),     # Xám
            'hover': (127, 140, 141),
            'pressed': (93, 109, 126),
            'shadow': (52, 73, 94),
            'text': (255, 255, 255)
        }
    }
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 text: str = "", style: ButtonStyle = ButtonStyle.PRIMARY,
                 icon: Optional[pygame.Surface] = None,
                 font_size: int = None,
                 border_radius: int = 10,
                 custom_colors: dict = None,
                 enabled: bool = True,
                 callback: Optional[Callable] = None):
        """
        Khởi tạo button
        
        Args:
            x, y: Vị trí button
            width, height: Kích thước button
            text: Text hiển thị
            style: Style button (ButtonStyle enum)
            icon: Icon surface (optional)
            font_size: Kích thước font (auto nếu None)
            border_radius: Bo góc
            custom_colors: Dict màu tùy chỉnh (cho CUSTOM style)
            enabled: Button có enabled không
            callback: Hàm callback khi click
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.style = style
        self.icon = icon
        self.border_radius = border_radius
        self.enabled = enabled
        self.callback = callback
        
        # Auto font size nếu không chỉ định
        self.font_size = font_size or max(14, int(height * 0.4))
        
        # Load Chernobyl font
        try:
            if CHERNOBYL_FONT_PATH:
                self.font = pygame.font.Font(CHERNOBYL_FONT_PATH, self.font_size)
            else:
                self.font = pygame.font.Font(None, self.font_size)
        except:
            self.font = pygame.font.Font(None, self.font_size)
        
        # Colors
        if custom_colors and style == ButtonStyle.CUSTOM:
            self.colors = custom_colors
        else:
            self.colors = self.STYLE_COLORS.get(style, self.STYLE_COLORS[ButtonStyle.PRIMARY])
        
        # Animation states
        self.hover = False
        self.pressed = False
        self.focus = False
        
        # Animation values (smooth transitions)
        self.hover_progress = 0.0  # 0.0 to 1.0
        self.press_progress = 0.0  # 0.0 to 1.0
        self.glow_progress = 0.0   # 0.0 to 1.0
        
        # Animation speeds
        self.hover_speed = 0.15
        self.press_speed = 0.3
        self.glow_speed = 0.1
        
        # Pre-render surfaces (optimization)
        self._cache_surfaces()
    
    def _cache_surfaces(self):
        """Pre-render surfaces để tối ưu performance"""
        # Text surface (not needed for ICON style)
        if self.text and self.style != ButtonStyle.ICON:
            self.text_surface = self.font.render(self.text, True, self.colors['text'])
            self.text_rect = self.text_surface.get_rect()
        else:
            self.text_surface = None
            self.text_rect = None
        
        # Icon surface (scale nếu cần)
        if self.icon:
            # ICON style: icon lớn hơn (80% height) vì không có nền
            if self.style == ButtonStyle.ICON:
                icon_size = int(self.rect.height * 0.8)
            else:
                icon_size = int(self.rect.height * 0.5)
            
            try:
                self.icon_scaled = self.icon.convert_alpha()
                self.icon_scaled = pygame.transform.smoothscale(self.icon_scaled, (icon_size, icon_size))
            except (ValueError, pygame.error) as e:
                print(f"⚠️  Icon smoothscale failed, using regular scale: {e}")
                try:
                    self.icon_scaled = pygame.transform.scale(self.icon, (icon_size, icon_size))
                except:
                    self.icon_scaled = self.icon
        else:
            self.icon_scaled = None
    
    def update(self, mouse_pos: Tuple[int, int], dt: float = 0.016):
        """
        Update animation states
        
        Args:
            mouse_pos: Vị trí chuột (x, y)
            dt: Delta time (seconds) - default 60fps
        """
        if not self.enabled:
            self.hover = False
            self.pressed = False
            self.hover_progress = max(0, self.hover_progress - self.hover_speed)
            self.press_progress = max(0, self.press_progress - self.press_speed)
            return
        
        # Check hover
        was_hover = self.hover
        self.hover = self.rect.collidepoint(mouse_pos)
        
        # Smooth hover transition
        if self.hover:
            self.hover_progress = min(1.0, self.hover_progress + self.hover_speed)
            # Glow effect khi hover
            self.glow_progress = min(1.0, self.glow_progress + self.glow_speed)
        else:
            self.hover_progress = max(0.0, self.hover_progress - self.hover_speed)
            self.glow_progress = max(0.0, self.glow_progress - self.glow_speed)
        
        # Smooth press transition
        if self.pressed:
            self.press_progress = min(1.0, self.press_progress + self.press_speed)
        else:
            self.press_progress = max(0.0, self.press_progress - self.press_speed)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Xử lý event
        
        Args:
            event: Pygame event
            
        Returns:
            True nếu button được click
        """
        if not self.enabled:
            return False
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hover:
                self.pressed = True
                return False
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.hover:
                self.pressed = False
                if self.callback:
                    self.callback()
                return True
            self.pressed = False
        
        return False
    
    def is_clicked(self, event: pygame.event.Event) -> bool:
        """
        Kiểm tra button có được click không (helper method)
        
        Args:
            event: Pygame event
            
        Returns:
            True nếu button được click
        """
        return self.handle_event(event)
    
    def draw(self, surface: pygame.Surface):
        """
        Vẽ button lên surface
        
        Args:
            surface: Pygame surface để vẽ
        """
        # === ICON STYLE: Chỉ vẽ icon, không có nền ===
        if self.style == ButtonStyle.ICON:
            self._draw_icon_only(surface)
            return
        
        # Tính toán màu hiện tại (interpolate)
        if not self.enabled:
            # Disabled state - màu xám nhạt
            current_color = (180, 180, 180)
            shadow_color = (120, 120, 120)
        else:
            base_color = self.colors['base']
            hover_color = self.colors['hover']
            pressed_color = self.colors['pressed']
            
            # Interpolate màu dựa trên animation progress
            if self.press_progress > 0:
                # Pressed state
                current_color = self._lerp_color(hover_color, pressed_color, self.press_progress)
            else:
                # Normal to hover
                current_color = self._lerp_color(base_color, hover_color, self.hover_progress)
            
            shadow_color = self.colors['shadow']
        
        # Tính offset cho pressed effect
        press_offset = int(3 * self.press_progress)
        
        # Draw shadow (box-shadow effect)
        if self.press_progress < 0.5:  # Shadow nhỏ dần khi nhấn
            shadow_alpha = int(100 * (1 - self.press_progress * 2))
            shadow_rect = self.rect.copy()
            shadow_rect.y += 4 - press_offset
            self._draw_rounded_rect(surface, shadow_color, shadow_rect, 
                                   self.border_radius, alpha=shadow_alpha)
        
        # Draw glow effect (khi hover)
        if self.glow_progress > 0 and self.enabled:
            glow_alpha = int(50 * self.glow_progress)
            glow_rect = self.rect.inflate(8, 8)
            glow_rect.y += press_offset
            self._draw_rounded_rect(surface, (255, 255, 255), glow_rect,
                                   self.border_radius + 4, alpha=glow_alpha)
        
        # Draw main button với gradient
        button_rect = self.rect.copy()
        button_rect.y += press_offset
        self._draw_gradient_button(surface, current_color, button_rect)
        
        # Draw highlight (3D effect phía trên)
        if self.press_progress < 0.8:
            highlight_alpha = int(40 * (1 - self.press_progress))
            highlight_rect = pygame.Rect(
                button_rect.x + 4,
                button_rect.y + 4,
                button_rect.width - 8,
                button_rect.height // 3
            )
            self._draw_rounded_rect(surface, (255, 255, 255), highlight_rect,
                                   self.border_radius - 2, alpha=highlight_alpha)
        
        # Draw border
        border_color = (255, 255, 255) if self.focus else current_color
        border_alpha = 255 if self.focus else 100
        pygame.draw.rect(surface, (*border_color[:3], border_alpha), button_rect,
                        width=2, border_radius=self.border_radius)
        
        # Draw content (icon + text)
        self._draw_content(surface, button_rect)
        
        # Draw disabled overlay
        if not self.enabled:
            overlay = pygame.Surface(button_rect.size, pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 100))
            surface.blit(overlay, button_rect.topleft)
    
    def _draw_icon_only(self, surface: pygame.Surface):
        """Vẽ button như ô trên board với 3D border (ICON style)"""
        if not self.icon_scaled:
            return
        
        x, y = self.rect.x, self.rect.y
        width, height = self.rect.width, self.rect.height
        
        # Background color (same as unrevealed cell)
        CELL_BG = (221, 221, 221)
        CELL_BG_HOVER = (235, 235, 235)
        CELL_BG_PRESSED = (204, 204, 204)
        
        # Choose background based on state
        if self.press_progress > 0.5:
            bg_color = CELL_BG_PRESSED
        elif self.hover_progress > 0:
            bg_color = self._lerp_color(CELL_BG, CELL_BG_HOVER, self.hover_progress)
        else:
            bg_color = CELL_BG
        
        # Draw cell background
        pygame.draw.rect(surface, bg_color, self.rect)
        
        # 3D border colors
        highlight_color = (255, 255, 255)
        light_color = (223, 223, 223)
        shadow_color = (64, 64, 64)
        dark_color = (128, 128, 128)
        
        if self.press_progress < 0.5:
            # RAISED effect
            pygame.draw.line(surface, highlight_color, (x, y), (x + width - 1, y), 2)
            pygame.draw.line(surface, highlight_color, (x, y + 2), (x + width - 3, y + 2), 1)
            pygame.draw.line(surface, light_color, (x + 1, y + 3), (x + width - 4, y + 3), 1)
            pygame.draw.line(surface, highlight_color, (x, y), (x, y + height - 1), 2)
            pygame.draw.line(surface, highlight_color, (x + 2, y), (x + 2, y + height - 3), 1)
            pygame.draw.line(surface, light_color, (x + 3, y + 1), (x + 3, y + height - 4), 1)
            pygame.draw.line(surface, shadow_color, (x, y + height - 1), (x + width, y + height - 1), 2)
            pygame.draw.line(surface, dark_color, (x + 2, y + height - 3), (x + width - 2, y + height - 3), 1)
            pygame.draw.line(surface, shadow_color, (x + width - 1, y), (x + width - 1, y + height), 2)
            pygame.draw.line(surface, dark_color, (x + width - 3, y + 2), (x + width - 3, y + height - 2), 1)
        else:
            # INSET effect (pressed)
            pygame.draw.line(surface, shadow_color, (x, y), (x + width - 1, y), 2)
            pygame.draw.line(surface, shadow_color, (x, y), (x, y + height - 1), 2)
            pygame.draw.line(surface, light_color, (x, y + height - 1), (x + width, y + height - 1), 1)
            pygame.draw.line(surface, light_color, (x + width - 1, y), (x + width - 1, y + height), 1)
        
        # Draw icon centered
        icon_x = self.rect.centerx - self.icon_scaled.get_width() // 2
        icon_y = self.rect.centery - self.icon_scaled.get_height() // 2
        
        if self.press_progress > 0.5:
            icon_x += 1
            icon_y += 1
        
        if self.hover_progress > 0 and self.enabled and self.press_progress < 0.5:
            scale_factor = 1.0 + (0.08 * self.hover_progress)
            new_size = (int(self.icon_scaled.get_width() * scale_factor),
                       int(self.icon_scaled.get_height() * scale_factor))
            scaled_icon = pygame.transform.smoothscale(self.icon_scaled, new_size)
            icon_x = self.rect.centerx - scaled_icon.get_width() // 2
            icon_y = self.rect.centery - scaled_icon.get_height() // 2
            surface.blit(scaled_icon, (icon_x, icon_y))
        elif not self.enabled:
            disabled_icon = self.icon_scaled.copy()
            disabled_icon.set_alpha(100)
            surface.blit(disabled_icon, (icon_x, icon_y))
        else:
            surface.blit(self.icon_scaled, (icon_x, icon_y))
    
    def _draw_gradient_button(self, surface: pygame.Surface, color: Tuple[int, int, int],
                              rect: pygame.Rect):
        """Vẽ button với gradient"""
        gradient_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        for y_pos in range(rect.height):
            ratio = y_pos / rect.height
            r = min(255, int(color[0] * (1 + 0.1 * (1 - ratio))))
            g = min(255, int(color[1] * (1 + 0.1 * (1 - ratio))))
            b = min(255, int(color[2] * (1 + 0.1 * (1 - ratio))))
            pygame.draw.line(gradient_surf, (r, g, b), (0, y_pos), (rect.width, y_pos))
        temp_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(temp_surf, (255, 255, 255, 255), temp_surf.get_rect(),
                        border_radius=self.border_radius)
        gradient_surf.blit(temp_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(gradient_surf, rect.topleft)
    
    def _draw_rounded_rect(self, surface: pygame.Surface, color: Tuple[int, int, int],
                          rect: pygame.Rect, radius: int, alpha: int = 255):
        """Vẽ hình chữ nhật bo góc với alpha"""
        if alpha < 255:
            temp_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(temp_surf, (*color, alpha), temp_surf.get_rect(),
                           border_radius=radius)
            surface.blit(temp_surf, rect.topleft)
        else:
            pygame.draw.rect(surface, color, rect, border_radius=radius)
    
    def _draw_content(self, surface: pygame.Surface, rect: pygame.Rect):
        """Vẽ nội dung button (icon + text)"""
        if not self.icon_scaled and not self.text_surface:
            return
        
        # Tính toán layout
        padding = 10
        total_width = 0
        
        if self.icon_scaled:
            total_width += self.icon_scaled.get_width()
        
        if self.text_surface:
            if self.icon_scaled:
                total_width += padding  # Space giữa icon và text
            total_width += self.text_surface.get_width()
        
        # Start x để center content
        start_x = rect.centerx - total_width // 2
        
        # Draw icon
        if self.icon_scaled:
            icon_rect = self.icon_scaled.get_rect()
            icon_rect.midleft = (start_x, rect.centery)
            surface.blit(self.icon_scaled, icon_rect)
            start_x += self.icon_scaled.get_width() + padding
        
        # Draw text
        if self.text_surface:
            text_rect = self.text_surface.get_rect()
            text_rect.midleft = (start_x, rect.centery)
            
            # Text shadow cho depth
            if self.enabled:
                shadow_surf = self.font.render(self.text, True, (0, 0, 0))
                shadow_rect = text_rect.copy()
                shadow_rect.y += 1
                surface.blit(shadow_surf, shadow_rect)
            
            surface.blit(self.text_surface, text_rect)
    
    def _lerp_color(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int],
                    t: float) -> Tuple[int, int, int]:
        """Linear interpolation giữa 2 màu"""
        r = int(color1[0] + (color2[0] - color1[0]) * t)
        g = int(color1[1] + (color2[1] - color1[1]) * t)
        b = int(color1[2] + (color2[2] - color1[2]) * t)
        return (r, g, b)
    
    def set_text(self, text: str):
        """Thay đổi text button"""
        self.text = text
        self._cache_surfaces()
    
    def set_enabled(self, enabled: bool):
        """Enable/disable button"""
        self.enabled = enabled
    
    def set_position(self, x: int, y: int):
        """Thay đổi vị trí button"""
        self.rect.x = x
        self.rect.y = y
    
    def set_size(self, width: int, height: int):
        """Thay đổi kích thước button"""
        self.rect.width = width
        self.rect.height = height
        self._cache_surfaces()


class ButtonGroup:
    """
    Quản lý nhóm buttons (để dễ dàng update và draw nhiều buttons)
    
    Example:
        group = ButtonGroup()
        group.add(btn1)
        group.add(btn2)
        
        # Update tất cả
        group.update(mouse_pos)
        
        # Draw tất cả
        group.draw(screen)
        
        # Handle events
        clicked_button = group.handle_event(event)
    """
    
    def __init__(self):
        self.buttons = []
    
    def add(self, button: ModernButton):
        """Thêm button vào group"""
        self.buttons.append(button)
    
    def remove(self, button: ModernButton):
        """Xóa button khỏi group"""
        if button in self.buttons:
            self.buttons.remove(button)
    
    def update(self, mouse_pos: Tuple[int, int], dt: float = 0.016):
        """Update tất cả buttons"""
        for button in self.buttons:
            button.update(mouse_pos, dt)
    
    def draw(self, surface: pygame.Surface):
        """Vẽ tất cả buttons"""
        for button in self.buttons:
            button.draw(surface)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[ModernButton]:
        """
        Xử lý event cho tất cả buttons
        
        Returns:
            Button được click (nếu có)
        """
        for button in self.buttons:
            if button.handle_event(event):
                return button
        return None
    
    def clear(self):
        """Xóa tất cả buttons"""
        self.buttons.clear()


# ============================================================================
# DEMO / TEST CODE
# ============================================================================

def demo():
    """Demo các button styles"""
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Modern Button Demo")
    clock = pygame.time.Clock()
    
    # Tạo buttons với các styles khác nhau
    buttons = ButtonGroup()
    
    y = 50
    spacing = 70
    
    # Primary button
    btn1 = ModernButton(250, y, 300, 50, "PRIMARY BUTTON", ButtonStyle.PRIMARY)
    buttons.add(btn1)
    y += spacing
    
    # Success button
    btn2 = ModernButton(250, y, 300, 50, "SUCCESS BUTTON", ButtonStyle.SUCCESS)
    buttons.add(btn2)
    y += spacing
    
    # Danger button
    btn3 = ModernButton(250, y, 300, 50, "DANGER BUTTON", ButtonStyle.DANGER)
    buttons.add(btn3)
    y += spacing
    
    # Warning button
    btn4 = ModernButton(250, y, 300, 50, "WARNING BUTTON", ButtonStyle.WARNING)
    buttons.add(btn4)
    y += spacing
    
    # Info button
    btn5 = ModernButton(250, y, 300, 50, "INFO BUTTON", ButtonStyle.INFO)
    buttons.add(btn5)
    y += spacing
    
    # Secondary button
    btn6 = ModernButton(250, y, 300, 50, "SECONDARY BUTTON", ButtonStyle.SECONDARY)
    buttons.add(btn6)
    y += spacing
    
    # Disabled button
    btn7 = ModernButton(250, y, 300, 50, "DISABLED BUTTON", ButtonStyle.PRIMARY, enabled=False)
    buttons.add(btn7)
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # Delta time in seconds
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Handle button clicks
            clicked = buttons.handle_event(event)
            if clicked:
                print(f"Clicked: {clicked.text}")
        
        # Update
        buttons.update(mouse_pos, dt)
        
        # Draw
        screen.fill((30, 30, 40))
        
        # Title
        font = pygame.font.Font(None, 48)
        title = font.render("Modern Button Demo", True, (255, 255, 255))
        screen.blit(title, (800//2 - title.get_width()//2, 10))
        
        buttons.draw(screen)
        
        pygame.display.flip()
    
    pygame.quit()


if __name__ == "__main__":
    demo()