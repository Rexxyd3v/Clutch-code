# Clutch Drop

A 2D arcade **Code Completion & Trivia** game playable with **Mouse**, **Keyboard**, or **Webcam Hand Tracking**.

## Download & Play (No Python / OpenCV Install Needed)

1. Go to the **Releases** page on GitHub and download `ClutchDrop.exe`.
2. Double-click `ClutchDrop.exe` to play!
   - All dependencies (`Python`, `Pygame`, `OpenCV`, `MediaPipe`, fonts, sounds, and default questions) are already bundled inside `ClutchDrop.exe`.
   - On first launch, `data/snippets.json`, `data/trivia.json`, and `data/highscores.json` are created next to `ClutchDrop.exe` so your custom questions, categories, and high scores are saved permanently.

## Features

- **2 Game Modes**:
  - **Code Completion**: Python, C/C++, Java, Arduino
  - **Trivia Game**: Math, Coding Languages, About TUP, Science, English
- **In-App Question & Category Editor**: Add, edit, or delete questions and categories directly inside the game (`EDIT QUESTIONS`).
- **3 Input Methods**:
  - **Mouse**: Click and drag option chips into the answer slot.
  - **Keyboard**: `1–4` to select a chip, `Enter` / `Space` to grab/drop, `Arrow` keys to scroll.
  - **Hand Tracking** *(optional webcam)*: Open palm to move cursor, closed fist to grab & drop.

## Building from Source

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r code_drop\requirements.txt pyinstaller

# Run from source
python code_drop\main.py

# Or build standalone ClutchDrop.exe
.\build_exe.ps1
```
