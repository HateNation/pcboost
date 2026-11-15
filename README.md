# PCBoost

Windows desktop utility for PC health overview, resource monitoring, Windows error log review, and temporary-file cleanup.

## Run from source

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Build the Windows application

```powershell
pyinstaller --noconfirm --clean .\PCBoost_fixed.spec
```

Run `dist\PCBoost_fixed\PCBoost_fixed.exe`. Keep its `_internal` folder beside the executable. The Tcl/Tk runtime files used by the spec are included in `_tcl_runtime`.
