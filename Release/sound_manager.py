"""
🔊 Sound Manager Module
Quản lý tập trung tất cả âm thanh trong game

Features:
- Load và cache sound effects
- Volume control
- Background music management
- Sound mixing
- Mute/unmute functionality
"""

import pygame
import os
from typing import Optional, Dict
from pathlib import Path
from path_helper import get_base_path, get_resource_path


class SoundManager:
    """
    Quản lý tất cả âm thanh trong game
    
    Example:
        # Khởi tạo
        sound_mgr = SoundManager()
        
        # Play background music
        sound_mgr.play_music('background.mp3', loop=True)
        
        # Play sound effect
        sound_mgr.play_sound('boom')
        
        # Toggle music
        sound_mgr.toggle_music()
    """
    
    def __init__(self, music_volume: float = 0.15, sfx_volume: float = 1.0):
        """
        Khởi tạo Sound Manager
        
        Args:
            music_volume: Volume nhạc nền (0.0 - 1.0)
            sfx_volume: Volume hiệu ứng âm thanh (0.0 - 1.0)
        """
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        
        # State
        self.music_enabled = True
        self.sfx_enabled = True
        self.music_loaded = False
        
        # Cache
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.current_music: Optional[str] = None
        
        # Initialize pygame mixer
        try:
            pygame.mixer.init()
            print("🔊 Sound Manager initialized")
        except Exception as e:
            print(f"⚠️  Could not initialize sound: {e}")
    
    # === MUSIC METHODS ===
    
    def load_music(self, filename: str, music_dir: str = 'sounds') -> bool:
        """
        Load background music
        
        Args:
            filename: Tên file nhạc
            music_dir: Thư mục chứa nhạc
            
        Returns:
            True nếu load thành công
        """
        try:
            # Sử dụng get_resource_path cho PyInstaller
            music_path = get_resource_path(os.path.join(music_dir, filename))
            
            if not os.path.exists(music_path):
                # Try alternative formats
                for ext in ['.mp3', '.wav', '.ogg']:
                    alt_path = get_resource_path(os.path.join(music_dir, Path(filename).stem + ext))
                    if os.path.exists(alt_path):
                        music_path = alt_path
                        break
                else:
                    print(f"⚠️  Music file not found: {filename}")
                    return False
            
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(self.music_volume)
            self.music_loaded = True
            self.current_music = filename
            print(f"🎵 Loaded music: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to load music: {e}")
            return False
    
    def play_music(self, filename: Optional[str] = None, loop: bool = True) -> bool:
        """
        Play background music
        
        Args:
            filename: Tên file nhạc (None = play current)
            loop: Loop nhạc hay không
            
        Returns:
            True nếu play thành công
        """
        try:
            if filename:
                if not self.load_music(filename):
                    return False
            
            if not self.music_loaded:
                print("⚠️  No music loaded")
                return False
            
            if self.music_enabled:
                loops = -1 if loop else 0
                pygame.mixer.music.play(loops)
                print(f"▶️  Playing music: {self.current_music}")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Failed to play music: {e}")
            return False
    
    def pause_music(self):
        """Pause background music"""
        try:
            pygame.mixer.music.pause()
            print("⏸️  Music paused")
        except Exception as e:
            print(f"⚠️  Could not pause music: {e}")
    
    def unpause_music(self):
        """Unpause background music"""
        try:
            pygame.mixer.music.unpause()
            print("▶️  Music resumed")
        except Exception as e:
            print(f"⚠️  Could not unpause music: {e}")
    
    def stop_music(self):
        """Stop background music"""
        try:
            pygame.mixer.music.stop()
            print("⏹️  Music stopped")
        except Exception as e:
            print(f"⚠️  Could not stop music: {e}")
    
    def toggle_music(self) -> bool:
        """
        Toggle music on/off
        
        Returns:
            New music state (True = on, False = off)
        """
        if self.music_enabled:
            self.pause_music()
            self.music_enabled = False
            print("🔇 Music OFF")
        else:
            self.unpause_music()
            self.music_enabled = True
            print("🔊 Music ON")
        
        return self.music_enabled
    
    def set_music_volume(self, volume: float):
        """
        Set music volume
        
        Args:
            volume: Volume (0.0 - 1.0)
        """
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
        print(f"🎚️  Music volume: {int(self.music_volume * 100)}%")
    
    # === SOUND EFFECT METHODS ===
    
    def load_sound(self, name: str, filename: str, sound_dir: str = '.') -> bool:
        """
        Load sound effect
        
        Args:
            name: Tên để reference sound (e.g., 'boom', 'click')
            filename: Tên file âm thanh
            sound_dir: Thư mục chứa sound
            
        Returns:
            True nếu load thành công
        """
        try:
            # Sử dụng get_resource_path cho PyInstaller
            sound_path = get_resource_path(os.path.join(sound_dir, filename))
            
            if not os.path.exists(sound_path):
                # Try parent directory
                parent_path = get_resource_path(filename)
                if os.path.exists(parent_path):
                    sound_path = parent_path
                else:
                    print(f"⚠️  Sound file not found: {filename}")
                    return False
            
            sound = pygame.mixer.Sound(sound_path)
            sound.set_volume(self.sfx_volume)
            self.sounds[name] = sound
            print(f"💥 Loaded sound: {name} ({filename})")
            return True
            
        except Exception as e:
            print(f"❌ Failed to load sound {name}: {e}")
            return False
    
    def play_sound(self, name: str, volume: Optional[float] = None) -> bool:
        """
        Play sound effect
        
        Args:
            name: Tên sound đã load
            volume: Volume override (None = use default)
            
        Returns:
            True nếu play thành công
        """
        if not self.sfx_enabled:
            return False
        
        if name not in self.sounds:
            print(f"⚠️  Sound not loaded: {name}")
            return False
        
        try:
            sound = self.sounds[name]
            if volume is not None:
                sound.set_volume(volume)
            sound.play()
            return True
        except Exception as e:
            print(f"❌ Failed to play sound {name}: {e}")
            return False
    
    def stop_sound(self, name: str):
        """Stop specific sound effect"""
        if name in self.sounds:
            self.sounds[name].stop()
    
    def stop_all_sounds(self):
        """Stop all sound effects"""
        for sound in self.sounds.values():
            sound.stop()
    
    def toggle_sfx(self) -> bool:
        """
        Toggle sound effects on/off
        
        Returns:
            New SFX state (True = on, False = off)
        """
        self.sfx_enabled = not self.sfx_enabled
        status = "ON" if self.sfx_enabled else "OFF"
        print(f"🔊 Sound Effects {status}")
        return self.sfx_enabled
    
    def set_sfx_volume(self, volume: float):
        """
        Set sound effects volume
        
        Args:
            volume: Volume (0.0 - 1.0)
        """
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.sfx_volume)
        print(f"🎚️  SFX volume: {int(self.sfx_volume * 100)}%")
    
    # === UTILITY METHODS ===
    
    def is_music_playing(self) -> bool:
        """Check if music is currently playing"""
        return pygame.mixer.music.get_busy()
    
    def get_music_state(self) -> Dict[str, any]:
        """
        Get current music state
        
        Returns:
            Dict with music info
        """
        return {
            'enabled': self.music_enabled,
            'loaded': self.music_loaded,
            'playing': self.is_music_playing(),
            'current': self.current_music,
            'volume': self.music_volume
        }
    
    def get_sfx_state(self) -> Dict[str, any]:
        """
        Get current SFX state
        
        Returns:
            Dict with SFX info
        """
        return {
            'enabled': self.sfx_enabled,
            'loaded_sounds': list(self.sounds.keys()),
            'volume': self.sfx_volume
        }
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            self.stop_music()
            self.stop_all_sounds()
            pygame.mixer.quit()
            print("🔇 Sound Manager cleaned up")
        except Exception as e:
            print(f"⚠️  Cleanup error: {e}")


# === CONVENIENCE FUNCTIONS ===

def create_game_sound_manager() -> SoundManager:
    """
    Tạo SoundManager với config mặc định cho game
    
    Returns:
        Configured SoundManager instance
    """
    manager = SoundManager(music_volume=0.15, sfx_volume=1.0)
    
    # All sounds now in 'sounds/' folder
    sound_dir = 'sounds'
    
    # Load sound effects
    manager.load_sound('boom', 'boom.mp3', sound_dir=sound_dir)
    manager.load_sound('reveal', 'mixkit-glass-break-with-hammer-thud-759.wav', sound_dir=sound_dir)
    manager.load_sound('sonar', 'sonar.wav', sound_dir=sound_dir)
    manager.load_sound('explosion', 'underwater-explosion.ogg', sound_dir=sound_dir)
    manager.load_sound('win', 'win.wav', sound_dir=sound_dir)
    manager.load_sound('lose', 'lose.wav', sound_dir=sound_dir)
    
    # Set individual volumes for each sound
    if 'boom' in manager.sounds:
        manager.sounds['boom'].set_volume(1.0)  # 100% - Loud and important!
    if 'reveal' in manager.sounds:
        manager.sounds['reveal'].set_volume(0.3)  # 30% - Subtle feedback
    if 'sonar' in manager.sounds:
        manager.sounds['sonar'].set_volume(0.4)  # 40% - Submarine ping
    if 'explosion' in manager.sounds:
        manager.sounds['explosion'].set_volume(0.8)  # 80% - Underwater boom
    if 'win' in manager.sounds:
        manager.sounds['win'].set_volume(0.7)  # 70% - Victory celebration!
    if 'lose' in manager.sounds:
        manager.sounds['lose'].set_volume(0.7)  # 70% - Defeat sound
    
    # Load NEW background music
    manager.load_music('background music.wav', music_dir='sounds')
    
    return manager