"""
🐱 Pet Companion for Minesweeper
Thú cưng ngồi góc màn hình, phản ứng theo game events

States:
- idle: Bình thường, chớp mắt
- happy: Vui khi reveal ô an toàn
- excited: Cực vui khi thắng
- scared: Sợ khi gần bom
- sad: Buồn khi thua
- thinking: Suy nghĩ khi player đang chọn
"""

import pygame
import math
import random
import time
from typing import Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class PetState(Enum):
    IDLE = "idle"
    HAPPY = "happy"
    EXCITED = "excited"
    SCARED = "scared"
    SAD = "sad"
    THINKING = "thinking"
    SLEEPING = "sleeping"


@dataclass
class PetAnimation:
    """Animation frame data"""
    duration: float  # seconds
    scale: float = 1.0
    offset_y: float = 0.0
    rotation: float = 0.0


class PetCompanion:
    """Cute pet companion that reacts to game events"""
    
    def __init__(self, x: int, y: int, size: int = 60):
        """
        Initialize pet
        
        Args:
            x, y: Position (bottom-right corner recommended)
            size: Pet size in pixels
        """
        self.x = x
        self.y = y
        self.size = size
        self.base_y = y
        
        # State
        self.state = PetState.IDLE
        self.state_start_time = time.time()
        self.state_duration = 0  # 0 = indefinite
        
        # Animation
        self.blink_timer = 0
        self.is_blinking = False
        self.blink_duration = 0.15
        self.next_blink = random.uniform(2, 5)
        
        self.bounce_offset = 0
        self.bounce_speed = 3
        
        # Colors
        self.body_color = (255, 200, 100)  # Vàng cam cute
        self.face_color = (50, 50, 50)
        self.blush_color = (255, 150, 150)
        self.highlight_color = (255, 230, 180)
        
        # Particles for reactions
        self.particles = []
        
        # Speech bubble
        self.speech_text = None
        self.speech_time = 0
        self.speech_duration = 2.0
        
        # Pet type
        self.pet_type = "cat"  # cat, dog, bird, blob
        
    def set_position(self, x: int, y: int):
        """Update pet position"""
        self.x = x
        self.y = y
        self.base_y = y
    
    def set_state(self, state: PetState, duration: float = 0, speech: str = None):
        """
        Set pet state
        
        Args:
            state: New state
            duration: How long to stay in state (0 = until changed)
            speech: Optional speech bubble text
        """
        self.state = state
        self.state_start_time = time.time()
        self.state_duration = duration
        
        if speech:
            self.speech_text = speech
            self.speech_time = time.time()
    
    # === GAME EVENT REACTIONS ===
    
    def on_reveal_safe(self):
        """Called when player reveals a safe cell"""
        self.set_state(PetState.HAPPY, duration=0.5)
        self._add_heart_particle()
    
    def on_reveal_many(self, count: int):
        """Called when cascade reveals many cells"""
        if count > 5:
            self.set_state(PetState.EXCITED, duration=1.0, speech="Wow!")
            for _ in range(3):
                self._add_star_particle()
    
    def on_flag(self):
        """Called when player places flag"""
        self.set_state(PetState.THINKING, duration=0.3)
    
    def on_near_mine(self):
        """Called when revealed cell has high number (danger!)"""
        self.set_state(PetState.SCARED, duration=0.8, speech="Cẩn thận!")
    
    def on_win(self):
        """Called when player wins"""
        self.set_state(PetState.EXCITED, duration=5.0, speech="YAY! 🎉")
        for _ in range(10):
            self._add_star_particle()
            self._add_heart_particle()
    
    def on_lose(self):
        """Called when player loses"""
        self.set_state(PetState.SAD, duration=5.0, speech="Aww... 😢")
    
    def on_idle_long(self):
        """Called when player is idle for too long"""
        choices = ["Hmm...", "Zzz...", "🤔", "..."]
        self.set_state(PetState.SLEEPING, duration=3.0, speech=random.choice(choices))
    
    # === PARTICLE EFFECTS ===
    
    def _add_heart_particle(self):
        """Add floating heart particle"""
        self.particles.append({
            'type': 'heart',
            'x': self.x + self.size // 2 + random.randint(-10, 10),
            'y': self.y,
            'vy': -1.5,
            'life': 1.0,
            'scale': random.uniform(0.5, 1.0)
        })
    
    def _add_star_particle(self):
        """Add floating star particle"""
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, 3)
        self.particles.append({
            'type': 'star',
            'x': self.x + self.size // 2,
            'y': self.y + self.size // 2,
            'vx': math.cos(angle) * speed,
            'vy': math.sin(angle) * speed - 1,
            'life': 1.0,
            'scale': random.uniform(0.3, 0.8),
            'rotation': random.uniform(0, 360)
        })
    
    # === UPDATE & DRAW ===
    
    def update(self, dt: float = 1/60):
        """Update pet animation"""
        current_time = time.time()
        
        # Check state duration
        if self.state_duration > 0:
            if current_time - self.state_start_time > self.state_duration:
                self.state = PetState.IDLE
                self.state_duration = 0
        
        # Blink animation
        self.blink_timer += dt
        if not self.is_blinking and self.blink_timer > self.next_blink:
            self.is_blinking = True
            self.blink_timer = 0
        elif self.is_blinking and self.blink_timer > self.blink_duration:
            self.is_blinking = False
            self.blink_timer = 0
            self.next_blink = random.uniform(2, 5)
        
        # Bounce animation based on state
        if self.state == PetState.EXCITED:
            self.bounce_offset = math.sin(current_time * 10) * 5
        elif self.state == PetState.HAPPY:
            self.bounce_offset = math.sin(current_time * 6) * 3
        elif self.state == PetState.SCARED:
            self.bounce_offset = math.sin(current_time * 15) * 2  # Shaking
        else:
            self.bounce_offset = math.sin(current_time * 2) * 1  # Gentle breathing
        
        # Update particles
        for p in self.particles[:]:
            p['life'] -= dt * 0.8
            p['y'] += p.get('vy', -1)
            p['x'] += p.get('vx', 0)
            if 'rotation' in p:
                p['rotation'] += 5
            if p['life'] <= 0:
                self.particles.remove(p)
        
        # Clear old speech
        if self.speech_text and current_time - self.speech_time > self.speech_duration:
            self.speech_text = None
    
    def draw(self, surface: pygame.Surface):
        """Draw pet on surface"""
        # Calculate animated position
        draw_y = self.y + int(self.bounce_offset)
        
        # Draw shadow
        shadow_rect = pygame.Rect(
            self.x + 5, 
            self.base_y + self.size - 8,
            self.size - 10,
            8
        )
        pygame.draw.ellipse(surface, (0, 0, 0, 50), shadow_rect)
        
        # Draw body based on pet type
        self._draw_cat(surface, self.x, draw_y)
        
        # Draw particles
        self._draw_particles(surface)
        
        # Draw speech bubble
        if self.speech_text:
            self._draw_speech_bubble(surface)
    
    def _draw_cat(self, surface: pygame.Surface, x: int, y: int):
        """Draw cute cat with cleaner graphics"""
        try:
            import pygame.gfxdraw
            use_aa = True
        except:
            use_aa = False
        
        center_x = x + self.size // 2
        center_y = y + self.size // 2
        
        # Colors
        outline_color = (80, 60, 40)  # Dark brown outline
        body_main = self.body_color
        body_light = self.highlight_color
        pink = self.blush_color
        
        # === EARS ===
        ear_h = self.size // 3
        ear_w = self.size // 4
        
        # Left ear (with outline)
        left_ear = [
            (x + 3, y + ear_h + 2),
            (x + ear_w - 2, y - 2),
            (x + ear_w + 8, y + ear_h + 2)
        ]
        pygame.draw.polygon(surface, body_main, left_ear)
        pygame.draw.polygon(surface, outline_color, left_ear, 2)
        
        # Left ear inner (pink)
        left_inner = [
            (x + 7, y + ear_h - 2),
            (x + ear_w - 1, y + 4),
            (x + ear_w + 4, y + ear_h - 2)
        ]
        pygame.draw.polygon(surface, pink, left_inner)
        
        # Right ear (with outline)
        right_ear = [
            (x + self.size - 3, y + ear_h + 2),
            (x + self.size - ear_w + 2, y - 2),
            (x + self.size - ear_w - 8, y + ear_h + 2)
        ]
        pygame.draw.polygon(surface, body_main, right_ear)
        pygame.draw.polygon(surface, outline_color, right_ear, 2)
        
        # Right ear inner (pink)
        right_inner = [
            (x + self.size - 7, y + ear_h - 2),
            (x + self.size - ear_w + 1, y + 4),
            (x + self.size - ear_w - 4, y + ear_h - 2)
        ]
        pygame.draw.polygon(surface, pink, right_inner)
        
        # === BODY (head) ===
        head_y = y + ear_h // 2
        head_h = self.size - ear_h // 2
        head_rect = pygame.Rect(x + 2, head_y, self.size - 4, head_h)
        
        # Main body
        pygame.draw.ellipse(surface, body_main, head_rect)
        pygame.draw.ellipse(surface, outline_color, head_rect, 2)
        
        # Highlight (shine)
        hl_rect = pygame.Rect(x + 8, head_y + 4, self.size // 3, self.size // 5)
        pygame.draw.ellipse(surface, body_light, hl_rect)
        
        # === FACE ===
        eye_y = y + self.size // 2 + 2
        eye_spacing = self.size // 5
        left_eye_x = center_x - eye_spacing
        right_eye_x = center_x + eye_spacing
        
        if self.state == PetState.SAD:
            # Sad curved eyes
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.arc(surface, outline_color, (ex - 6, eye_y - 4, 12, 8), 3.14, 6.28, 2)
            # Sad mouth (frown)
            pygame.draw.arc(surface, outline_color, (center_x - 6, eye_y + 14, 12, 8), 0, 3.14, 2)
            
        elif self.state == PetState.SCARED:
            # Big round scared eyes
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.circle(surface, (255, 255, 255), (ex, eye_y), 7)
                pygame.draw.circle(surface, outline_color, (ex, eye_y), 7, 2)
                pygame.draw.circle(surface, outline_color, (ex, eye_y - 1), 3)
                pygame.draw.circle(surface, (255, 255, 255), (ex - 2, eye_y - 2), 1)
            # O mouth
            pygame.draw.ellipse(surface, outline_color, (center_x - 4, eye_y + 12, 8, 8), 2)
            
        elif self.state == PetState.SLEEPING or self.is_blinking:
            # Closed eyes (curved lines)
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.arc(surface, outline_color, (ex - 6, eye_y - 4, 12, 8), 0, 3.14, 2)
            # Peaceful smile
            pygame.draw.arc(surface, outline_color, (center_x - 5, eye_y + 10, 10, 6), 3.14, 6.28, 2)
            # Zzz for sleeping
            if self.state == PetState.SLEEPING:
                font = pygame.font.Font(None, 16)
                zzz = font.render("z", True, (100, 100, 150))
                surface.blit(zzz, (x + self.size - 5, y - 5))
                
        elif self.state in [PetState.HAPPY, PetState.EXCITED]:
            # Happy eyes (^_^) with thicker lines
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.arc(surface, outline_color, (ex - 6, eye_y - 5, 12, 10), 0, 3.14, 3)
            # Big smile
            pygame.draw.arc(surface, outline_color, (center_x - 8, eye_y + 8, 16, 10), 3.14, 6.28, 2)
            # Blush circles
            pygame.draw.circle(surface, pink, (left_eye_x - 6, eye_y + 6), 4)
            pygame.draw.circle(surface, pink, (right_eye_x + 6, eye_y + 6), 4)
            # Sparkles for excited
            if self.state == PetState.EXCITED:
                pygame.draw.circle(surface, (255, 255, 200), (x + 5, y + 8), 2)
                pygame.draw.circle(surface, (255, 255, 200), (x + self.size - 5, y + 8), 2)
                
        elif self.state == PetState.THINKING:
            # Looking up eyes
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.circle(surface, (255, 255, 255), (ex, eye_y), 5)
                pygame.draw.circle(surface, outline_color, (ex, eye_y), 5, 1)
                pygame.draw.circle(surface, outline_color, (ex, eye_y - 2), 2)
            # Thinking mouth (wavy)
            pygame.draw.arc(surface, outline_color, (center_x - 6, eye_y + 10, 12, 6), 3.14, 6.28, 2)
        else:
            # Normal cute eyes
            for ex in [left_eye_x, right_eye_x]:
                pygame.draw.circle(surface, (255, 255, 255), (ex, eye_y), 5)
                pygame.draw.circle(surface, outline_color, (ex, eye_y), 5, 1)
                pygame.draw.circle(surface, outline_color, (ex, eye_y), 3)
                pygame.draw.circle(surface, (255, 255, 255), (ex - 1, eye_y - 1), 1)
            # Gentle smile
            pygame.draw.arc(surface, outline_color, (center_x - 5, eye_y + 10, 10, 6), 3.14, 6.28, 2)
        
        # === NOSE ===
        nose_y = eye_y + 7
        nose_points = [
            (center_x, nose_y - 2),
            (center_x - 3, nose_y + 2),
            (center_x + 3, nose_y + 2)
        ]
        pygame.draw.polygon(surface, (255, 130, 140), nose_points)
        pygame.draw.polygon(surface, outline_color, nose_points, 1)
        
        # === WHISKERS ===
        whisker_y = eye_y + 10
        whisker_len = self.size // 3
        # Left whiskers (3 lines)
        pygame.draw.line(surface, outline_color, (center_x - 6, whisker_y - 2), (x - whisker_len + 5, whisker_y - 6), 1)
        pygame.draw.line(surface, outline_color, (center_x - 6, whisker_y), (x - whisker_len, whisker_y), 1)
        pygame.draw.line(surface, outline_color, (center_x - 6, whisker_y + 2), (x - whisker_len + 5, whisker_y + 6), 1)
        # Right whiskers (3 lines)
        pygame.draw.line(surface, outline_color, (center_x + 6, whisker_y - 2), (x + self.size + whisker_len - 5, whisker_y - 6), 1)
        pygame.draw.line(surface, outline_color, (center_x + 6, whisker_y), (x + self.size + whisker_len, whisker_y), 1)
        pygame.draw.line(surface, outline_color, (center_x + 6, whisker_y + 2), (x + self.size + whisker_len - 5, whisker_y + 6), 1)
    
    def _draw_particles(self, surface: pygame.Surface):
        """Draw reaction particles"""
        for p in self.particles:
            alpha = int(255 * p['life'])
            size = int(10 * p['scale'] * p['life'])
            
            if p['type'] == 'heart':
                # Draw heart
                color = (255, 100, 100)
                self._draw_heart(surface, int(p['x']), int(p['y']), size, color)
            elif p['type'] == 'star':
                # Draw star
                color = (255, 220, 50)
                self._draw_star(surface, int(p['x']), int(p['y']), size, color, p.get('rotation', 0))
    
    def _draw_heart(self, surface: pygame.Surface, x: int, y: int, size: int, color: Tuple):
        """Draw a heart shape"""
        if size < 3:
            return
        # Simple heart with circles and triangle
        r = size // 3
        pygame.draw.circle(surface, color, (x - r // 2, y), r)
        pygame.draw.circle(surface, color, (x + r // 2, y), r)
        pygame.draw.polygon(surface, color, [
            (x - size // 2, y),
            (x + size // 2, y),
            (x, y + size)
        ])
    
    def _draw_star(self, surface: pygame.Surface, x: int, y: int, size: int, color: Tuple, rotation: float):
        """Draw a star shape"""
        if size < 3:
            return
        points = []
        for i in range(5):
            angle = math.radians(rotation + i * 72 - 90)
            px = x + int(size * math.cos(angle))
            py = y + int(size * math.sin(angle))
            points.append((px, py))
            
            angle2 = math.radians(rotation + i * 72 + 36 - 90)
            px2 = x + int(size * 0.4 * math.cos(angle2))
            py2 = y + int(size * 0.4 * math.sin(angle2))
            points.append((px2, py2))
        
        if len(points) >= 3:
            pygame.draw.polygon(surface, color, points)
    
    def _draw_speech_bubble(self, surface: pygame.Surface):
        """Draw speech bubble with text"""
        if not self.speech_text:
            return
        
        # Bubble position (above pet)
        bubble_x = self.x - 20
        bubble_y = self.y - 40
        
        # Measure text
        font = pygame.font.Font(None, 20)
        text_surface = font.render(self.speech_text, True, (50, 50, 50))
        text_width = text_surface.get_width()
        text_height = text_surface.get_height()
        
        # Bubble background
        padding = 8
        bubble_width = text_width + padding * 2
        bubble_height = text_height + padding * 2
        bubble_rect = pygame.Rect(bubble_x, bubble_y, bubble_width, bubble_height)
        
        # Draw bubble
        pygame.draw.rect(surface, (255, 255, 255), bubble_rect, border_radius=8)
        pygame.draw.rect(surface, (100, 100, 100), bubble_rect, width=2, border_radius=8)
        
        # Draw tail (triangle pointing down)
        tail_points = [
            (bubble_x + 20, bubble_y + bubble_height),
            (bubble_x + 30, bubble_y + bubble_height),
            (bubble_x + 15, bubble_y + bubble_height + 10)
        ]
        pygame.draw.polygon(surface, (255, 255, 255), tail_points)
        pygame.draw.lines(surface, (100, 100, 100), False, tail_points[1:], 2)
        
        # Draw text
        surface.blit(text_surface, (bubble_x + padding, bubble_y + padding))


# === CONVENIENCE FUNCTION ===

def create_pet_for_game(window_width: int, window_height: int, size: int = 50) -> PetCompanion:
    """
    Create a pet positioned at bottom-right corner
    
    Args:
        window_width: Game window width
        window_height: Game window height
        size: Pet size
    
    Returns:
        Configured PetCompanion
    """
    x = window_width - size - 15
    y = window_height - size - 15
    return PetCompanion(x, y, size)
