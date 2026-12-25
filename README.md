# PCBoost

A Windows desktop app that shows the state of your PC, watches CPU and memory live, explains recent Windows errors and removes old temporary files.

Built with Python, CustomTkinter and psutil. The interface is in Russian.

<img src="docs/screenshot.png" alt="PCBoost main screen: health score 93 out of 100, memory, disk and temporary file stats" width="320">

## Features

- **Health score from 0 to 100**, based on memory use, free space on the system drive and the amount of temporary files.
- **Temp cleanup** that asks before deleting, only touches files older than 24 hours and skips files in use.
- **Live monitoring** with CPU and memory graphs for the last 60 seconds and the top 5 processes by memory.
- **Windows error log** for the last 7 days. Repeated errors are grouped, critical ones come first.

## Run from source

You need Windows and Python 3.10 or newer.

```powershell
git clone https://github.com/HateNation/pcboost.git
cd pcboost
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Build the app

```powershell
pyinstaller --noconfirm --clean PCBoost.spec
```

Run `dist\PCBoost\PCBoost.exe`. Keep the `_internal` folder next to it.

## Good to know

- Cleanup deletes files permanently, they do not go to the Recycle Bin.
- Only the current user's temporary folder is cleaned. System files and the registry are not changed.
- The score is a simple estimate, not a hardware test.

## Project structure

| File | What it does |
|---|---|
| `main.py` | Entry point |
| `gui.py` | Main window, score ring and cleanup |
| `monitor_view.py`, `errors_view.py` | Monitoring and error log tabs |
| `monitor.py` | CPU, memory, disk and process data |
| `errors.py` | Reads and groups Windows events through PowerShell |
| `cleaner.py` | Finds and removes old temporary files |
| `health.py` | Score calculation |
| `theme.py` | Colors and font |
