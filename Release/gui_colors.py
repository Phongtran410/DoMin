# Thang màu xám
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (64, 64, 64)
LIGHT_GRAY = (128, 128, 128)
LIGHTER_GRAY = (155, 155, 155)
DARK_GRAY = (18, 18, 18)
DARK_GRAY2 = (100, 100, 100)
DARK_GRAY_LOSS = (46, 46, 46)

# Màu thuần
RED = (224, 20, 20)
ORANGE = (255, 165, 0)
DULL_ORANGE = (181, 125, 40)
GREEN = (60, 240, 90)
TURQUOISE = (49, 208, 232)
VIOLET = (195, 59, 219)

# Màu nhạt hơn
SOFT_ORANGE = (255, 179, 71)
YELLOW = (242, 252, 131)
GRAY_BLUE = (109, 139, 153)  # tương tự xanh nhạt nhưng có màu xám
SOFT_BLUE = (171, 215, 235)  # xanh nhạt đẹp
SKY_BLUE = (39, 128, 176)
CYAN = (131, 252, 224)  # xanh lơ nhạt
SOFT_PURPLE = (204, 124, 242)  # tím nhạt đẹp

# Màu tối hơn
REDDISH_BROWN = (120, 56, 13)
DARK_RED = (163, 18, 8)
DARK_RED_TINT = (70, 18, 18)
DARK_PURPLE = (69, 21, 117)
DARK_PURPLE2 = (81, 31, 130)

# Màu cho solver, TODO: thử làm sáng các tông màu hơn một chút
DARK_YELLOW_TINT = (70, 70, 18)  # đã duyệt nhưng chưa giải
DARK_YELLOW_TINT2 = (122, 122, 26)
YELLOW_TINT = (171, 171, 41)
DARK_GREEN_TINT = (18, 70, 18)  # ô đã giải hoàn toàn
DARK_GREEN_TINT2 = (22, 94, 22)
GREEN_TINT = (46, 158, 46)
DARK_PURPLE_TINT = (70, 24, 79)  # màu node hiện tại
DULL_BLUE = (27, 125, 158)  # lake scan, đang duyệt hồ
BORDER_BLUE = (8, 76, 99)  # tối hơn dull blue một chút
DULL_BLUE_LEADING = (33, 172, 219)

# ============ MÀU Ô (Chế độ Classic - Phong cách Bosung) ============
CELL_UNREVEALED_BG = (221, 221, 221)  # #ddd - xám nhạt, ô chưa mở
CELL_REVEALED_BG = (204, 204, 204)     # #ccc - xám đậm hơn, ô đã mở
CELL_EXPLODED_BG = (220, 30, 30)       # Đỏ tươi - bom đã nổ

# Màu viền 3D - Raised (ô chưa mở, nổi lên)
BORDER_HIGHLIGHT = (255, 255, 255)     # Trắng tinh - trên/trái
BORDER_HIGHLIGHT_LIGHT = (223, 223, 223)
BORDER_SHADOW = (64, 64, 64)           # Xám đậm - dưới/phải
BORDER_SHADOW_MEDIUM = (128, 128, 128)

# Màu viền 3D - Inset (ô đã mở, lõm xuống)
BORDER_INSET_SHADOW = (128, 128, 128)      # Trên/trái
BORDER_INSET_SHADOW_LIGHT = (160, 160, 160)
BORDER_INSET_HIGHLIGHT = (200, 200, 200)   # Dưới/phải
BORDER_INSET_HIGHLIGHT_LIGHT = (215, 215, 215)

# ============ MÀU CHẾ ĐỘ SOLVER ============
SOLVER_BORDER_REVEALED = (200, 200, 200)  # Viền ô đã mở
SOLVER_BORDER_LIGHT = (240, 245, 250)     # Viền sáng
SOLVER_BORDER_MEDIUM = (210, 220, 230)    # Viền trung bình
SOLVER_BORDER_DARK = (190, 200, 210)      # Viền tối
