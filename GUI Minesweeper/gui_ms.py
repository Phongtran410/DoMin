from gui_user import User
from gui_menu import Menu
from gui_vs_mode import VSMode


def main():
    """Hàm chính - hiển thị menu và bắt đầu game dựa trên lựa chọn"""
    while True:
        # Hiển thị menu và nhận lựa chọn từ người dùng
        print("📋 Đang hiển thị menu...")
        menu = Menu()
        result = menu.run()
        
        # Giải nén kết quả (chế độ, độ khó)
        mode, difficulty = result if isinstance(result, tuple) else (result, None)
        print(f"✅ Đã chọn: chế độ={mode}, độ khó={difficulty}")
        
        if mode == 'quit' or mode is None:
            print("👋 Tạm biệt!")
            break
        
        elif mode == 'classic':
            # Chế độ Classic - người chơi tự chơi
            print("🎮 Đang khởi động Chế độ Classic...")
            try:
                if difficulty:
                    rows, cols, mine_spawn = difficulty['rows'], difficulty['cols'], difficulty['mines']
                    difficulty_name = difficulty.get('key', None)  # Lấy tên độ khó cho ranking
                    print(f"   Độ khó: {rows}x{cols}, {mine_spawn*100:.0f}% mìn ({difficulty_name})")
                    ms = User(rows, cols, mine_spawn, difficulty_name=difficulty_name)
                else:
                    ms = User(20, 30)  # Mặc định
                
                print("✅ Đã tạo User object, bắt đầu game...")
                ms.play()
                print("✅ Chế độ Classic kết thúc")
            except Exception as e:
                print(f"❌ Lỗi trong chế độ classic: {e}")
                import traceback
                traceback.print_exc()
        
        elif mode == 'solver':
            # Chế độ Solver - AI tự động chơi
            print("🤖 Đang khởi động Chế độ Solver...")
            try:
                if difficulty:
                    rows, cols, mine_spawn = difficulty['rows'], difficulty['cols'], difficulty['mines']
                    print(f"   Độ khó: {rows}x{cols}, {mine_spawn*100:.0f}% mìn")
                    ms = User(rows, cols, mine_spawn, color_scheme='solver')
                else:
                    ms = User(20, 30, color_scheme='solver')  # Mặc định
                
                print("✅ Đã tạo User object cho solver...")
                ms.play_solver_mode()
                print("✅ Chế độ Solver kết thúc")
            except Exception as e:
                print(f"❌ Lỗi trong chế độ solver: {e}")
                import traceback
                traceback.print_exc()
        
        elif mode == 'vs':
            # Chế độ VS - Player vs AI Solver
            print("🆚 Đang khởi động Chế độ VS...")
            try:
                if difficulty:
                    rows, cols, mine_spawn = difficulty['rows'], difficulty['cols'], difficulty['mines']
                    difficulty_level = difficulty.get('key', 'medium')
                    match_type = difficulty.get('match_type', 'best_of_3')
                    print(f"   Độ khó: {rows}x{cols}, {mine_spawn*100:.0f}% mìn ({difficulty_level})")
                    print(f"   Match type: {match_type}")
                    
                    vs_game = VSMode(rows, cols, mine_spawn, difficulty_level=difficulty_level, match_type=match_type)
                else:
                    vs_game = VSMode(12, 12, 0.15, difficulty_level='medium', match_type='best_of_3')
                
                print("✅ Đã tạo VSMode object, bắt đầu match...")
                vs_game.play_vs_mode()
                print("✅ Chế độ VS kết thúc")
            except Exception as e:
                print(f"❌ Lỗi trong chế độ VS: {e}")
                import traceback
                traceback.print_exc()
        
        elif mode == 'vs_load':
            # Load VS Mode save
            print("🆚 Đang load VS Mode save...")
            try:
                save_data = difficulty  # difficulty contains the save data
                rows = save_data.get('rows', 12)
                cols = save_data.get('cols', 12)
                mine_spawn = save_data.get('mine_spawn', 0.15)
                difficulty_level = save_data.get('difficulty_level', 'medium')
                match_type = save_data.get('match_type', 'best_of_3')
                
                vs_game = VSMode(rows, cols, mine_spawn, difficulty_level=difficulty_level, match_type=match_type)
                
                # Load save data into game
                if vs_game.load_vs_game(save_data):
                    print("✅ Đã load VS save, tiếp tục match...")
                    vs_game.play_vs_mode()
                else:
                    print("❌ Không thể load VS save")
                print("✅ Chế độ VS kết thúc")
            except Exception as e:
                print(f"❌ Lỗi khi load VS save: {e}")
                import traceback
                traceback.print_exc()
        
        # Tutorial được xử lý trong menu, sẽ trả về 'menu' để quay lại vòng lặp
    
    # Dọn dẹp pygame khi thoát
    print("🧹 Đang dọn dẹp...")
    try:
        import pygame
        pygame.quit()
    except:
        pass


if __name__ == '__main__':
    main()