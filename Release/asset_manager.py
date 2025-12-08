"""
Asset Manager - Lazy loading and caching for game assets
Tối ưu hóa startup time và memory usage
"""
import pygame
import os
from typing import Dict, Optional, Tuple
from path_helper import get_base_path, get_resource_path


class AssetManager:
    """Manages lazy loading and caching of images and sounds"""
    
    def __init__(self, base_dir: str = None):
        """Initialize asset manager
        
        Args:
            base_dir: Base directory for assets (default: script directory)
        """
        self.base_dir = base_dir or get_base_path()
        
        # Caches
        self._image_cache: Dict[str, pygame.Surface] = {}
        self._sound_cache: Dict[str, pygame.mixer.Sound] = {}
        self._font_cache: Dict[Tuple, pygame.font.Font] = {}
        
        # Stats
        self.load_count = 0
        self.cache_hit_count = 0
        
        # Preload essential assets
        self._preload_essential()
    
    def _preload_essential(self):
        """Preload only critical assets needed at startup"""
        essential_images = [
            ('images/cells/mine.png', (55, 55)),
            ('images/cells/flag.png', (55, 55)),
            ('images/faces/happy.png', (64, 64))
        ]
        
        for img_path, size in essential_images:
            try:
                self.get_image(img_path, size)
            except Exception as e:
                pass  # Skip if not found
        
        print(f"✅ AssetManager: Preloaded {len(self._image_cache)} essential assets")
    
    def get_image(self, path: str, size: Tuple[int, int] = None) -> Optional[pygame.Surface]:
        """Get image from cache or load it
        
        Args:
            path: Relative path to image (e.g., 'images/mine.png')
            size: Optional (width, height) to scale image
            
        Returns:
            pygame.Surface or None if failed
        """
        cache_key = f"{path}_{size}" if size else path
        
        # Return cached if available
        if cache_key in self._image_cache:
            self.cache_hit_count += 1
            return self._image_cache[cache_key]
        
        # Load image
        try:
            full_path = os.path.join(self.base_dir, path)
            
            # Try with double dots if not found
            if not os.path.exists(full_path):
                full_path = os.path.join(os.path.dirname(self.base_dir), path)
            
            if not os.path.exists(full_path):
                print(f"⚠️  Image not found: {path}")
                return None
            
            img = pygame.image.load(full_path)
            
            # Scale if requested
            if size:
                img = pygame.transform.scale(img, size)
            
            # Convert for faster blitting
            try:
                img = img.convert_alpha()
            except:
                img = img.convert()
            
            # Cache it
            self._image_cache[cache_key] = img
            self.load_count += 1
            
            return img
            
        except Exception as e:
            print(f"❌ Failed to load image {path}: {e}")
            return None
    
    def get_sound(self, path: str) -> Optional[pygame.mixer.Sound]:
        """Get sound from cache or load it
        
        Args:
            path: Relative path to sound file
            
        Returns:
            pygame.mixer.Sound or None if failed
        """
        if path in self._sound_cache:
            self.cache_hit_count += 1
            return self._sound_cache[path]
        
        try:
            full_path = os.path.join(self.base_dir, path)
            
            # Try with double dots if not found
            if not os.path.exists(full_path):
                full_path = os.path.join(os.path.dirname(self.base_dir), path)
            
            if not os.path.exists(full_path):
                print(f"⚠️  Sound not found: {path}")
                return None
            
            sound = pygame.mixer.Sound(full_path)
            self._sound_cache[path] = sound
            self.load_count += 1
            
            return sound
            
        except Exception as e:
            print(f"❌ Failed to load sound {path}: {e}")
            return None
    
    def get_font(self, name: str = None, size: int = 28) -> pygame.font.Font:
        """Get font from cache or load it
        
        Args:
            name: Font file name (None for default)
            size: Font size in pixels
            
        Returns:
            pygame.font.Font
        """
        cache_key = (name, size)
        
        if cache_key in self._font_cache:
            self.cache_hit_count += 1
            return self._font_cache[cache_key]
        
        try:
            if name:
                full_path = os.path.join(self.base_dir, 'Font', name)
                if os.path.exists(full_path):
                    font = pygame.font.Font(full_path, size)
                else:
                    font = pygame.font.Font(None, size)
            else:
                font = pygame.font.Font(None, size)
            
            self._font_cache[cache_key] = font
            self.load_count += 1
            return font
            
        except Exception as e:
            print(f"⚠️  Font error: {e}")
            return pygame.font.Font(None, size)
    
    def clear_cache(self):
        """Clear all cached assets to free memory"""
        self._image_cache.clear()
        self._sound_cache.clear()
        self._font_cache.clear()
        print("🧹 AssetManager: Cache cleared")
    
    def get_cache_stats(self) -> dict:
        """Get statistics about cached assets"""
        return {
            'images': len(self._image_cache),
            'sounds': len(self._sound_cache),
            'fonts': len(self._font_cache),
            'total_loads': self.load_count,
            'cache_hits': self.cache_hit_count,
            'hit_rate': f"{self.cache_hit_count / max(1, self.load_count + self.cache_hit_count) * 100:.1f}%"
        }
    
    def print_stats(self):
        """Print cache statistics"""
        stats = self.get_cache_stats()
        print("\n📊 AssetManager Statistics:")
        print(f"   Images cached: {stats['images']}")
        print(f"   Sounds cached: {stats['sounds']}")
        print(f"   Fonts cached: {stats['fonts']}")
        print(f"   Total loads: {stats['total_loads']}")
        print(f"   Cache hits: {stats['cache_hits']}")
        print(f"   Hit rate: {stats['hit_rate']}\n")


# Singleton instance (optional - for global access)
_asset_manager_instance = None

def get_asset_manager() -> AssetManager:
    """Get singleton AssetManager instance"""
    global _asset_manager_instance
    if _asset_manager_instance is None:
        _asset_manager_instance = AssetManager()
    return _asset_manager_instance
