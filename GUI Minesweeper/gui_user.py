# Giao diện người dùng
import pygame
from gui_solver import Solver
from gui_colors import *
from constants import *

# Dev tools
from pprint import PrettyPrinter


pp = PrettyPrinter().pprint  # để debug


class User(Solver):
    """Class User - Xử lý GUI cho cả 2 chế độ Classic và Solver.
    
    Kế thừa: User → Solver → Minesweeper
    
    Các chế độ:
    - Chế độ Classic: Người chơi tự chơi (phương thức play())
    - Chế độ Solver: AI tự động chơi (phương thức play_solver_mode())
    
    Class cha Solver cung cấp thuật toán AI (solve_board()),
    còn class User thêm GUI và tương tác người dùng cho cả 2 chế độ.
    """

    def __init__(self, rows: int = ROWS, cols: int = COLS, mine_spawn: float or int = MINE_SPAWN, win_height: int = WIN_HEIGHT, win_title: str = WIN_TITLE, color_scheme: str = 'classic', difficulty_name: str = None):
        super().__init__(rows, cols, mine_spawn, win_height, win_title, color_scheme=color_scheme, difficulty_name=difficulty_name)
        # Không chặn mouse motion nữa - cần nó để scroll/drag
        # pygame.event.set_blocked(pygame.MOUSEMOTION)

    # =====================================================
    # CHẾ ĐỘ CLASSIC - NGƯỜI CHƠI TỰ CHƠI
    # =====================================================
    # Phần này chứa logic GUI và điều khiển cho chế độ Classic
    # nơi người dùng tự chơi game.
    # =====================================================
    
    def play(self):
        """Điểm vào của Chế độ Classic.
        
        Bắt đầu game bằng cách chạy hàm start() và update().
        Trả về khi người dùng thoát về menu.
        """
        # start() trả về True nếu game bắt đầu, False nếu người dùng thoát
        if self.start():
            self.update()

    def start(self):
        """Chế độ Classic - Vòng lặp khởi động.
        
        Chạy code khởi động cho game (vòng lặp đầu tiên của game).
        Chờ người dùng click đầu tiên để tạo vùng trống.
        Trả về True nếu game bắt đầu thành công, False nếu người dùng thoát.
        """
        self.draw()  # hiển thị bảng ban đầu
        running = True

        while running:

            for event in pygame.event.get():

                # nút đóng cửa sổ
                if event.type == pygame.QUIT:
                    print("🚪 Người dùng đóng cửa sổ - quay về menu")
                    self.auto_save_or_delete_on_exit()  # Tự động lưu hoặc xóa
                    running = False
                    break  # thoát event loop, không phải main loop

                # phím ESC - thoát về menu
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    print("⌨️  ESC được nhấn - quay về menu")
                    self.auto_save_or_delete_on_exit()  # Tự động lưu hoặc xóa
                    pygame.display.quit()
                    return False

                # click trái, mở ô
                # if pygame.mouse.get_pressed()[0]:
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Track mouse down for face animation
                    self.mouse_down = True
                    
                    # Kiểm tra click vào nút Exit - quay về menu
                    if self.is_click_on_exit_button(pygame.mouse.get_pos()):
                        print("🚪 Nút Exit được click - quay về menu")
                        self.auto_save_or_delete_on_exit()  # Tự động lưu hoặc xóa
                        pygame.display.quit()
                        return False  # Thoát về menu
                    
                    # Kiểm tra click vào nút Refresh - game mới
                    if self.is_click_on_refresh_button(pygame.mouse.get_pos()):
                        print("🔄 Nút Refresh được click - tạo bảng mới")
                        self.new_game()
                        self.draw()
                        continue
                    
                    # Kiểm tra click vào nút Save - lưu game
                    if self.is_click_on_save_button(pygame.mouse.get_pos()):
                        if self.save_game():
                            print("💾 Game saved successfully!")
                            # Show notification animation for 2 seconds
                            import time
                            start_notif = time.time()
                            while time.time() - start_notif < self.notification_duration:
                                # Keep drawing to show fade animation
                                self.draw()
                                pygame.time.wait(30)  # ~30 FPS
                        continue
                    
                    # Check if click is on Hint button - get hint
                    if self.is_click_on_hint_button(pygame.mouse.get_pos()):
                        print("💡 Getting hint...")
                        hint_node, hint_action = self.get_hint()
                        if hint_node:
                            # Hint found, will be displayed with blinking effect
                            action_text = "Flag" if hint_action == 'flag' else "Reveal"
                            self.show_notification(f"💡 {action_text} highlighted cell!")
                        # Draw to show hint highlight
                        self.draw()
                        continue
                    
                    # Kiểm tra click vào nút Sound - bật/tắt âm thanh
                    if self.is_click_on_sound_button(pygame.mouse.get_pos()):
                        self.toggle_music()
                        self._update_sound_button_icon()
                        print(f"🔊 Âm thanh: {'BẬT' if self.music_enabled else 'TẮT'}")
                        self.draw()  # Vẽ lại để cập nhật icon
                        continue
                    
                    # Check if click is on scrollbar - ignore if so
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if self.is_click_on_scrollbar(mouse_x, mouse_y):
                        continue
                    
                    # get position on window clicked and then get node at position
                    node = self.get_clicked_node()
                    if node is None:  # Click outside board
                        continue
                    self.first_drop = node.get_coord()  # save this coord as the first drop coord

                    # Only generate empty drop for NEW games, not loaded games
                    if not self.loaded_from_save:
                        node = self.generate_empty_drop(node)  # regen board until there's a zero under choice
                    
                    self.start_timer()  # Start timer on first reveal
                    self.reveal(node)  # reveals spot once the 0 is found
                    return True  # Game started successfully

        # User closed window during start - close display only
        pygame.display.quit()
        print("✅ Start cancelled by user")
        return False

    def update(self):
        """ Main function. """

        # main update loop
        running = True
        clock = pygame.time.Clock()  # For FPS control
        
        while running:

            for event in pygame.event.get():

                # window exit button
                if event.type == pygame.QUIT:
                    print("🚪 User closed window - returning to menu")
                    self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                    running = False
                    break  # breaks event loop, not main loop

                # ESC key - exit to menu
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    print("⌨️  ESC pressed - returning to menu")
                    self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                    pygame.display.quit()
                    running = False
                    break

                # mouse wheel scroll - chỉ khi có scrollbar
                elif event.type == pygame.MOUSEWHEEL:
                    # Chỉ scroll nếu thực sự có scrollbar
                    if self.scrollbar_showing:
                        scroll_amount = 30  # pixels per scroll
                        self.scroll(0, -event.y * scroll_amount)
                        self.draw()
                        print(f"🖱️  Mouse wheel: offset_y = {self.offset_y}")
                    else:
                        print(f"⚠️  Mouse wheel ignored (no scrollbar)")

                # mouse click
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Middle mouse button - start drag
                    if event.button == 2:
                        self.start_drag(pygame.mouse.get_pos())
                    
                    # left click, reveal tile
                    elif event.button == 1:#pygame.mouse.get_pressed()[0]:
                        # Check if click is on Exit button - return to menu
                        if self.is_click_on_exit_button(pygame.mouse.get_pos()):
                            print("🚪 Exit button clicked - returning to menu")
                            self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                            running = False
                            break
                        
                        # Check if click is on Refresh button - new game
                        if self.is_click_on_refresh_button(pygame.mouse.get_pos()):
                            print("🔄 Refresh button clicked - generating new board")
                            self.new_game()
                            self.draw()
                            continue
                        
                        # Check if click is on Save button - save game
                        if self.is_click_on_save_button(pygame.mouse.get_pos()):
                            if self.save_game():
                                print("💾 Game saved successfully!")
                                # Show notification animation for 2 seconds
                                import time
                                start_notif = time.time()
                                while time.time() - start_notif < self.notification_duration:
                                    # Keep drawing to show fade animation
                                    self.draw()
                                    pygame.time.wait(30)  # ~30 FPS
                            continue
                        
                        # Check if click is on Hint button - get hint
                        if self.is_click_on_hint_button(pygame.mouse.get_pos()):
                            print("💡 Getting hint...")
                            hint_node, hint_action = self.get_hint()
                            if hint_node:
                                # Hint found, will be displayed with blinking effect
                                action_text = "Flag" if hint_action == 'flag' else "Reveal"
                                self.show_notification(f"💡 {action_text} highlighted cell!")
                            # Draw to show hint highlight
                            self.draw()
                            continue
                        
                        # Kiểm tra click vào nút Sound - bật/tắt âm thanh
                        if self.is_click_on_sound_button(pygame.mouse.get_pos()):
                            self.toggle_music()
                            self._update_sound_button_icon()
                            print(f"🔊 Âm thanh: {'BẬT' if self.music_enabled else 'TẮT'}")
                            self.draw()  # Vẽ lại để cập nhật icon
                            continue
                        
                        # Check if click is on scrollbar - ignore if so
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        if self.is_click_on_scrollbar(mouse_x, mouse_y):
                            continue
                        
                        # get position on window clicked and then get node at position
                        node = self.get_clicked_node()
                        if node is None:  # Click outside board
                            continue

                        # sanitize input before trying to reveal
                        if node.state == self.LAKE:  # do nothing
                            pass
                        elif self.is_revealed_solver(node) and not node.is_empty():  # chord node
                            # chord returns false if you incorrectly flagged
                            chord_result = self.chord(node)
                            # lose if chord is wrong (flags were wrong)
                            if chord_result is False:
                                # Phát âm thanh boom khi chord sai! 💥
                                if hasattr(self, 'sound_manager') and self.sound_manager:
                                    self.sound_manager.play_sound('boom')
                                elif hasattr(self, 'boom_sound') and self.boom_sound is not None:
                                    self.boom_sound.play()
                                
                                self.stop_timer()  # Stop timer on loss
                                self.auto_save_or_delete_on_exit()  # Auto-delete completed game
                                self.level_order_loss(node)
                                pygame.event.clear()  # ignore events added during animation
                                should_quit = self.blink_all_mines_infinite()  # ⚡ Bom nhấp nháy!
                                if should_quit:
                                    running = False
                                    break
                                else:
                                    # User pressed R or clicked Refresh - new game
                                    self.new_game()
                                    self.draw()
                            # check if chord resulted in a win
                            elif self.is_win():
                                print("🎉 YOU WIN by chord!")
                                self.stop_timer()  # Stop timer on win
                                
                                self.auto_save_or_delete_on_exit()  # Auto-delete completed game
                                self.level_order_win(node)
                                # Don't clear events - ranking dialog needs them!
                        elif node.is_flagged():  # can't reveal flagged node
                            continue
                        elif node.is_mine():  # run lose procedure if node is a mine
                            # Start timer on first click (even if it's a mine)
                            if not self.game_started:
                                self.start_timer()
                            
                            # Mark this mine as the exploded one
                            node.exploded = True
                            node.reveal()  # reveal node (mine), without incrementing revealed count
                            
                            # Force face to change to 'dead' immediately
                            self._last_face_state = None  # Force re-random
                            self._game_over_face_set = False
                            
                            # Phát âm thanh boom khi trúng bom! 💥
                            if hasattr(self, 'sound_manager') and self.sound_manager:
                                self.sound_manager.play_sound('boom')
                            elif hasattr(self, 'boom_sound') and self.boom_sound is not None:
                                self.boom_sound.play()
                            
                            # 💥 Trigger explosion với screen shake
                            if hasattr(self, 'animation_manager') and self.animation_enabled:
                                screen_x = self.get_screen_x(node.x)
                                screen_y = self.get_screen_y(node.y)
                                self.animation_manager.trigger_explosion(
                                    screen_x, screen_y, self.cell_size,
                                    shake_intensity=25, shake_duration=0.5
                                )
                                # Run explosion animation
                                self._run_explosion_animation()
                            
                            # Pet sad on lose 🐱
                            if self.pet_enabled and hasattr(self, 'pet'):
                                self.pet.on_lose()
                            
                            self.update_revealed(node)  # update revealed mine
                            self.stop_timer()  # Stop timer on loss
                            self.auto_save_or_delete_on_exit()  # Auto-delete completed game
                            self.level_order_loss(node)  # Reveal all mines
                            should_quit = self.blink_all_mines_infinite()  # ⚡ TẤT CẢ bom nhấp nháy vô hạn!
                            if should_quit:
                                running = False
                                break
                            else:
                                # User pressed R or clicked Refresh - new game
                                self.new_game()
                                self.draw()
                        else:  # node is safe, reveal it
                            # avoids increasing revealed counter for already revealed by solver
                            if node.state in self.revealed_states:
                                continue
                            else:
                                # Start timer on first click after new game
                                if not self.game_started:
                                    self.start_timer()
                                
                                self.reveal(node)
                                if self.is_win():
                                    print("🎉 YOU WIN by revealing!")
                                    self.stop_timer()  # Stop timer on win
                                    
                                    self.auto_save_or_delete_on_exit()  # Auto-delete completed game
                                    self.level_order_win(node)
                                    pygame.event.clear()  # ignore events added during animation

                    # right click, flag tile
                    elif event.button == 3:#pygame.mouse.get_pressed()[2]:
                        # Check if click is on scrollbar - ignore if so
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        if self.is_click_on_scrollbar(mouse_x, mouse_y):
                            continue
                        
                        # get position on window clicked and then get node at position
                        node = self.get_clicked_node()
                        if node is None:  # Click outside board
                            continue

                        # sanitize input before trying to flag
                        if node.is_revealed():  # can't flag revealed node
                            continue
                        else:  # as long as it's not revealed, then run flag()
                            self.flag(node)  # toggle flag
                            
                            # Check if flagging all mines correctly results in win
                            if self.is_win():
                                print("🎉 YOU WIN by flagging all mines!")
                                self.stop_timer()  # Stop timer on win
                                
                                self.auto_save_or_delete_on_exit()  # Auto-delete completed game
                                self.level_order_win(node)
                                # Don't clear events - ranking dialog needs them!
                
                # mouse button up
                elif event.type == pygame.MOUSEBUTTONUP:
                    # Track mouse up for face animation (only if game not over)
                    if event.button == 1:  # Left button released
                        if not self.is_loss() and not self.is_win():
                            self.mouse_down = False
                    
                    if event.button == 2:  # Middle mouse button released
                        self.end_drag()
                
                # mouse motion - for dragging and hold effect
                elif event.type == pygame.MOUSEMOTION:
                    if self.dragging:
                        self.update_drag(pygame.mouse.get_pos())
                        self.draw()
                    else:
                        # Hold effect: keep face surprised when mouse held down over board
                        # This provides visual feedback similar to classic Minesweeper
                        mouse_pos = pygame.mouse.get_pos()
                        if pygame.mouse.get_pressed()[0]:  # Left button is pressed
                            # Check if mouse is over board area (not game over)
                            if not self.is_loss() and not self.is_win():
                                # Check if over a cell
                                if self.is_mouse_over_board(mouse_pos):
                                    self.mouse_down = True
                                    self.draw()  # Update to show surprised face

                # key press
                elif event.type == pygame.KEYDOWN:
                    # R, resets game but keeps same board
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.draw()

                    # N, starts new game so board is wiped
                    elif event.key == pygame.K_n:
                        self.new_game()
                        self.start()

                    # S, run solver
                    elif event.key == pygame.K_s:
                        self.solve_board()
                        # clear event queue after solving, this ignores buttons pressed during solve cycle
                        pygame.event.clear()

                        if self.is_win():
                            self.level_order_win(self.get_node(*self.first_drop))
                    
                    # M, toggle background music
                    elif event.key == pygame.K_m:
                        self.toggle_music()
                        self._update_sound_button_icon()

                    # else, some other key was pressed

            # Draw and update display every frame (for timer updates)
            self.draw()
            pygame.display.flip()
            clock.tick(30)  # 30 FPS

        # Game ended - close display only
        pygame.display.quit()
        print("✅ Game ended")
    
    # =====================================================
    # SOLVER MODE - AI AUTO-PLAY
    # =====================================================
    # This section contains GUI and control logic for Solver mode
    # where AI automatically plays the game.
    # TODO: Consider moving to gui_solver.py if it grows larger
    # =====================================================
    
    def play_solver_mode(self):
        """ Solver Mode - AI plays when user clicks START.
        
        GUI Flow:
        1. Show START button on task bar
        2. Wait for user to click START
        3. Run solver algorithm automatically
        4. Show win/loss result
        5. Wait for Refresh or Exit
        """
        import random
        
        # Display initial board
        self.draw()
        
        print("🤖 SOLVER MODE - Ready to play")
        print("   Click START button on task bar to begin, or ESC/EXIT to return to menu")
        
        # START button on task bar (right side, between hint/save and exit)
        start_button_width = 100
        start_button_height = 40
        # Position: after save button, before exit button
        start_button_x = self.actual_win_width - self.ui_frame_padding - 120 - start_button_width - 10
        start_button_y = self.ui_frame_padding + 12
        start_button_rect = pygame.Rect(start_button_x, start_button_y, start_button_width, start_button_height)
        
        # Wait for START button click
        waiting_for_start = True
        clock = pygame.time.Clock()
        
        while waiting_for_start:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    print("🚪 User closed window")
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        print("⌨️  ESC pressed")
                        return
                    elif event.key == pygame.K_r or event.key == pygame.K_n:
                        print("⌨️  R/N pressed - regenerating board")
                        # Regenerate board (but don't start solver yet)
                        self.new_game()
                        self.draw()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    # Check if START button clicked
                    if start_button_rect.collidepoint(mouse_pos):
                        print("▶️  START button clicked!")
                        waiting_for_start = False
                    # Check if EXIT button clicked
                    elif self.is_click_on_exit_button(mouse_pos):
                        print("🚪 Exit button clicked")
                        return
                    # Check if REFRESH button clicked
                    elif self.is_click_on_refresh_button(mouse_pos):
                        print("🔄 Refresh button clicked - regenerating board")
                        self.new_game()
                        self.draw()
                    # Kiểm tra click vào nút Sound
                    elif self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self._update_sound_button_icon()
                        print(f"🔊 Âm thanh: {'BẬT' if self.music_enabled else 'TẮT'}")
            
            # Redraw board with START button on task bar
            self.draw()
            
            # Draw START button on task bar (green, glowing)
            mouse_pos = pygame.mouse.get_pos()
            is_hovered = start_button_rect.collidepoint(mouse_pos)
            
            # Button background (3D effect, brighter if hovered)
            button_color = (80, 200, 80) if is_hovered else (60, 160, 60)
            shadow_color = (40, 100, 40) if is_hovered else (30, 80, 30)
            
            # Shadow (pressed effect when hovered)
            if is_hovered:
                shadow_rect = start_button_rect.copy()
                shadow_rect.y += 2
                pygame.draw.rect(self.window, shadow_color, shadow_rect, border_radius=8)
            
            # Main button
            pygame.draw.rect(self.window, button_color, start_button_rect, border_radius=8)
            pygame.draw.rect(self.window, (120, 255, 120), start_button_rect, width=3, border_radius=8)
            
            # Button text
            button_font = pygame.font.Font(None, 32)
            button_text = button_font.render("▶ START", True, WHITE)
            button_text_rect = button_text.get_rect(center=start_button_rect.center)
            self.window.blit(button_text, button_text_rect)
            
            # Draw info text in center
            info_font = pygame.font.Font(None, 28)
            info_text = info_font.render("Click START button to begin AI solver", True, (100, 100, 100))
            info_rect = info_text.get_rect(center=(self.actual_win_width // 2, self.actual_win_height // 2))
            self.window.blit(info_text, info_rect)
            
            pygame.display.flip()
            clock.tick(60)
        
        # User clicked START - begin solver
        print("🎯 Starting solver algorithm...")
        
        # Automatic first drop (random safe location)
        # Find a random position for first drop
        random_row = random.randint(0, self.rows - 1)
        random_col = random.randint(0, self.cols - 1)
        first_node = self.board[random_row][random_col]
        self.first_drop = first_node.get_coord()
        
        # Generate empty drop to ensure we start with a 0 cell (like classic mode)
        print(f"🎯 Generating empty drop at: {self.first_drop}")
        first_node = self.generate_empty_drop(first_node)  # Regenerate until there's a zero
        
        # Perform first drop (solver mode - no sound)
        self.reveal(first_node, play_sound=False)
        print(f"✅ First drop revealed, starting to solve...")
        self.draw()
        pygame.display.flip()
        
        # Show "AI is playing" panel
        self.draw()
        playing_panel_y = self.ui_top_bar + 5
        playing_panel_height = 50
        playing_panel_rect = pygame.Rect(self.ui_frame_padding + 10, playing_panel_y, 
                                         min(500, self.viewport_width - 20), playing_panel_height)
        
        overlay = pygame.Surface((playing_panel_rect.width, playing_panel_rect.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.window.blit(overlay, playing_panel_rect.topleft)
        pygame.draw.rect(self.window, (220, 140, 60), playing_panel_rect, 3, border_radius=10)
        
        font = pygame.font.Font(None, 28)
        text = font.render("🤖 AI is playing... Watch and learn!", True, (255, 220, 100))
        text_rect = text.get_rect(centerx=playing_panel_rect.centerx, centery=playing_panel_rect.centery)
        self.window.blit(text, text_rect)
        pygame.display.flip()
        
        # Delay trước khi solver bắt đầu để người xem chuẩn bị
        self.delay(2.0)  # Tăng từ 1.0 để có thời gian quan sát
        
        # Run solver automatically with guessing when stagnated
        print("🔍 Starting solver algorithm...")
        guess_count = 0
        max_guesses = 50  # Giới hạn số lần đoán để tránh vòng lặp vô hạn
        user_exited = False  # Flag to track if user wants to exit
        
        restart_solver = False  # Flag to restart solver with new board
        
        while not self.is_win() and not self.is_loss() and guess_count < max_guesses and not user_exited:
            # Check for exit events before each solver step
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    print("🚪 User closed window during solver")
                    self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                    user_exited = True
                    break
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        print("⌨️  ESC pressed during solver")
                        self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                        user_exited = True
                        break
                    elif event.key == pygame.K_r or event.key == pygame.K_n:
                        print("⌨️  R/N pressed during solver - restarting with new board")
                        restart_solver = True
                        break
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    if self.is_click_on_exit_button(mouse_pos):
                        print("🚪 Exit button clicked during solver")
                        self.auto_save_or_delete_on_exit()  # Auto-save progress or delete
                        user_exited = True
                        break
                    elif self.is_click_on_refresh_button(mouse_pos):
                        print("🔄 Refresh button clicked during solver - restarting with new board")
                        restart_solver = True
                        break
                    elif self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self._update_sound_button_icon()
                        print(f"🔊 Âm thanh: {'BẬT' if self.music_enabled else 'TẮT'}")
            
            if user_exited:
                break
            
            # Check if restart requested
            if restart_solver:
                print("🔄 Restarting solver with new board...")
                break
            
            # Run solver algorithm
            self.solve_board()
            
            # Redraw to show Exit button is still clickable
            self.draw()
            
            # Check if we won or lost
            if self.is_win():
                print(f"✅ SOLVER WON! (Made {guess_count} guesses)")
                break
            elif self.is_loss():
                print(f"💥 SOLVER LOST! Guessed a mine (Made {guess_count} guesses)")
                break
            
            # If stagnated, make a smart guess near revealed area (frontier)
            import random
            
            # Find frontier cells (unrevealed cells next to revealed cells)
            frontier_cells = []
            for node in self.loop_all_nodes():
                if node.state == self.UNREVEALED and node.state != self.FLAG:
                    # Check if any neighbor is revealed
                    neighbors = self.adjacent_nodes(node)
                    has_revealed_neighbor = any(
                        neighbor.state == self.REVEALED or neighbor.state in self.revealed_states
                        for neighbor in neighbors
                    )
                    if has_revealed_neighbor:
                        frontier_cells.append(node)
            
            # If no frontier cells, fallback to all unrevealed cells
            if not frontier_cells:
                frontier_cells = [
                    node for node in self.loop_all_nodes()
                    if node.state == self.UNREVEALED and node.state != self.FLAG
                ]
            
            if frontier_cells:
                # Smart guess from frontier
                guess_node = random.choice(frontier_cells)
                guess_count += 1
                
                # Highlight the chosen cell briefly before revealing
                original_state = guess_node.state
                guess_node.state = (255, 255, 100)  # Yellow highlight
                self.draw()
                self.delay(0.8)  # Tăng từ 0.3 để nhìn rõ ô được chọn
                guess_node.state = original_state
                
                print(f"🎲 Lần đoán #{guess_count}: Mở ô tại {guess_node.get_coord()} (có {len(frontier_cells)} lựa chọn)")
                
                # Reveal the guessed cell (solver mode - no sound)
                self.reveal(guess_node, play_sound=False)
                self.draw()
                self.delay(1.0)  # Tăng từ 0.5 để dễ theo dõi kết quả đoán
                
                # Check if hit a mine
                if guess_node.is_mine():
                    print(f"💥 GUESSED A MINE at {guess_node.get_coord()}!")
                    
                    # Play boom sound effect using SoundManager
                    if hasattr(self, 'sound_manager') and self.sound_manager:
                        self.sound_manager.play_sound('boom')
                    elif hasattr(self, 'boom_sound') and self.boom_sound is not None:
                        self.boom_sound.play()
                    
                    self.level_order_loss(guess_node)
                    should_quit = self.blink_all_mines_infinite()
                    if should_quit:
                        return
                    else:
                        # User pressed R or clicked Refresh - new game
                        self.new_game()
                        self.draw()
                    break
            else:
                # No more cells to guess (shouldn't happen)
                print("⚠️  No more cells to guess!")
                break
        
        # If user exited during solving, close immediately
        if user_exited:
            print("✅ User exited during solver")
            pygame.display.quit()
            return
        
        # If restart requested, restart with new board
        if restart_solver:
            print("🔄 Generating new board for solver...")
            self.new_game()
            self.draw()
            pygame.display.flip()
            pygame.time.wait(500)  # Brief pause to show new board
            # Recursively call play_solver_mode to restart
            return self.play_solver_mode()
        
        # Clear event queue after solving
        pygame.event.clear()
        
        # Show win animation if won
        if self.is_win():
            self.level_order_win(self.get_node(*self.first_drop))
            pygame.event.clear()
        
        # Draw final message
        final_font = pygame.font.Font(None, 48)
        if self.is_win():
            final_text = final_font.render(f"SOLVER WON! ({guess_count} guesses)", True, (0, 255, 0))
        elif self.is_loss():
            final_text = final_font.render(f"SOLVER LOST! ({guess_count} guesses)", True, (255, 50, 50))
        else:
            final_text = final_font.render(f"Max guesses reached ({guess_count})", True, (255, 165, 0))
        final_rect = final_text.get_rect(center=(self.actual_win_width // 2, self.actual_win_height // 2))
        self.window.blit(final_text, final_rect)
        pygame.display.flip()
        
        # Wait for user to exit or start new game
        print("\n👉 Press ESC/EXIT to return to menu, or R/N/REFRESH for new solver game")
        
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    print("🚪 User closed window")
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # Return to menu
                        print("↩️  Returning to menu...")
                        running = False
                    elif event.key == pygame.K_n or event.key == pygame.K_r:
                        # New solver game
                        print("🔄 Starting new solver game...")
                        self.new_game()
                        self.play_solver_mode()  # Recursive call for new game
                        running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    # Check if click is on Exit button
                    if self.is_click_on_exit_button(mouse_pos):
                        print("🚪 Exit button clicked - returning to menu")
                        running = False
                    # Check if click is on Refresh button
                    elif self.is_click_on_refresh_button(mouse_pos):
                        print("🔄 Refresh button clicked - starting new solver game")
                        self.new_game()
                        self.play_solver_mode()  # Recursive call for new game
                        running = False
                    # Kiểm tra click vào nút Sound
                    elif self.is_click_on_sound_button(mouse_pos):
                        self.toggle_music()
                        self._update_sound_button_icon()
                        print(f"🔊 Âm thanh: {'BẬT' if self.music_enabled else 'TẮT'}")
        
        # Don't quit pygame here - let main() handle it
        # Just close the display
        pygame.display.quit()
        print("✅ Solver mode ended")

def end_procedure(end_message):
    end_message()
    input()
    # TODO: need to make it where it just exits the input loop and you can only exit
    exit()

def win_message():
    print("""


               ===============
               == YOU WIN!! ==
               ===============

""")

def lose_message():
    print("""


               ===============
               == GAME OVER ==
               ===============

""")
