"""
⏱️ Timer Module
Quản lý thời gian trong game

Features:
- Game timer với pause/resume
- Time formatting
- Best time tracking
- Elapsed time calculation
"""

import time
from typing import Optional, Tuple


class GameTimer:
    """
    Quản lý timer cho game
    
    Example:
        # Khởi tạo
        timer = GameTimer()
        
        # Start timer
        timer.start()
        
        # Get elapsed time
        elapsed = timer.get_elapsed()
        
        # Pause/resume
        timer.pause()
        timer.resume()
        
        # Format time
        formatted = timer.format_time()  # "01:23"
    """
    
    def __init__(self):
        """Khởi tạo timer"""
        self.start_time: Optional[float] = None
        self.elapsed_time: float = 0.0
        self.is_running: bool = False
        self.is_paused: bool = False
        self.pause_start: Optional[float] = None
        self.total_pause_time: float = 0.0
    
    def start(self):
        """Start timer"""
        if not self.is_running:
            self.start_time = time.time()
            self.elapsed_time = 0.0
            self.is_running = True
            self.is_paused = False
            self.total_pause_time = 0.0
            print("⏱️  Timer started")
    
    def stop(self):
        """Stop timer"""
        if self.is_running:
            self.elapsed_time = self.get_elapsed()
            self.is_running = False
            self.is_paused = False
            print(f"⏹️  Timer stopped at {self.format_time()}")
    
    def pause(self):
        """Pause timer"""
        if self.is_running and not self.is_paused:
            self.pause_start = time.time()
            self.is_paused = True
            print("⏸️  Timer paused")
    
    def resume(self):
        """Resume timer"""
        if self.is_running and self.is_paused:
            if self.pause_start:
                pause_duration = time.time() - self.pause_start
                self.total_pause_time += pause_duration
            self.is_paused = False
            self.pause_start = None
            print("▶️  Timer resumed")
    
    def reset(self):
        """Reset timer về 0"""
        self.start_time = None
        self.elapsed_time = 0.0
        self.is_running = False
        self.is_paused = False
        self.pause_start = None
        self.total_pause_time = 0.0
        print("🔄 Timer reset")
    
    def get_elapsed(self) -> float:
        """
        Lấy thời gian đã trôi qua (seconds)
        
        Returns:
            Elapsed time in seconds
        """
        if not self.is_running:
            return self.elapsed_time
        
        if self.is_paused:
            if self.pause_start and self.start_time:
                return (self.pause_start - self.start_time) - self.total_pause_time
            return self.elapsed_time
        
        if self.start_time:
            return (time.time() - self.start_time) - self.total_pause_time
        
        return 0.0
    
    def format_time(self, seconds: Optional[float] = None, 
                    show_hours: bool = False, 
                    show_milliseconds: bool = False) -> str:
        """
        Format time thành string
        
        Args:
            seconds: Seconds to format (None = use current elapsed)
            show_hours: Hiển thị giờ hay không
            show_milliseconds: Hiển thị milliseconds hay không
            
        Returns:
            Formatted time string
        """
        if seconds is None:
            seconds = self.get_elapsed()
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        if show_hours:
            if show_milliseconds:
                return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            if show_milliseconds:
                return f"{minutes:02d}:{secs:02d}.{millisecs:03d}"
            return f"{minutes:02d}:{secs:02d}"
    
    def get_time_components(self, seconds: Optional[float] = None) -> Tuple[int, int, int, int]:
        """
        Lấy các thành phần thời gian
        
        Args:
            seconds: Seconds to parse (None = use current elapsed)
            
        Returns:
            Tuple (hours, minutes, seconds, milliseconds)
        """
        if seconds is None:
            seconds = self.get_elapsed()
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return (hours, minutes, secs, millisecs)
    
    def set_elapsed(self, seconds: float):
        """
        Set elapsed time (dùng khi load game)
        
        Args:
            seconds: Elapsed time to set
        """
        self.elapsed_time = seconds
        if self.is_running and self.start_time:
            # Adjust start time để elapsed time đúng
            self.start_time = time.time() - seconds - self.total_pause_time
    
    def get_state(self) -> dict:
        """
        Lấy state hiện tại của timer
        
        Returns:
            Dict chứa timer state
        """
        return {
            'elapsed': self.get_elapsed(),
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'formatted': self.format_time()
        }


class BestTimeTracker:
    """
    Theo dõi best times cho các difficulty levels
    
    Example:
        tracker = BestTimeTracker()
        
        # Check if new best time
        if tracker.is_best_time('easy', 45.5):
            tracker.set_best_time('easy', 45.5, 'Player1')
        
        # Get best time
        best = tracker.get_best_time('easy')
    """
    
    def __init__(self):
        """Khởi tạo tracker"""
        self.best_times: dict = {
            'easy': None,
            'medium': None,
            'hard': None,
            'custom': None
        }
        self.best_players: dict = {
            'easy': None,
            'medium': None,
            'hard': None,
            'custom': None
        }
    
    def is_best_time(self, difficulty: str, time_seconds: float) -> bool:
        """
        Kiểm tra có phải best time không
        
        Args:
            difficulty: Difficulty level
            time_seconds: Time to check
            
        Returns:
            True nếu là best time
        """
        if difficulty not in self.best_times:
            return False
        
        current_best = self.best_times[difficulty]
        return current_best is None or time_seconds < current_best
    
    def set_best_time(self, difficulty: str, time_seconds: float, player_name: str = "Unknown"):
        """
        Set best time mới
        
        Args:
            difficulty: Difficulty level
            time_seconds: New best time
            player_name: Player name
        """
        if difficulty in self.best_times:
            self.best_times[difficulty] = time_seconds
            self.best_players[difficulty] = player_name
            print(f"🏆 New best time for {difficulty}: {time_seconds:.2f}s by {player_name}")
    
    def get_best_time(self, difficulty: str) -> Optional[float]:
        """
        Lấy best time
        
        Args:
            difficulty: Difficulty level
            
        Returns:
            Best time hoặc None
        """
        return self.best_times.get(difficulty)
    
    def get_best_player(self, difficulty: str) -> Optional[str]:
        """
        Lấy tên player có best time
        
        Args:
            difficulty: Difficulty level
            
        Returns:
            Player name hoặc None
        """
        return self.best_players.get(difficulty)
    
    def get_all_best_times(self) -> dict:
        """
        Lấy tất cả best times
        
        Returns:
            Dict với all best times
        """
        return {
            difficulty: {
                'time': self.best_times[difficulty],
                'player': self.best_players[difficulty]
            }
            for difficulty in self.best_times.keys()
        }
    
    def clear_best_time(self, difficulty: str):
        """Clear best time cho difficulty"""
        if difficulty in self.best_times:
            self.best_times[difficulty] = None
            self.best_players[difficulty] = None
            print(f"🗑️  Cleared best time for {difficulty}")
    
    def clear_all(self):
        """Clear tất cả best times"""
        for difficulty in self.best_times.keys():
            self.best_times[difficulty] = None
            self.best_players[difficulty] = None
        print("🗑️  Cleared all best times")


# === UTILITY FUNCTIONS ===

def format_seconds(seconds: float, show_hours: bool = False, 
                   show_milliseconds: bool = False) -> str:
    """
    Format seconds thành string (standalone function)
    
    Args:
        seconds: Seconds to format
        show_hours: Show hours
        show_milliseconds: Show milliseconds
        
    Returns:
        Formatted time string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds % 1) * 1000)
    
    if show_hours:
        if show_milliseconds:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        if show_milliseconds:
            return f"{minutes:02d}:{secs:02d}.{millisecs:03d}"
        return f"{minutes:02d}:{secs:02d}"


def parse_time_string(time_str: str) -> float:
    """
    Parse time string thành seconds
    
    Args:
        time_str: Time string (e.g., "01:23" or "01:23:45")
        
    Returns:
        Total seconds
    """
    parts = time_str.split(':')
    
    if len(parts) == 2:  # MM:SS
        minutes, seconds = map(int, parts)
        return minutes * 60 + seconds
    elif len(parts) == 3:  # HH:MM:SS
        hours, minutes, seconds = map(int, parts)
        return hours * 3600 + minutes * 60 + seconds
    else:
        raise ValueError(f"Invalid time format: {time_str}")