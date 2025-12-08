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
    PEEK_WIDTH = 60
    SOUND_WIDTH = 60
    
    # === BUTTON STYLES ===
    # Solver mode: ICON style (không có nền, hiển thị như ô board)
    # Classic mode: PUSHABLE_3D style (nút 3D bấm được)
    
    # Styles cho Solver mode
    EXIT_STYLE_SOLVER = ButtonStyle.ICON
    REFRESH_STYLE_SOLVER = ButtonStyle.ICON
    SAVE_STYLE_SOLVER = ButtonStyle.ICON
    HINT_STYLE_SOLVER = ButtonStyle.ICON
    PEEK_STYLE_SOLVER = ButtonStyle.ICON
    SOUND_STYLE_SOLVER = ButtonStyle.ICON
    
    # Styles cho Classic mode (3D Pushable)
    EXIT_STYLE_CLASSIC = ButtonStyle.PUSHABLE_RED
    REFRESH_STYLE_CLASSIC = ButtonStyle.PUSHABLE_GREEN
    SAVE_STYLE_CLASSIC = ButtonStyle.PUSHABLE_BLUE
    HINT_STYLE_CLASSIC = ButtonStyle.PUSHABLE_YELLOW
    PEEK_STYLE_CLASSIC = ButtonStyle.PUSHABLE_ORANGE
    SOUND_STYLE_CLASSIC = ButtonStyle.PUSHABLE_PURPLE
    
    # === BUTTON TEXTS ===
    EXIT_TEXT = ""     # Icon only
    REFRESH_TEXT = ""  # Icon only
    SAVE_TEXT = ""     # Icon only
    HINT_TEXT = ""     # Icon only
    PEEK_TEXT = ""     # Icon only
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
        
        # Chọn styles dựa trên color_scheme
        if color_scheme == 'classic':
            exit_style = cls.EXIT_STYLE_CLASSIC
            refresh_style = cls.REFRESH_STYLE_CLASSIC
            save_style = cls.SAVE_STYLE_CLASSIC
            hint_style = cls.HINT_STYLE_CLASSIC
            peek_style = cls.PEEK_STYLE_CLASSIC
            sound_style = cls.SOUND_STYLE_CLASSIC
        else:
            exit_style = cls.EXIT_STYLE_SOLVER
            refresh_style = cls.REFRESH_STYLE_SOLVER
            save_style = cls.SAVE_STYLE_SOLVER
            hint_style = cls.HINT_STYLE_SOLVER
            peek_style = cls.PEEK_STYLE_SOLVER
            sound_style = cls.SOUND_STYLE_SOLVER
        
        # === LEFT GROUP ===
        x = cls.LEFT_GROUP_X
        
        # Exit button
        positions['exit'] = {
            'x': x,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.EXIT_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.EXIT_TEXT,
            'style': exit_style
        }
        
        # Refresh button
        x += cls.EXIT_WIDTH + cls.BUTTON_SPACING
        positions['refresh'] = {
            'x': x,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.REFRESH_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.REFRESH_TEXT,
            'style': refresh_style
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
                'style': save_style
            }
            
            # Hint button
            x += cls.SAVE_WIDTH + cls.BUTTON_SPACING
            positions['hint'] = {
                'x': x,
                'y': cls.BUTTON_ROW_Y,
                'width': cls.HINT_WIDTH,
                'height': cls.BUTTON_HEIGHT,
                'text': cls.HINT_TEXT,
                'style': hint_style
            }
        
        # === RIGHT GROUP ===
        # Sound button (aligned to right)
        sound_x = window_width - cls.SOUND_WIDTH - cls.RIGHT_GROUP_X_OFFSET
        positions['sound'] = {
            'x': sound_x,
            'y': cls.BUTTON_ROW_Y,
            'width': cls.SOUND_WIDTH,
            'height': cls.BUTTON_HEIGHT,
            'text': cls.SOUND_TEXT,
            'style': sound_style
        }
        
        # Peek button (chỉ Classic mode) - đặt cạnh nút sound (bên trái)
        if color_scheme == 'classic':
            peek_x = sound_x - cls.PEEK_WIDTH - cls.BUTTON_SPACING
            positions['peek'] = {
                'x': peek_x,
                'y': cls.BUTTON_ROW_Y,
                'width': cls.PEEK_WIDTH,
                'height': cls.BUTTON_HEIGHT,
                'text': cls.PEEK_TEXT,
                'style': peek_style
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