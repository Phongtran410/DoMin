"""
🎬 Animation Manager for Minesweeper

Features:
- Cascade reveal animation với delay dựa trên distance
- Shatter effect khi cell reveal (particles + fragments)
- Screen shake khi explosion
- Smooth easing function (ease_out_back)
"""

import pygame
import math
import time
import random
from typing import List, Tuple, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class AnimationType(Enum):
    """Các loại animation"""
    REVEAL = "reveal"          # Cascade reveal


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
        self.shatter_enabled = True  # Toggle shatter effect
        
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
        return len(self.animations) > 0 or len(self.particles) > 0 or len(self.fragments) > 0
    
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
                
                # Velocity (bay ra ngoài + random)
                speed = random.uniform(2, 5)
                vx = (dx / distance) * speed + random.uniform(-1, 1)
                vy = (dy / distance) * speed - random.uniform(1, 3)  # Bay lên trước
                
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
                    rotation_speed=random.uniform(-15, 15),
                    decay=random.uniform(0.02, 0.04)
                )
                self.fragments.append(fragment)
        
        # Thêm particles nhỏ (dust/debris)
        for _ in range(8):
            px = center_x + random.randint(-cell_size//2, cell_size//2)
            py = center_y + random.randint(-cell_size//2, cell_size//2)
            
            particle = Particle(
                x=px, y=py,
                vx=random.uniform(-3, 3),
                vy=random.uniform(-4, -1),
                size=random.uniform(2, 5),
                color=(200, 200, 200),
                decay=random.uniform(0.03, 0.06),
                gravity=0.2,
                rotation_speed=random.uniform(-10, 10)
            )
            self.particles.append(particle)
    
    def update_particles(self):
        """Update tất cả particles và fragments"""
        # Update fragments
        self.fragments = [f for f in self.fragments if f.update()]
        
        # Update particles
        self.particles = [p for p in self.particles if p.update()]
        
        # Update screen shake
        self.screen_shake.update()
    
    def trigger_explosion(self, screen_x: int, screen_y: int, cell_size: int,
                          shake_intensity: float = 20, shake_duration: float = 0.4):
        """
        Trigger explosion effect với screen shake
        
        Args:
            screen_x, screen_y: Vị trí nổ trên màn hình
            cell_size: Kích thước cell
            shake_intensity: Cường độ rung (pixels)
            shake_duration: Thời gian rung (seconds)
        """
        # Start screen shake
        self.screen_shake.start(shake_intensity, shake_duration)
        
        # Create explosion particles
        center_x = screen_x + cell_size // 2
        center_y = screen_y + cell_size // 2
        
        # Fire/explosion particles
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 8)
            
            particle = Particle(
                x=center_x + random.randint(-5, 5),
                y=center_y + random.randint(-5, 5),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 2,  # Bias upward
                size=random.uniform(4, 10),
                color=random.choice([
                    (255, 100, 0),   # Orange
                    (255, 200, 0),   # Yellow
                    (255, 50, 0),    # Red-orange
                    (255, 150, 50),  # Light orange
                ]),
                decay=random.uniform(0.03, 0.06),
                gravity=0.15,
                rotation_speed=random.uniform(-20, 20)
            )
            self.particles.append(particle)
        
        # Debris fragments
        for _ in range(12):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(4, 10)
            
            fragment = CellFragment(
                x=center_x,
                y=center_y,
                width=random.uniform(4, 10),
                height=random.uniform(4, 10),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 3,
                color=random.choice([
                    (80, 80, 80),    # Dark gray
                    (100, 100, 100), # Gray
                    (60, 60, 60),    # Darker
                    (120, 80, 80),   # Reddish
                ]),
                rotation=random.uniform(0, 360),
                rotation_speed=random.uniform(-25, 25),
                decay=random.uniform(0.02, 0.04),
                gravity=0.5
            )
            self.fragments.append(fragment)
        
        # Smoke particles
        for _ in range(8):
            particle = Particle(
                x=center_x + random.randint(-10, 10),
                y=center_y + random.randint(-10, 10),
                vx=random.uniform(-1, 1),
                vy=random.uniform(-2, -0.5),
                size=random.uniform(8, 15),
                color=(100, 100, 100),  # Gray smoke
                decay=random.uniform(0.01, 0.025),
                gravity=-0.05,  # Float up
                rotation_speed=random.uniform(-5, 5)
            )
            self.particles.append(particle)
    
    def get_shake_offset(self) -> Tuple[int, int]:
        """Get current screen shake offset"""
        return self.screen_shake.get_offset()
    
    def is_shaking(self) -> bool:
        """Check if screen is currently shaking"""
        return self.screen_shake.active
    
    def draw_particles(self, surface: pygame.Surface):
        """Draw tất cả particles và fragments"""
        # Draw fragments first (behind particles)
        for fragment in self.fragments:
            fragment.draw(surface)
        
        # Draw particles
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self) -> None:
        """Clear tất cả animations"""
        self.animations.clear()
        self.completed_cells.clear()
        self.particles.clear()
        self.fragments.clear()
        self.total_queued = 0
        self.total_completed = 0
    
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
