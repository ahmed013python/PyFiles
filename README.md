# PyFiles

A dark-mode, Python-themed file explorer built with Python and `customtkinter`.

## Features

- **Dark Python Theme:** Dark background (`#1E1E2E`), Python blue (`#3776AB`), and Python yellow (`#FFD43B`).
- **Terminal Path Bar:** Displays the current path with `>>>`.
- **Actions:** `mkdir()`, `sort_files()`, `find()` (background search), and `refresh()`.
- **Code Preview:** Syntax-highlighted preview for `.py`, `.json`, `.md`, `.txt`, and other text/code files via `pygments`.
- **Safe Delete:** Moves items to the Recycle Bin using `send2trash`.

## Run from Source

```bash
cd D:\PyFiles
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Build `.exe`

```bash
pyinstaller --noconfirm --onefile --windowed --collect-all customtkinter --name PyFiles main.py
```

Output is saved to `dist\PyFiles.exe`.
