# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

import _tkinter

# Tcl/Tk берём из установленного Python, поэтому хранить эти файлы в репозитории не нужно.
# base_prefix указывает на сам Python, даже если сборка идёт из .venv.
datas = []
if sys.platform == 'win32':
    tcl_root = Path(sys.base_prefix) / 'tcl'
    for source, target in (
        (tcl_root / f'tcl{_tkinter.TCL_VERSION}', '_tcl_data'),
        (tcl_root / f'tk{_tkinter.TK_VERSION}', '_tk_data'),
    ):
        if not source.is_dir():
            raise SystemExit(f'Tcl/Tk not found: {source}. Reinstall Python with the "tcl/tk and IDLE" option.')
        datas.append((str(source), target))

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=['tkinter', 'tkinter.ttk', 'tkinter.font', 'tkinter.filedialog', 'tkinter.constants'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PCBoost',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='PCBoost',
)
