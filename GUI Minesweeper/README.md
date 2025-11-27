# 💣 MINESWEEPER GAME

## 🚀 HOW TO RUN

### **MAIN FILE:**
```bash
python gui_ms.py
```
OR in PyCharm: Right-click `gui_ms.py` → Run

---

## 🎮 GAME MODES

### 1️⃣ **CLASSIC MODE**
- Play manually yourself
- Choose difficulty: **Easy** (9x9), **Medium** (16x16), **Hard** (16x30)
- High contrast colors
- Clear visual feedback

### 2️⃣ **SOLVER MODE**
- AI plays automatically using logic
- Choose difficulty: **Easy**, **Medium**, **Hard**
- When stuck, bot makes **smart guesses** near revealed area (frontier)
- Yellow highlight shows where bot is guessing
- Always plays until **WIN** or **LOSE** (clear result!)
- **Boom sound effect** when guessing a mine
- Soft pastel colors

### 3️⃣ **TUTORIAL**
- Learn game rules and controls

---

## 🎯 DIFFICULTY LEVELS

| Difficulty | Board Size | Mines | Mine % |
|-----------|-----------|-------|--------|
| **Easy** 🟢 | 9x9 | ~10 | 12% |
| **Medium** 🟡 | 16x16 | ~40 | 15% |
| **Hard** 🔴 | 16x30 | ~99 | 20% |

---

## ⌨️ CONTROLS

- **LEFT CLICK**: Reveal cell
- **RIGHT CLICK**: Place flag
- **MIDDLE CLICK**: Drag screen (for large boards)
- **MOUSE WHEEL**: Scroll board
- **R**: Reset game (replay same board)
- **N**: New game (generate new board)
- **M**: Toggle background music
- **ESC**: Return to menu

---

## 📁 FILE STRUCTURE

```
GUI Minesweeper/
├── gui_ms.py          ← MAIN FILE - RUN THIS!
├── gui_menu.py        ← Menu system
├── gui_user.py        ← User input handler
├── gui_solver.py      ← AI algorithm
├── gui_game.py        ← Game logic & rendering
├── gui_colors.py      ← Color definitions
├── constants.py       ← Constants
├── disjoint_set.py    ← Data structure
├── ptext.py           ← Text library
└── sounds/
    └── background.wav ← Background music
```

---

## 🎵 AUDIO

- **Background music**: `sounds/background.wav` (auto-play)
- **Bomb effect**: `boom.mp3` (in project root)
- If audio files missing, game still works (auto-skipped)

---

## 🎨 FEATURES

✅ **Main menu** with 3 game modes
✅ **Scrolling support** for large boards
✅ **Background music** with toggle
✅ **Sound effects** when hitting mines
✅ **Blinking animation** on game over
✅ **Custom cursor** (pickaxe icon)
✅ **2 color schemes** for each mode
✅ **AI Solver** with auto-play

---

## 💡 NOTES

- **Solver Mode**: Bot auto-guesses when stuck, plays until win/lose
- **Result**: Shows guess count and final result
- For large boards, use middle-click or mouse wheel to scroll
- **Language**: All UI in English to avoid font issues

---

**Have fun playing!** 🎉

