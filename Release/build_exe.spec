# -*- mode: python ; coding: utf-8 -*-

import os

block_cipher = None

# Đường dẫn thư mục hiện tại
base_path = os.path.dirname(os.path.abspath(SPEC))

# Danh sách các file/thư mục cần đính kèm
datas = [
    ('sounds', 'sounds'),           # Thư mục âm thanh
    ('images', 'images'),           # Thư mục hình ảnh
    ('saves', 'saves'),             # Thư mục save game
    ('Font', 'Font'),               # Thư mục font
    ('icon', 'icon'),               # Thư mục icon
    ('img', 'img'),                 # Thư mục img
    ('ui_elements', 'ui_elements'), # UI elements
    ('Emotion Pack V 2.5', 'Emotion Pack V 2.5'),  # Face emotions
    ('refresh.gif', '.'),           # File gif
]

a = Analysis(
    ['gui_ms.py'],                  # File main
    pathex=[base_path],
    binaries=[],
    datas=datas,
    hiddenimports=['pygame', 'numpy'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='DoMinfinal',                   # Tên file exe
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                  # False = không hiện console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='minesweeper.png',                    # Icon file (có thể thay bằng đường dẫn đầy đủ)
)
