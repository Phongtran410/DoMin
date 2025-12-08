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
import time
from typing import Tuple, Optional, Callable, List
from dataclasses import dataclass
from enum import Enum
from path_helper import get_base_path, get_resource_path

# =============================================================================
# EASING FUNCTIONS - Cho animation mượt mà tự nhiên
# =============================================================================
class Easing:
    """Các hàm easing cho animation"""
    
    @staticmethod
    def linear(t: float) -> float:
        return t
    
    @staticmethod
    def ease_out_cubic(t: float) -> float:
        """Chậm dần - cảm giác tự nhiên"""
        return 1 - pow(1 - t, 3)
    
    @staticmethod
    def ease_out_quad(t: float) -> float:
        """Chậm dần nhẹ hơn"""
        return 1 - (1 - t) * (1 - t)
    
    @staticmethod
    def ease_out_back(t: float) -> float:
        """Overshoot rồi settle - hiệu ứng spring"""
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)
    
    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Bounce elastic - rất springy"""
        if t == 0 or t == 1:
            return t
        c4 = (2 * math.pi) / 3
        return pow(2, -10 * t) * math.sin((t * 10 - 0.75) * c4) + 1
    
    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """Smooth cả 2 đầu"""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2


# =============================================================================
# RIPPLE EFFECT - Material Design style
# =============================================================================
@dataclass
class Ripple:
    """Hiệu ứng ripple khi click"""
    x: float  # Tâm ripple
    y: float
    start_time: float
    duration: float = 0.4
    max_radius: float = 100
    color: Tuple[int, int, int] = (255, 255, 255)
    
    def get_progress(self) -> float:
        """Trả về progress 0.0 - 1.0, hoặc -1 nếu đã xong"""
        elapsed = time.time() - self.start_time
        if elapsed >= self.duration:
            return -1
        return elapsed / self.duration
    
    def draw(self, surface: pygame.Surface, clip_rect: pygame.Rect):
        """Vẽ ripple với clipping"""
        progress = self.get_progress()
        if progress < 0:
            return
        
        # Eased progress cho smooth animation
        eased = Easing.ease_out_cubic(progress)
        
        # Radius tăng dần
        radius = int(self.max_radius * eased)
        
        # Alpha giảm dần
        alpha = int(120 * (1 - eased))
        
        if radius > 0 and alpha > 0:
            # Tạo surface với clipping
            ripple_surf = pygame.Surface((clip_rect.width, clip_rect.height), pygame.SRCALPHA)
            
            # Vẽ circle tại vị trí relative to clip_rect
            rel_x = int(self.x - clip_rect.x)
            rel_y = int(self.y - clip_rect.y)
            
            pygame.draw.circle(ripple_surf, (*self.color, alpha), (rel_x, rel_y), radius)
            
            surface.blit(ripple_surf, clip_rect.topleft)


# Global font path for Chernobyl font
CHERNOBYL_FONT_PATH = None

def _init_chernobyl_font():
    """Initialize Chernobyl font path"""
    global CHERNOBYL_FONT_PATH
    if CHERNOBYL_FONT_PATH is None:
        try:
            font_path = get_resource_path(os.path.join('Font', 'Chernobyl.otf'))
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
    # === 3D PUSHABLE STYLES ===
    PUSHABLE_RED = "pushable_red"        # Đỏ - Exit
    PUSHABLE_GREEN = "pushable_green"    # Xanh lá - Refresh/New
    PUSHABLE_BLUE = "pushable_blue"      # Xanh dương - Save
    PUSHABLE_YELLOW = "pushable_yellow"  # Vàng - Hint
    PUSHABLE_ORANGE = "pushable_orange"  # Cam - Peek
    PUSHABLE_PURPLE = "pushable_purple"  # Tím - Sound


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
        },
        # === 3D PUSHABLE COLOR SCHEMES ===
        ButtonStyle.PUSHABLE_RED: {
            'face': (252, 69, 69),        # Màu mặt nút
            'face_hover': (255, 100, 100),
            'edge': (163, 33, 33),         # Màu cạnh 3D (tối hơn)
            'edge_dark': (120, 20, 20),    # Cạnh tối nhất
            'highlight': (255, 150, 150),  # Highlight phía trên
            'text': (255, 255, 255)
        },
        ButtonStyle.PUSHABLE_GREEN: {
            'face': (64, 199, 129),
            'face_hover': (90, 220, 150),
            'edge': (35, 140, 85),
            'edge_dark': (20, 100, 60),
            'highlight': (130, 230, 180),
            'text': (255, 255, 255)
        },
        ButtonStyle.PUSHABLE_BLUE: {
            'face': (70, 150, 230),
            'face_hover': (100, 175, 245),
            'edge': (40, 100, 170),
            'edge_dark': (25, 70, 130),
            'highlight': (140, 200, 255),
            'text': (255, 255, 255)
        },
        ButtonStyle.PUSHABLE_YELLOW: {
            'face': (255, 200, 50),
            'face_hover': (255, 215, 90),
            'edge': (200, 150, 20),
            'edge_dark': (160, 120, 10),
            'highlight': (255, 235, 150),
            'text': (80, 60, 20)  # Text tối cho nền sáng
        },
        ButtonStyle.PUSHABLE_ORANGE: {
            'face': (255, 140, 50),
            'face_hover': (255, 165, 80),
            'edge': (200, 100, 20),
            'edge_dark': (160, 70, 10),
            'highlight': (255, 200, 120),
            'text': (255, 255, 255)
        },
        ButtonStyle.PUSHABLE_PURPLE: {
            'face': (160, 100, 200),
            'face_hover': (180, 130, 220),
            'edge': (110, 60, 150),
            'edge_dark': (80, 40, 110),
            'highlight': (200, 160, 235),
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
        self.scale_progress = 0.0  # For hover scale effect
        self.spring_progress = 0.0  # For release spring effect
        self.spring_active = False
        self.spring_start_time = 0.0
        
        # Animation speeds
        self.hover_speed = 0.12
        self.press_speed = 0.25
        self.glow_speed = 0.08
        self.scale_speed = 0.1
        
        # Ripple effects
        self.ripples: List[Ripple] = []
        
        # Spring settings
        self.spring_duration = 0.3
        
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
        
        # Scale effect (hover zoom)
        if self.hover and not self.pressed:
            self.scale_progress = min(1.0, self.scale_progress + self.scale_speed)
        else:
            self.scale_progress = max(0.0, self.scale_progress - self.scale_speed * 1.5)
        
        # Spring animation (after release)
        if self.spring_active:
            elapsed = time.time() - self.spring_start_time
            if elapsed >= self.spring_duration:
                self.spring_active = False
                self.spring_progress = 0.0
            else:
                t = elapsed / self.spring_duration
                # Ease out back for spring bounce
                self.spring_progress = Easing.ease_out_back(t) - 1.0
        
        # Update ripples (remove finished ones)
        self.ripples = [r for r in self.ripples if r.get_progress() >= 0]
    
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
                # Create ripple at click position
                mouse_pos = pygame.mouse.get_pos()
                ripple = Ripple(
                    x=mouse_pos[0],
                    y=mouse_pos[1],
                    start_time=time.time(),
                    max_radius=max(self.rect.width, self.rect.height) * 1.5
                )
                self.ripples.append(ripple)
                return False
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.hover:
                self.pressed = False
                # Trigger spring animation
                self.spring_active = True
                self.spring_start_time = time.time()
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
    
    def _is_pushable_style(self) -> bool:
        """Kiểm tra có phải style PUSHABLE không"""
        return self.style in [
            ButtonStyle.PUSHABLE_RED, ButtonStyle.PUSHABLE_GREEN,
            ButtonStyle.PUSHABLE_BLUE, ButtonStyle.PUSHABLE_YELLOW,
            ButtonStyle.PUSHABLE_ORANGE, ButtonStyle.PUSHABLE_PURPLE
        ]
    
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
        
        # === PUSHABLE 3D STYLE ===
        if self._is_pushable_style():
            self._draw_pushable_3d(surface)
            return
        
        # Tính toán màu hiện tại (interpolate)
        if not self.enabled:
            current_color = (180, 180, 180)
            shadow_color = (120, 120, 120)
        else:
            base_color = self.colors['base']
            hover_color = self.colors['hover']
            pressed_color = self.colors['pressed']
            
            if self.press_progress > 0:
                current_color = self._lerp_color(hover_color, pressed_color, self.press_progress)
            else:
                current_color = self._lerp_color(base_color, hover_color, self.hover_progress)
            
            shadow_color = self.colors['shadow']
        
        # Tính offset cho pressed effect + spring bounce
        press_offset = int(3 * self.press_progress)
        spring_offset = int(4 * self.spring_progress) if self.spring_active else 0
        
        # Calculate scale (hover zoom effect)
        scale = 1.0 + (0.02 * Easing.ease_out_cubic(self.scale_progress))
        
        # Apply scale to rect
        if scale != 1.0:
            scaled_width = int(self.rect.width * scale)
            scaled_height = int(self.rect.height * scale)
            scale_offset_x = (scaled_width - self.rect.width) // 2
            scale_offset_y = (scaled_height - self.rect.height) // 2
            draw_rect = pygame.Rect(
                self.rect.x - scale_offset_x,
                self.rect.y - scale_offset_y + press_offset - spring_offset,
                scaled_width,
                scaled_height
            )
        else:
            draw_rect = self.rect.copy()
            draw_rect.y += press_offset - spring_offset
        
        # === MULTI-LAYER SHADOWS ===
        if self.press_progress < 0.5:
            shadow_alpha1 = int(30 * (1 - self.press_progress * 2))
            shadow_rect1 = draw_rect.inflate(8, 8)
            shadow_rect1.y += 6
            self._draw_rounded_rect(surface, shadow_color, shadow_rect1,
                                   self.border_radius + 4, alpha=shadow_alpha1)
            
            shadow_alpha2 = int(60 * (1 - self.press_progress * 2))
            shadow_rect2 = draw_rect.inflate(4, 4)
            shadow_rect2.y += 4
            self._draw_rounded_rect(surface, shadow_color, shadow_rect2,
                                   self.border_radius + 2, alpha=shadow_alpha2)
            
            shadow_alpha3 = int(100 * (1 - self.press_progress * 2))
            shadow_rect3 = draw_rect.copy()
            shadow_rect3.y += 2
            self._draw_rounded_rect(surface, shadow_color, shadow_rect3,
                                   self.border_radius, alpha=shadow_alpha3)
        
        # Draw glow effect (khi hover)
        if self.glow_progress > 0 and self.enabled:
            glow_alpha = int(60 * Easing.ease_out_cubic(self.glow_progress))
            glow_rect = draw_rect.inflate(12, 12)
            glow_color = self.colors.get('base', (255, 255, 255))
            self._draw_rounded_rect(surface, glow_color, glow_rect,
                                   self.border_radius + 6, alpha=glow_alpha)
        
        # Draw main button với gradient
        self._draw_gradient_button(surface, current_color, draw_rect)
        
        # Draw highlight (3D effect phía trên)
        if self.press_progress < 0.8:
            highlight_alpha = int(50 * (1 - self.press_progress))
            highlight_rect = pygame.Rect(
                draw_rect.x + 4, draw_rect.y + 4,
                draw_rect.width - 8, draw_rect.height // 3
            )
            self._draw_rounded_rect(surface, (255, 255, 255), highlight_rect,
                                   self.border_radius - 2, alpha=highlight_alpha)
        
        # === DRAW RIPPLES ===
        for ripple in self.ripples:
            ripple.draw(surface, draw_rect)
        
        # Draw border
        border_color = (255, 255, 255) if self.focus else current_color
        border_alpha = 255 if self.focus else 80
        pygame.draw.rect(surface, (*border_color[:3], border_alpha), draw_rect,
                        width=2, border_radius=self.border_radius)
        
        # Draw content (icon + text)
        self._draw_content(surface, draw_rect)
        
        # Draw disabled overlay
        if not self.enabled:
            overlay = pygame.Surface(draw_rect.size, pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 100))
            surface.blit(overlay, draw_rect.topleft)
    
    def _draw_icon_only(self, surface: pygame.Surface):
        """Vẽ button như ô trên board với 3D border (ICON style)"""
        if not self.icon_scaled:
            return
        
        x, y = self.rect.x, self.rect.y
        width, height = self.rect.width, self.rect.height
        
        CELL_BG = (221, 221, 221)
        CELL_BG_HOVER = (235, 235, 235)
        CELL_BG_PRESSED = (204, 204, 204)
        
        if self.press_progress > 0.5:
            bg_color = CELL_BG_PRESSED
        elif self.hover_progress > 0:
            bg_color = self._lerp_color(CELL_BG, CELL_BG_HOVER, self.hover_progress)
        else:
            bg_color = CELL_BG
        
        pygame.draw.rect(surface, bg_color, self.rect)
        
        highlight_color = (255, 255, 255)
        light_color = (223, 223, 223)
        shadow_color = (64, 64, 64)
        dark_color = (128, 128, 128)
        
        if self.press_progress < 0.5:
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
            pygame.draw.line(surface, shadow_color, (x, y), (x + width - 1, y), 2)
            pygame.draw.line(surface, shadow_color, (x, y), (x, y + height - 1), 2)
            pygame.draw.line(surface, light_color, (x, y + height - 1), (x + width, y + height - 1), 1)
            pygame.draw.line(surface, light_color, (x + width - 1, y), (x + width - 1, y + height), 1)
        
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
    
    def _draw_pushable_3d(self, surface: pygame.Surface):
        """
        Vẽ button theo style 3D Pushable
        
        Đặc điểm:
        - Viền dày phía dưới tạo chiều sâu 3D
        - Khi nhấn: nút đẩy xuống, viền thu nhỏ
        - Hover: sáng lên nhẹ
        - Animation mượt mà
        """
        x, y = self.rect.x, self.rect.y
        width, height = self.rect.width, self.rect.height
        radius = self.border_radius
        
        # Độ dày của cạnh 3D (phần "đế" nút)
        edge_height = 6
        
        # Tính toán offset dựa trên press progress
        # Khi nhấn: nút đi xuống, cạnh 3D thu nhỏ
        eased_press = Easing.ease_out_cubic(self.press_progress)
        press_offset = int(edge_height * eased_press)  # Nút đi xuống
        remaining_edge = edge_height - press_offset    # Cạnh còn lại
        
        # Lấy màu từ color scheme
        if not self.enabled:
            face_color = (180, 180, 180)
            edge_color = (130, 130, 130)
            edge_dark = (100, 100, 100)
            highlight_color = (200, 200, 200)
            text_color = (120, 120, 120)
        else:
            face_color = self.colors.get('face', (100, 100, 100))
            face_hover = self.colors.get('face_hover', face_color)
            edge_color = self.colors.get('edge', (70, 70, 70))
            edge_dark = self.colors.get('edge_dark', (50, 50, 50))
            highlight_color = self.colors.get('highlight', (200, 200, 200))
            text_color = self.colors.get('text', (255, 255, 255))
            
            # Interpolate màu khi hover
            if self.hover_progress > 0 and self.press_progress == 0:
                face_color = self._lerp_color(face_color, face_hover, self.hover_progress)
        
        # === VẼ PHẦN ĐẾ 3D (Edge) - Phía dưới ===
        if remaining_edge > 0:
            # Cạnh tối nhất (bottom-most)
            edge_rect_dark = pygame.Rect(
                x, y + height - edge_height + press_offset,
                width, remaining_edge + 2
            )
            pygame.draw.rect(surface, edge_dark, edge_rect_dark, 
                           border_bottom_left_radius=radius, 
                           border_bottom_right_radius=radius)
            
            # Cạnh chính
            edge_rect = pygame.Rect(
                x, y + height - edge_height + press_offset - 1,
                width, remaining_edge + 1
            )
            pygame.draw.rect(surface, edge_color, edge_rect,
                           border_bottom_left_radius=radius,
                           border_bottom_right_radius=radius)
        
        # === VẼ MẶT NÚT (Face) ===
        face_rect = pygame.Rect(
            x, y + press_offset,
            width, height - edge_height
        )
        pygame.draw.rect(surface, face_color, face_rect, border_radius=radius)
        
        # === HIGHLIGHT PHÍA TRÊN (Tạo cảm giác bóng) ===
        if self.press_progress < 0.5:
            highlight_alpha = int(80 * (1 - self.press_progress * 2))
            highlight_rect = pygame.Rect(
                x + 3, y + press_offset + 3,
                width - 6, (height - edge_height) // 3
            )
            self._draw_rounded_rect(surface, highlight_color, highlight_rect,
                                   max(1, radius - 2), alpha=highlight_alpha)
        
        # === INNER SHADOW KHI NHẤN ===
        if self.press_progress > 0.3:
            shadow_alpha = int(40 * self.press_progress)
            inner_shadow = pygame.Rect(
                x + 2, y + press_offset + 2,
                width - 4, 8
            )
            self._draw_rounded_rect(surface, (0, 0, 0), inner_shadow,
                                   radius - 1, alpha=shadow_alpha)
        
        # === GLOW EFFECT KHI HOVER ===
        if self.glow_progress > 0 and self.enabled and self.press_progress < 0.3:
            glow_alpha = int(30 * Easing.ease_out_cubic(self.glow_progress))
            glow_rect = face_rect.inflate(6, 6)
            self._draw_rounded_rect(surface, face_color, glow_rect,
                                   radius + 3, alpha=glow_alpha)
        
        # === VẼ ICON VÀ TEXT ===
        content_rect = face_rect.copy()
        content_rect.y += 2 if self.press_progress > 0.5 else 0  # Nhích xuống khi nhấn
        
        # Icon
        if self.icon_scaled:
            icon_x = content_rect.centerx - self.icon_scaled.get_width() // 2
            icon_y = content_rect.centery - self.icon_scaled.get_height() // 2
            
            if self.text_surface:
                # Có text: đặt icon bên trái
                total_w = self.icon_scaled.get_width() + 8 + self.text_surface.get_width()
                icon_x = content_rect.centerx - total_w // 2
                icon_y = content_rect.centery - self.icon_scaled.get_height() // 2
            
            if not self.enabled:
                icon_copy = self.icon_scaled.copy()
                icon_copy.set_alpha(120)
                surface.blit(icon_copy, (icon_x, icon_y))
            else:
                surface.blit(self.icon_scaled, (icon_x, icon_y))
        
        # Text
        if self.text_surface:
            if self.icon_scaled:
                text_x = icon_x + self.icon_scaled.get_width() + 8
            else:
                text_x = content_rect.centerx - self.text_surface.get_width() // 2
            text_y = content_rect.centery - self.text_surface.get_height() // 2
            
            # Re-render text với màu đúng
            text_surf = self.font.render(self.text, True, text_color)
            surface.blit(text_surf, (text_x, text_y))
        
        # === VIỀN NGOÀI ===
        if self.focus:
            pygame.draw.rect(surface, (255, 255, 255), self.rect, width=2, border_radius=radius)
    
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