"""Lưu trữ các hằng số toàn cục được sử dụng trong tất cả các file Minesweeper"""

WIN_TITLE = 'Minesweeper 💣🧹'
FLAG_STR = '🚩'  # Emoji cờ đỏ
MINE_STR = '💣'  # Emoji bom

# == THUỘC TÍNH BẢNG ==
ROWS = 25
COLS = 40
# TODO: triển khai tùy chọn xác suất mìn vs số lượng mìn
MINE_SPAWN = 0.15  # xác suất xuất hiện mìn
# MINE_SPAWN = 99  # số lượng mìn

# == TRẠNG THÁI/MÀU CỦA Ô ==
"""Các dòng có dấu * là màu cũng được dùng để đại diện cho trạng thái
GRID_LINE: màu của đường kẻ giữa các ô
TILE_NUMBER: màu của số/chữ trên ô, tức màu chữ
REVEALED: màu của ô đã mở, tức màu nền                                      *
UNREVEALED: màu của ô chưa mở                                               *
MINE: màu của ô có mìn                                                      *?
FLAG: màu của ô chưa mở có cắm cờ                                           *
"""

# == HẰNG SỐ FRONTEND ==
WIN_HEIGHT = 900  # chiều cao cửa sổ
WAIT = 0.03  # đơn vị giây
SOLVER_WAIT = 0.05  # độ trễ hiệu ứng cho solver (tăng từ 0.002 để dễ theo dõi)
# TODO: thêm biến delay cho mỗi hiệu ứng solver (lake scan, grind chain, v.v.)

# == HẰNG SỐ BACKEND ==
ADJACENT_COORDS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
Coord = tuple[int, int]  # kiểu tùy chỉnh cho type hinting
