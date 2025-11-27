"""
🎨 Button Configuration Module
Cấu hình tập trung cho tất cả buttons trong game

Tách riêng config để dễ bảo trì và tùy chỉnh
"""

from modern_button import ButtonStyle


class ButtonConfig:
    """Cấu hình tập trung cho buttons"""
    
    # === BUTTON DIMENSIONS ===
    BUTTON_HEIGHT = 40
    BUTTON_SPACING = 10
    BUTTON_ROW_Y = 10
    
    # Button widths
    EXIT_WIDTH = 50
    REFRESH_WIDTH = 50
    SAVE_WIDTH = 60
    HINT_WIDTH = 60
    SOUND_WIDTH = 60
    
    # === BUTTON STYLES ===
    # All icon-only buttons dùng ICON style (không có nền, hiển thị như ô board)
    EXIT_STYLE = ButtonStyle.ICON
    REFRESH_STYLE = ButtonStyle.ICON
    SAVE_STYLE = ButtonStyle.ICON
    HINT_STYLE = ButtonStyle.ICON
    SOUND_STYLE = ButtonStyle.ICON
    
    # === BUTTON TEXTS ===
    EXIT_TEXT = ""     # Icon only
    REFRESH_TEXT = ""  # Icon only
    SAVE_TEXT = ""     # Icon only
    HINT_TEXT = ""     # Icon only
    SOUND_TEXT = ""    # Icon only
    
    # === LAYOUT GROUPS ===
    LEFT_GROUP_X = 15  # Exit, Refresh
    CENTER_GROUP_X_OFFSET = 30  # Offset from left group
    RIGHT_GROUP_X_OFFSET = 15  # Offset from right edge
    
    @classmethod
    def calculate_positions(cls, window_width: int, color_scheme: str = 'classic'):
        """
        Tính toán vị trí tất cả buttons dựa trên window width
        
        Args:
            window_width: Chiều rộng cửa sổ
            color_scheme: 'classic' hoặc 'solver'
            
        Returns:
            Dict chứa config cho từng button
        """
        positions = {}
        
        # === LEFT GROUP ===
        x = cls.LEFT_GROUP_X
        
        # Exit button
        positions['exit'] = {
            'x': x,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.EXIT_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.EXIT_TEXT,
            'style': cls.EXIT_STYLE
        }
        
        # Refresh button
        x += cls.EXIT_WIDTH + cls.BUTTON_SPACING
        positions['refresh'] = {
            'x': x,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.REFRESH_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.REFRESH_TEXT,
            'style': cls.REFRESH_STYLE
        }
        
        # === CENTER GROUP (chỉ Classic mode) ===
        if color_scheme == 'classic':
            x += cls.REFRESH_WIDTH + cls.CENTER_GROUP_X_OFFSET
            
            # Save button
            positions['save'] = {
                'x': x,
                'y': cls.BUTTON_ROW_Y,
                'width': cls.SAVE_WIDTH,
                'height': cls.BUTTON_HEIGHT,
                'text': cls.SAVE_TEXT,
                'style': cls.SAVE_STYLE
            }
            
            # Hint button
            x += cls.SAVE_WIDTH + cls.BUTTON_SPACING
            positions['hint'] = {
                'x': x,
                'y': cls.BUTTON_ROW_Y,
                'width': cls.HINT_WIDTH,
                'height': cls.BUTTON_HEIGHT,
                'text': cls.HINT_TEXT,
                'style': cls.HINT_STYLE
            }
        
        # === RIGHT GROUP ===
        # Sound button (aligned to right)
        positions['sound'] = {
            'x': window_width - cls.SOUND_WIDTH - cls.RIGHT_GROUP_X_OFFSET,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.SOUND_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.SOUND_TEXT,
            'style': cls.SOUND_STYLE
        }
        
        return positions


class InfoBarConfig:
    """Cấu hình cho info bar (hàng thông tin)"""
    
    INFO_ROW_Y = 60
    INFO_FONT_SIZE = 32
    INFO_SPACING = 100
    INFO_ICON_OFFSET = 35
    
    # Colors
    INFO_TEXT_COLOR = (255, 255, 255)
    
    @classmethod
    def get_positions(cls, start_x: int = 15):
        """
        Lấy vị trí các thành phần info bar
        
        Args:
            start_x: Vị trí bắt đầu từ bên trái
            
        Returns:
            Dict chứa vị trí mines counter và timer
        """
        return {
            'mines': {
                'x': start_x,
                'y': cls.INFO_ROW_Y
            },
            'timer': {
                'x': start_x + cls.INFO_SPACING,
                'y': cls.INFO_ROW_Y
            }
        }


class TitleConfig:
    """Cấu hình cho title text"""
    
    TITLE_FONT_SIZE = 56
    TITLE_Y_OFFSET = 7
    
    # Classic mode colors
    CLASSIC_SHADOW = (80, 40, 0)
    CLASSIC_OUTLINE = (120, 60, 20)
    CLASSIC_MAIN = (255, 255, 150)
    CLASSIC_HIGHLIGHT = (255, 255, 255)
    
    # Solver mode colors
    SOLVER_SHADOW = (60, 20, 10)
    SOLVER_OUTLINE = (100, 40, 20)
    SOLVER_MAIN = (255, 200, 120)
    SOLVER_HIGHLIGHT = (255, 240, 200)
    
    @classmethod
    def get_colors(cls, color_scheme: str = 'classic'):
        """
        Lấy bộ màu cho title theo color scheme
        
        Args:
            color_scheme: 'classic' hoặc 'solver'
            
        Returns:
            Dict chứa các màu
        """
        if color_scheme == 'classic':
            return {
                'shadow': cls.CLASSIC_SHADOW,
                'outline': cls.CLASSIC_OUTLINE,
                'main': cls.CLASSIC_MAIN,
                'highlight': cls.CLASSIC_HIGHLIGHT
            }
        else:
            return {
                'shadow': cls.SOLVER_SHADOW,
                'outline': cls.SOLVER_OUTLINE,
                'main': cls.SOLVER_MAIN,
                'highlight': cls.SOLVER_HIGHLIGHT
            }