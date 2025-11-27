"""
Extract button graphics from Vecteezy UI asset
"""
from PIL import Image
import os

# Load the source image
img = Image.open('vecteezy_cartoon-set-of-wood-and-paper-game-ui-boards_21493612.jpg')
width, height = img.size

print(f"Image size: {width}x{height}")
print("Extracting buttons...")

# Create output directory
os.makedirs('GUI Minesweeper/ui_elements', exist_ok=True)

# Define button regions (approximate positions from image)
# Format: (name, x, y, width, height)
buttons = {
    # Top left panel - Menu buttons (blue buttons)
    'button_blue_long': (135, 163, 240, 55),      # PLAY button
    'button_blue_long_2': (135, 233, 240, 55),    # LEVELS button  
    'button_blue_long_3': (135, 303, 240, 55),    # CREDITS button
    'button_blue_long_4': (135, 363, 240, 55),    # SETTINGS button
    
    # Green buttons
    'button_green': (300, 75, 200, 65),           # MENU button (top)
    'button_green_accept': (620, 370, 145, 45),   # ACCEPT button
    'button_green_save': (1053, 370, 145, 45),    # SAVE button
    
    # Orange/brown headers
    'header_orange_quest': (595, 70, 240, 70),    # QUEST header
    'header_orange_settings': (1020, 70, 260, 70), # SETTINGS header
    'header_pink_map': (300, 500, 270, 70),       # MAP header
    'header_blue_credits': (930, 500, 280, 70),   # CREDITS header
    
    # Wooden frame (for use as background)
    'wooden_frame': (60, 60, 390, 405),           # Left panel wooden frame
    
    # Paper/parchment panels
    'parchment_panel': (495, 140, 395, 270),      # Quest parchment
    'map_panel': (65, 560, 590, 245),             # Map panel
    
    # UI elements
    'metal_corner': (60, 60, 60, 60),             # Metal corner piece
    'close_button': (410, 70, 50, 50),            # X close button
    
    # Sound buttons (from SETTINGS panel)
    'sound_on': (1095, 165, 50, 50),              # Speaker icon with sound waves
    'sound_off': (1233, 165, 50, 50),             # Speaker icon crossed out
}

# Extract and save each button
for name, (x, y, w, h) in buttons.items():
    # Crop the button
    button = img.crop((x, y, x + w, y + h))
    
    # Save as PNG with transparency support
    output_path = f'GUI Minesweeper/ui_elements/{name}.png'
    button.save(output_path, 'PNG')
    print(f"✅ Saved: {name}.png ({w}x{h})")

print("\n🎉 All buttons extracted!")
print("📁 Location: GUI Minesweeper/ui_elements/")
print("\n💡 Next steps:")
print("1. Review extracted buttons in ui_elements folder")
print("2. Use them in gui_menu.py to replace current buttons")
print("3. Adjust coordinates if needed for perfect extraction")

