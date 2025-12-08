"""
Path Helper - Hỗ trợ đường dẫn cho PyInstaller
Giải quyết vấn đề đường dẫn khi chạy từ file .exe
"""
import sys
import os


def get_base_path():
    """
    Lấy đường dẫn gốc của ứng dụng.
    - Khi chạy từ .exe: trả về thư mục tạm của PyInstaller (_MEIPASS)
    - Khi chạy từ script: trả về thư mục chứa script
    """
    if getattr(sys, 'frozen', False):
        # Đang chạy từ file .exe (PyInstaller bundled)
        return sys._MEIPASS
    else:
        # Đang chạy từ script Python
        return os.path.dirname(os.path.abspath(__file__))


def get_resource_path(relative_path):
    """
    Lấy đường dẫn tuyệt đối đến resource.
    
    Args:
        relative_path: Đường dẫn tương đối (vd: 'sounds/boom.mp3')
        
    Returns:
        Đường dẫn tuyệt đối đến file
    """
    base = get_base_path()
    return os.path.join(base, relative_path)


def resource_exists(relative_path):
    """Kiểm tra xem resource có tồn tại không"""
    return os.path.exists(get_resource_path(relative_path))


# Base path singleton
BASE_PATH = get_base_path()
