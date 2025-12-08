"""
🎬 Quản lý Animation cho Minesweeper

Tính năng:
- Animation mở ô theo dạng cascade với delay dựa trên khoảng cách
- Hiệu ứng vỡ vụn khi mở ô (particles + fragments)
- Rung màn hình khi nổ
- Hàm easing mượt mà (ease_out_back)
"""

import pygame
import math
import time
import random
import numpy as np
from typing import List, Tuple, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class AnimationType(Enum):
    """Các loại animation"""
    REVEAL = "reveal"          # Cascade reveal


@dataclass
class Shockwave:
    """Vòng sóng xung kích lan tỏa"""
    x: float
    y: float
    radius: float = 5.0
    max_radius: float = 80.0
    thickness: float = 4.0
    color: Tuple[int, int, int] = (255, 200, 100)
    life: float = 1.0
    expand_speed: float = 6.0
    
    def update(self) -> bool:
        """Cập nhật shockwave, trả về False nếu đã kết thúc"""
        self.radius += self.expand_speed
        self.life = max(0, 1 - (self.radius / self.max_radius))
        self.thickness = max(1, 4 * self.life)
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Vẽ vòng shockwave"""
        if self.life <= 0:
            return
        alpha = int(200 * self.life)
        # Tạo surface cho hiệu ứng phát sáng
        size = int(self.radius * 2 + 20)
        if size < 4:
            return
        ring_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        
        # Phát sáng ngoài
        glow_color = (*self.color, int(alpha * 0.3))
        pygame.draw.circle(ring_surf, glow_color, (center, center), 
                          int(self.radius + 4), int(self.thickness + 4))
        
        # Vòng chính
        main_color = (*self.color, alpha)
        pygame.draw.circle(ring_surf, main_color, (center, center), 
                          int(self.radius), int(self.thickness))
        
        # Cạnh sáng bên trong
        inner_color = (255, 255, 255, int(alpha * 0.7))
        pygame.draw.circle(ring_surf, inner_color, (center, center), 
                          max(1, int(self.radius - self.thickness//2)), 1)
        
        rect = ring_surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(ring_surf, rect)


@dataclass
class FlashEffect:
    """Hiệu ứng chớp sáng nổ"""
    x: float
    y: float
    radius: float = 30.0
    max_radius: float = 60.0
    life: float = 1.0
    decay: float = 0.15
    color: Tuple[int, int, int] = (255, 255, 200)
    
    def update(self) -> bool:
        """Cập nhật flash"""
        self.life -= self.decay
        self.radius = self.max_radius * (1 - self.life * 0.5)
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Vẽ hiệu ứng phát sáng flash"""
        if self.life <= 0:
            return
        
        # Nhiều lớp cho hiệu ứng phát sáng
        for i in range(3):
            layer_radius = int(self.radius * (1 + i * 0.4))
            alpha = int(255 * self.life * (1 - i * 0.3))
            if alpha <= 0 or layer_radius < 2:
                continue
            
            glow_surf = pygame.Surface((layer_radius * 2, layer_radius * 2), pygame.SRCALPHA)
            color = (*self.color, alpha)
            pygame.draw.circle(glow_surf, color, (layer_radius, layer_radius), layer_radius)
            
            rect = glow_surf.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(glow_surf, rect, special_flags=pygame.BLEND_RGBA_ADD)


@dataclass
class Spark:
    """Tia lửa sáng bắn ra nhanh"""
    x: float
    y: float
    vx: float
    vy: float
    length: float = 8.0
    life: float = 1.0
    decay: float = 0.05
    color: Tuple[int, int, int] = (255, 255, 200)
    
    def update(self) -> bool:
        """Cập nhật tia lửa"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Trọng lực nhẹ
        self.vx *= 0.98
        self.life -= self.decay
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Vẽ tia lửa như một đường"""
        if self.life <= 0:
            return
        
        alpha = int(255 * self.life)
        # Tính vị trí đuôi
        speed = math.sqrt(self.vx**2 + self.vy**2)
        if speed < 0.1:
            return
        
        tail_x = self.x - (self.vx / speed) * self.length * self.life
        tail_y = self.y - (self.vy / speed) * self.length * self.life
        
        # Vẽ đường tia lửa với hiệu ứng sáng
        spark_surf = pygame.Surface((int(abs(self.x - tail_x) + 10), 
                                     int(abs(self.y - tail_y) + 10)), pygame.SRCALPHA)
        offset_x = min(self.x, tail_x) - 5
        offset_y = min(self.y, tail_y) - 5
        
        # Đường sáng chính
        start = (int(self.x - offset_x), int(self.y - offset_y))
        end = (int(tail_x - offset_x), int(tail_y - offset_y))
        pygame.draw.line(spark_surf, (*self.color, alpha), start, end, 2)
        
        # Đầu sáng
        pygame.draw.circle(spark_surf, (255, 255, 255, alpha), start, 2)
        
        surface.blit(spark_surf, (int(offset_x), int(offset_y)))


@dataclass
class Ember:
    """Tàn lửa bay lên chậm"""
    x: float
    y: float
    vx: float
    vy: float
    size: float = 3.0
    life: float = 1.0
    decay: float = 0.008
    color: Tuple[int, int, int] = (255, 150, 50)
    flicker: float = 0.0
    
    def update(self) -> bool:
        """Update ember"""
        self.x += self.vx + random.uniform(-0.3, 0.3)  # Wobble
        self.y += self.vy
        self.vy -= 0.02  # Float up
        self.vx *= 0.99
        self.life -= self.decay
        self.flicker = random.uniform(0.7, 1.0)  # Flicker effect
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Draw glowing ember"""
        if self.life <= 0:
            return
        
        alpha = int(255 * self.life * self.flicker)
        size = max(1, int(self.size * (0.5 + 0.5 * self.life)))
        
        # Outer glow
        glow_size = size + 3
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        glow_color = (*self.color, int(alpha * 0.4))
        pygame.draw.circle(glow_surf, glow_color, (glow_size, glow_size), glow_size)
        surface.blit(glow_surf, (int(self.x - glow_size), int(self.y - glow_size)), 
                    special_flags=pygame.BLEND_RGBA_ADD)
        
        # Core
        core_color = (min(255, self.color[0] + 50), 
                     min(255, self.color[1] + 50), 
                     min(255, self.color[2] + 50))
        pygame.draw.circle(surface, (*core_color, alpha), (int(self.x), int(self.y)), size)


@dataclass
class HeatDistortion:
    """
    Hiệu ứng nhiệt làm méo hình ảnh xung quanh vụ nổ
    Simulates heat haze / air distortion effect
    """
    x: float
    y: float
    radius: float = 60.0
    max_radius: float = 100.0
    intensity: float = 8.0  # Max pixel displacement
    wave_frequency: float = 0.15  # Wave density
    wave_speed: float = 0.2  # Slower waves
    life: float = 1.0
    decay: float = 0.012  # Longer lasting
    time: float = 0.0
    
    def update(self) -> bool:
        """Update heat distortion"""
        self.time += self.wave_speed
        self.life -= self.decay
        self.radius = min(self.radius + 2, self.max_radius)
        return self.life > 0
    
    def apply_distortion(self, source_surface: pygame.Surface, dest_surface: pygame.Surface):
        """
        Apply heat distortion effect to a region of the screen
        
        Args:
            source_surface: The original rendered game surface
            dest_surface: Surface to draw distorted result on
        """
        if self.life <= 0:
            return
        
        # Calculate bounding box for distortion area
        left = max(0, int(self.x - self.radius - self.intensity))
        top = max(0, int(self.y - self.radius - self.intensity))
        right = min(source_surface.get_width(), int(self.x + self.radius + self.intensity))
        bottom = min(source_surface.get_height(), int(self.y + self.radius + self.intensity))
        
        if right <= left or bottom <= top:
            return
        
        width = right - left
        height = bottom - top
        
        # Extract the region to distort from source
        try:
            region = source_surface.subsurface((left, top, width, height)).copy()
        except:
            return
        
        current_intensity = self.intensity * self.life
        
        try:
            # Get pixel array (numpy)
            src_array = pygame.surfarray.array3d(region)
            
            # Create coordinate grids (VECTORIZED - much faster!)
            x_coords = np.arange(width)
            y_coords = np.arange(height)
            px_grid, py_grid = np.meshgrid(x_coords, y_coords, indexing='ij')
            
            # World coordinates
            world_x = left + px_grid
            world_y = top + py_grid
            
            # Distance from center
            dx = world_x - self.x
            dy = world_y - self.y
            dist = np.sqrt(dx * dx + dy * dy)
            
            # Create mask for pixels within distortion radius
            mask = (dist <= self.radius) & (dist > 3)
            
            # Calculate distortion for all pixels at once
            falloff = np.where(mask, (1 - dist / self.radius) ** 2, 0)
            
            wave = np.sin(dist * self.wave_frequency + self.time)
            wave2 = np.cos(dist * self.wave_frequency * 0.8 + self.time * 1.5)
            
            # Safe division
            safe_dist = np.where(dist > 0, dist, 1)
            
            # Radial displacement
            radial_strength = wave * current_intensity * falloff
            disp_x = radial_strength * (dx / safe_dist)
            disp_y = radial_strength * (dy / safe_dist)
            
            # Tangential displacement
            tangent_strength = wave2 * current_intensity * falloff * 0.5
            disp_x += tangent_strength * (-dy / safe_dist)
            disp_y += tangent_strength * (dx / safe_dist)
            
            # Sample positions
            sample_x = np.clip((px_grid + disp_x).astype(int), 0, width - 1)
            sample_y = np.clip((py_grid + disp_y).astype(int), 0, height - 1)
            
            # Apply distortion using advanced indexing
            dst_array = src_array[sample_x, sample_y]
            
            # Create surface from array and blit
            result_surf = pygame.surfarray.make_surface(dst_array)
            dest_surface.blit(result_surf, (left, top))
            
        except Exception as e:
            # Debug: print error to see what's wrong
            print(f"[HeatDistortion Error] {type(e).__name__}: {e}")


@dataclass
class Particle:
    """Particle cho hiệu ứng vỡ/debris"""
    x: float
    y: float
    vx: float  # Velocity X
    vy: float  # Velocity Y
    size: float
    color: Tuple[int, int, int]
    life: float = 1.0  # 1.0 = full life, 0.0 = dead
    decay: float = 0.02  # Life decay per frame
    gravity: float = 0.3  # Gravity acceleration
    rotation: float = 0.0
    rotation_speed: float = 0.0
    
    def update(self) -> bool:
        """Update particle, return False if dead"""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity  # Apply gravity
        self.vx *= 0.98  # Air resistance
        self.rotation += self.rotation_speed
        self.life -= self.decay
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Draw particle"""
        if self.life <= 0:
            return
        alpha = int(255 * self.life)
        size = max(1, int(self.size * self.life))
        
        # Create rotated rectangle for fragment effect
        if size > 2:
            frag_surf = pygame.Surface((size, size), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.rect(frag_surf, color_with_alpha, (0, 0, size, size))
            
            # Add highlight edge
            highlight = (min(255, self.color[0] + 50), 
                        min(255, self.color[1] + 50), 
                        min(255, self.color[2] + 50), alpha)
            pygame.draw.line(frag_surf, highlight, (0, 0), (size-1, 0), 1)
            pygame.draw.line(frag_surf, highlight, (0, 0), (0, size-1), 1)
            
            # Rotate
            rotated = pygame.transform.rotate(frag_surf, self.rotation)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(rotated, rect)
        else:
            pygame.draw.circle(surface, (*self.color, alpha), 
                             (int(self.x), int(self.y)), size)


@dataclass
class CellFragment:
    """Mảnh vỡ của cell khi shatter"""
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    color: Tuple[int, int, int]
    rotation: float = 0.0
    rotation_speed: float = 0.0
    life: float = 1.0
    decay: float = 0.025
    gravity: float = 0.4
    
    def update(self) -> bool:
        """Update fragment"""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.97
        self.rotation += self.rotation_speed
        self.life -= self.decay
        return self.life > 0
    
    def draw(self, surface: pygame.Surface):
        """Draw fragment with 3D effect"""
        if self.life <= 0:
            return
        
        alpha = int(255 * self.life)
        w, h = max(2, int(self.width * self.life)), max(2, int(self.height * self.life))
        
        # Create fragment surface
        frag_surf = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        
        # Main color
        main_color = (*self.color, alpha)
        pygame.draw.rect(frag_surf, main_color, (2, 2, w, h))
        
        # 3D edges
        highlight = (min(255, self.color[0] + 60), 
                    min(255, self.color[1] + 60), 
                    min(255, self.color[2] + 60), alpha)
        shadow = (max(0, self.color[0] - 60), 
                 max(0, self.color[1] - 60), 
                 max(0, self.color[2] - 60), alpha)
        
        pygame.draw.line(frag_surf, highlight, (2, 2), (w + 1, 2), 1)
        pygame.draw.line(frag_surf, highlight, (2, 2), (2, h + 1), 1)
        pygame.draw.line(frag_surf, shadow, (2, h + 1), (w + 1, h + 1), 1)
        pygame.draw.line(frag_surf, shadow, (w + 1, 2), (w + 1, h + 1), 1)
        
        # Rotate and draw
        rotated = pygame.transform.rotate(frag_surf, self.rotation)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)


@dataclass
class CellAnimation:
    """Animation data cho một cell"""
    x: int
    y: int
    anim_type: AnimationType
    start_time: float
    duration: float = 0.15      # Animation duration in seconds
    delay: float = 0.0          # Delay before animation starts
    progress: float = 0.0       # 0.0 to 1.0
    completed: bool = False
    
    # Visual properties
    scale: float = 1.0
    alpha: float = 255
    offset_y: float = 0.0       # Vertical offset for pop effect


class EasingFunctions:
    """Các hàm easing cho animation mượt mà"""
    
    @staticmethod
    def ease_out_back(t: float) -> float:
        """Overshoot rồi settle - tạo hiệu ứng "pop" """
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)


class ScreenShake:
    """Quản lý hiệu ứng rung màn hình"""
    
    def __init__(self):
        self.offset_x = 0
        self.offset_y = 0
        self.intensity = 0
        self.duration = 0
        self.start_time = 0
        self.active = False
        self.decay = 0.9  # Giảm dần intensity
    
    def start(self, intensity: float = 15, duration: float = 0.5):
        """Bắt đầu screen shake"""
        self.intensity = intensity
        self.duration = duration
        self.start_time = time.time()
        self.active = True
    
    def update(self) -> Tuple[int, int]:
        """Update và return offset (x, y)"""
        if not self.active:
            return (0, 0)
        
        elapsed = time.time() - self.start_time
        
        if elapsed >= self.duration:
            self.active = False
            self.offset_x = 0
            self.offset_y = 0
            return (0, 0)
        
        # Giảm intensity theo thời gian
        progress = elapsed / self.duration
        current_intensity = self.intensity * (1 - progress)
        
        # Random offset với decay
        self.offset_x = int(random.uniform(-current_intensity, current_intensity))
        self.offset_y = int(random.uniform(-current_intensity, current_intensity))
        
        return (self.offset_x, self.offset_y)
    
    def get_offset(self) -> Tuple[int, int]:
        """Get current offset without updating"""
        return (self.offset_x, self.offset_y)
    
    def stop(self):
        """Stop shake immediately"""
        self.active = False
        self.offset_x = 0
        self.offset_y = 0


class AnimationManager:
    """
    Quản lý tất cả animations trong game
    
    Usage:
        anim_mgr = AnimationManager()
        
        # Khi reveal cells
        anim_mgr.queue_cascade_reveal(clicked_x, clicked_y, revealed_cells)
        
        # Trong game loop
        anim_mgr.update()
        
        # Khi draw cell
        if anim_mgr.is_animating(x, y):
            effect = anim_mgr.get_cell_effect(x, y)
            # Apply effect to drawing
    """
    
    def __init__(self):
        self.animations: Dict[Tuple[int, int], CellAnimation] = {}
        self.completed_cells: set = set()  # Cells đã hoàn thành animation
        self.animation_speed = 1.0  # Speed multiplier
        
        # Particle system for shatter effects
        self.particles: List[Particle] = []
        self.fragments: List[CellFragment] = []
        
        # Enhanced explosion effects
        self.shockwaves: List[Shockwave] = []
        self.flashes: List[FlashEffect] = []
        self.sparks: List[Spark] = []
        self.embers: List[Ember] = []
        self.heat_distortions: List[HeatDistortion] = []
        self.shatter_enabled = True  # Toggle shatter effect
        
        # Heat distortion settings
        self.use_real_distortion = True  # Always use real pixel distortion
        
        # Screen shake
        self.screen_shake = ScreenShake()
        
        # Cascade settings
        self.cascade_delay_per_distance = 0.03  # Delay per cell distance
        self.max_cascade_delay = 0.5  # Maximum delay
        
        # Callbacks
        self.on_cell_reveal_complete: Optional[Callable] = None
        self.on_all_complete: Optional[Callable] = None
        
        # Stats
        self.total_queued = 0
        self.total_completed = 0
    
    def queue_cascade_reveal(self, origin_x: int, origin_y: int, 
                            cells_to_reveal: List[Tuple[int, int]]) -> None:
        """
        Queue cascade reveal animation từ origin ra ngoài
        
        Args:
            origin_x, origin_y: Cell được click
            cells_to_reveal: List các cell cần reveal
        """
        if not cells_to_reveal:
            return
        
        current_time = time.time()
        
        for cell_x, cell_y in cells_to_reveal:
            # Tính khoảng cách từ origin (Manhattan distance for ripple effect)
            distance = abs(cell_x - origin_x) + abs(cell_y - origin_y)
            
            # Hoặc dùng Euclidean distance cho ripple tròn hơn
            # distance = math.sqrt((cell_x - origin_x)**2 + (cell_y - origin_y)**2)
            
            # Tính delay dựa trên distance
            delay = min(distance * self.cascade_delay_per_distance, 
                       self.max_cascade_delay)
            
            # Tạo animation
            anim = CellAnimation(
                x=cell_x,
                y=cell_y,
                anim_type=AnimationType.REVEAL,
                start_time=current_time,
                duration=0.15,
                delay=delay,
                scale=0.5,      # Start small
                alpha=0,        # Start transparent
                offset_y=-5     # Start slightly above
            )
            
            self.animations[(cell_x, cell_y)] = anim
            self.total_queued += 1
    
    def update(self) -> List[Tuple[int, int]]:
        """
        Update tất cả animations
        
        Returns:
            List cells vừa hoàn thành animation (cần actual reveal)
        """
        current_time = time.time()
        newly_completed = []
        cells_to_remove = []
        
        for pos, anim in self.animations.items():
            if anim.completed:
                continue
            
            # Check if animation has started (after delay)
            elapsed = current_time - anim.start_time - anim.delay
            
            if elapsed < 0:
                # Still waiting for delay
                continue
            
            # Calculate progress (0.0 to 1.0)
            progress = min(elapsed / anim.duration, 1.0) * self.animation_speed
            anim.progress = progress
            
            # Apply easing
            eased = EasingFunctions.ease_out_back(progress)
            
            # Update visual properties for reveal animation
            anim.scale = 0.5 + 0.5 * eased  # Scale from 0.5 to 1.0
            anim.alpha = int(255 * min(progress * 2, 1.0))  # Fade in faster
            anim.offset_y = -5 * (1 - eased)  # Move down to position
            
            # Check completion
            if progress >= 1.0:
                anim.completed = True
                anim.scale = 1.0
                anim.alpha = 255
                anim.offset_y = 0
                newly_completed.append(pos)
                cells_to_remove.append(pos)
                self.total_completed += 1
                
                if self.on_cell_reveal_complete:
                    self.on_cell_reveal_complete(pos[0], pos[1])
        
        # Remove completed animations
        for pos in cells_to_remove:
            self.completed_cells.add(pos)
            del self.animations[pos]
        
        # Check if all animations complete
        if not self.animations and self.on_all_complete and self.total_completed > 0:
            self.on_all_complete()
        
        return newly_completed
    
    def is_animating(self, x: int, y: int) -> bool:
        """Check if cell đang trong animation"""
        return (x, y) in self.animations
    
    def get_cell_effect(self, x: int, y: int) -> Optional[CellAnimation]:
        """Get animation effect cho cell"""
        return self.animations.get((x, y))
    
    def has_pending_animations(self) -> bool:
        """Check if có animation đang chạy"""
        return (len(self.animations) > 0 or len(self.particles) > 0 or 
                len(self.fragments) > 0 or len(self.shockwaves) > 0 or
                len(self.flashes) > 0 or len(self.sparks) > 0 or 
                len(self.embers) > 0 or len(self.heat_distortions) > 0)
    
    def create_shatter_effect(self, screen_x: int, screen_y: int, cell_size: int,
                              cell_color: Tuple[int, int, int] = (221, 221, 221)):
        """
        Tạo hiệu ứng ô vỡ thành mảnh
        
        Args:
            screen_x, screen_y: Vị trí ô trên màn hình
            cell_size: Kích thước ô
            cell_color: Màu của ô
        """
        if not self.shatter_enabled:
            return
        
        center_x = screen_x + cell_size // 2
        center_y = screen_y + cell_size // 2
        
        # Tạo các mảnh vỡ (chia ô thành grid 3x3 hoặc 4x4)
        grid_size = 3
        frag_size = cell_size // grid_size
        
        for i in range(grid_size):
            for j in range(grid_size):
                # Vị trí mảnh
                fx = screen_x + i * frag_size + frag_size // 2
                fy = screen_y + j * frag_size + frag_size // 2
                
                # Hướng bay ra từ tâm
                dx = fx - center_x
                dy = fy - center_y
                distance = max(1, math.sqrt(dx*dx + dy*dy))
                
                # Velocity (bay ra ngoài + random) - slower
                speed = random.uniform(1.5, 3.5)
                vx = (dx / distance) * speed + random.uniform(-0.8, 0.8)
                vy = (dy / distance) * speed - random.uniform(0.8, 2)  # Bay lên trước
                
                # Màu mảnh (thêm variation)
                color_var = random.randint(-20, 20)
                frag_color = (
                    max(0, min(255, cell_color[0] + color_var)),
                    max(0, min(255, cell_color[1] + color_var)),
                    max(0, min(255, cell_color[2] + color_var))
                )
                
                fragment = CellFragment(
                    x=fx, y=fy,
                    width=frag_size + random.randint(-2, 2),
                    height=frag_size + random.randint(-2, 2),
                    vx=vx, vy=vy,
                    color=frag_color,
                    rotation=random.uniform(0, 360),
                    rotation_speed=random.uniform(-10, 10),
                    decay=random.uniform(0.012, 0.025)
                )
                self.fragments.append(fragment)
        
        # Thêm particles nhỏ (dust/debris)
        for _ in range(8):
            px = center_x + random.randint(-cell_size//2, cell_size//2)
            py = center_y + random.randint(-cell_size//2, cell_size//2)
            
            particle = Particle(
                x=px, y=py,
                vx=random.uniform(-2, 2),
                vy=random.uniform(-3, -0.8),
                size=random.uniform(2, 5),
                color=(200, 200, 200),
                decay=random.uniform(0.018, 0.035),
                gravity=0.15,
                rotation_speed=random.uniform(-10, 10)
            )
            self.particles.append(particle)
    
    def update_particles(self):
        """Update tất cả particles và fragments"""
        # Update fragments
        self.fragments = [f for f in self.fragments if f.update()]
        
        # Update particles
        self.particles = [p for p in self.particles if p.update()]
        
        # Update enhanced effects
        self.shockwaves = [s for s in self.shockwaves if s.update()]
        self.flashes = [f for f in self.flashes if f.update()]
        self.sparks = [s for s in self.sparks if s.update()]
        self.embers = [e for e in self.embers if e.update()]
        self.heat_distortions = [h for h in self.heat_distortions if h.update()]
        
        # Update screen shake
        self.screen_shake.update()
    
    def trigger_explosion(self, screen_x: int, screen_y: int, cell_size: int,
                          shake_intensity: float = 20, shake_duration: float = 0.4,
                          enhanced: bool = True):
        """
        Trigger explosion effect với screen shake
        
        Args:
            screen_x, screen_y: Vị trí nổ trên màn hình
            cell_size: Kích thước cell
            shake_intensity: Cường độ rung (pixels)
            shake_duration: Thời gian rung (seconds)
            enhanced: Bật hiệu ứng nâng cao
        """
        # Start screen shake
        self.screen_shake.start(shake_intensity, shake_duration)
        
        # Create explosion particles
        center_x = screen_x + cell_size // 2
        center_y = screen_y + cell_size // 2
        
        if enhanced:
            # ═══════════════════════════════════════════
            # 💥 ENHANCED EXPLOSION EFFECTS
            # ═══════════════════════════════════════════
            
            # 1. Flash effect - Chớp sáng ban đầu
            flash = FlashEffect(
                x=center_x,
                y=center_y,
                radius=20,
                max_radius=cell_size * 2,
                decay=0.12,
                color=(255, 255, 220)
            )
            self.flashes.append(flash)
            
            # 2. Shockwave rings - Sóng xung kích
            for i, delay_mult in enumerate([1.0, 0.6]):
                shockwave = Shockwave(
                    x=center_x,
                    y=center_y,
                    radius=5 + i * 10,
                    max_radius=cell_size * (2.5 - i * 0.5),
                    thickness=4 - i,
                    color=(255, 200 - i * 50, 100 - i * 50),
                    expand_speed=5 + i * 2
                )
                self.shockwaves.append(shockwave)
            
            # 3. Sparks - Tia lửa bắn nhanh
            for _ in range(15):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(8, 15)
                spark = Spark(
                    x=center_x + random.randint(-3, 3),
                    y=center_y + random.randint(-3, 3),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed - 3,
                    length=random.uniform(6, 12),
                    decay=random.uniform(0.04, 0.08),
                    color=random.choice([
                        (255, 255, 200),  # White-yellow
                        (255, 220, 150),  # Gold
                        (255, 200, 100),  # Orange-gold
                    ])
                )
                self.sparks.append(spark)
            
            # 4. Embers - Tàn lửa bay chậm
            for _ in range(12):
                ember = Ember(
                    x=center_x + random.randint(-8, 8),
                    y=center_y + random.randint(-8, 8),
                    vx=random.uniform(-1.5, 1.5),
                    vy=random.uniform(-2, 0),
                    size=random.uniform(2, 4),
                    decay=random.uniform(0.006, 0.012),
                    color=random.choice([
                        (255, 150, 50),   # Orange
                        (255, 100, 30),   # Dark orange
                        (255, 200, 80),   # Light orange
                        (255, 80, 20),    # Red-orange
                    ])
                )
                self.embers.append(ember)
            
            # 5. Heat Distortion - Méo không khí nóng (REAL)
            heat = HeatDistortion(
                x=center_x,
                y=center_y,
                radius=cell_size * 2.0,
                max_radius=cell_size * 5.0,
                intensity=18.0,  # Độ méo mạnh
                wave_frequency=0.25,
                wave_speed=0.3,   # Chậm hơn (was 0.5)
                decay=0.008       # Kéo dài hơn (was 0.015)
            )
            self.heat_distortions.append(heat)
        
        # ═══════════════════════════════════════════
        # 🔥 CORE FIRE PARTICLES (enhanced)
        # ═══════════════════════════════════════════
        for _ in range(30 if enhanced else 20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 10 if enhanced else 8)
            
            particle = Particle(
                x=center_x + random.randint(-5, 5),
                y=center_y + random.randint(-5, 5),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 2,  # Bias upward
                size=random.uniform(4, 12 if enhanced else 10),
                color=random.choice([
                    (255, 100, 0),   # Orange
                    (255, 200, 0),   # Yellow
                    (255, 50, 0),    # Red-orange
                    (255, 150, 50),  # Light orange
                    (255, 220, 100), # Bright yellow
                ]),
                decay=random.uniform(0.025, 0.05),
                gravity=0.12,
                rotation_speed=random.uniform(-20, 20)
            )
            self.particles.append(particle)
        
        # ═══════════════════════════════════════════
        # 💨 DEBRIS FRAGMENTS
        # ═══════════════════════════════════════════
        for _ in range(15 if enhanced else 12):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(4, 12 if enhanced else 10)
            
            fragment = CellFragment(
                x=center_x,
                y=center_y,
                width=random.uniform(4, 12),
                height=random.uniform(4, 12),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 3,
                color=random.choice([
                    (80, 80, 80),    # Dark gray
                    (100, 100, 100), # Gray
                    (60, 60, 60),    # Darker
                    (120, 80, 80),   # Reddish
                    (90, 70, 50),    # Brown
                ]),
                rotation=random.uniform(0, 360),
                rotation_speed=random.uniform(-25, 25),
                decay=random.uniform(0.018, 0.035),
                gravity=0.5
            )
            self.fragments.append(fragment)
        
        # ═══════════════════════════════════════════
        # 🌫️ SMOKE PARTICLES (enhanced)
        # ═══════════════════════════════════════════
        for _ in range(12 if enhanced else 8):
            particle = Particle(
                x=center_x + random.randint(-15, 15),
                y=center_y + random.randint(-10, 10),
                vx=random.uniform(-1.2, 1.2),
                vy=random.uniform(-2.5, -0.5),
                size=random.uniform(10, 20 if enhanced else 15),
                color=random.choice([
                    (100, 100, 100),  # Gray
                    (80, 80, 80),     # Dark gray
                    (120, 110, 100),  # Warm gray
                ]),
                decay=random.uniform(0.008, 0.02),
                gravity=-0.03,  # Float up slower
                rotation_speed=random.uniform(-3, 3)
            )
            self.particles.append(particle)
    
    def get_shake_offset(self) -> Tuple[int, int]:
        """Get current screen shake offset"""
        return self.screen_shake.get_offset()
    
    def is_shaking(self) -> bool:
        """Check if screen is currently shaking"""
        return self.screen_shake.active
    
    def draw_particles(self, surface: pygame.Surface, source_for_distortion: pygame.Surface = None):
        """
        Draw tất cả particles và fragments với layering đúng
        
        Args:
            surface: Surface to draw on
            source_for_distortion: Source surface for real heat distortion (required)
        """
        # Layer 0: Heat Distortion (applied first, affects background)
        if self.heat_distortions and source_for_distortion:
            for heat in self.heat_distortions:
                heat.apply_distortion(source_for_distortion, surface)
        
        # Layer 1: Shockwaves (behind everything)
        for shockwave in self.shockwaves:
            shockwave.draw(surface)
        
        # Layer 2: Flashes (glow effect)
        for flash in self.flashes:
            flash.draw(surface)
        
        # Layer 3: Fragments (debris)
        for fragment in self.fragments:
            fragment.draw(surface)
        
        # Layer 4: Main particles (fire, smoke)
        for particle in self.particles:
            particle.draw(surface)
        
        # Layer 5: Embers (floating on top)
        for ember in self.embers:
            ember.draw(surface)
        
        # Layer 6: Sparks (brightest, on very top)
        for spark in self.sparks:
            spark.draw(surface)
    
    def clear(self) -> None:
        """Clear tất cả animations"""
        self.animations.clear()
        self.completed_cells.clear()
        self.particles.clear()
        self.fragments.clear()
        self.shockwaves.clear()
        self.flashes.clear()
        self.sparks.clear()
        self.embers.clear()
        self.heat_distortions.clear()
        self.total_queued = 0
        self.total_completed = 0
    
    def set_real_distortion(self, enabled: bool):
        """Toggle real pixel distortion (slower) vs fake rings (faster)"""
        self.use_real_distortion = enabled
    
    def skip_all(self) -> List[Tuple[int, int]]:
        """Skip tất cả animations và return cells cần reveal"""
        cells = list(self.animations.keys())
        self.clear()
        return cells
    
    def set_speed(self, speed: float) -> None:
        """Set animation speed multiplier (1.0 = normal, 2.0 = 2x faster)"""
        self.animation_speed = max(0.1, min(5.0, speed))


# Singleton instance for easy access
_animation_manager: Optional[AnimationManager] = None

def get_animation_manager() -> AnimationManager:
    """Get global animation manager instance"""
    global _animation_manager
    if _animation_manager is None:
        _animation_manager = AnimationManager()
    return _animation_manager
