# -*- mode: python ; coding: utf-8 -*-
import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

raiz = Path(os.getcwd()).resolve()
entry = raiz / "LQO.py" if (raiz / "LQO.py").exists() else raiz / "main.py"
icono_path = raiz / "assets" / "icon.ico"
icono = str(icono_path) if icono_path.exists() else None

datas = []
assets_dir = raiz / "assets"
if assets_dir.exists():
    datas.append((str(assets_dir), "assets"))
elif (raiz / "icon.ico").exists():
    datas.append((str(raiz / "icon.ico"), "assets"))

hidden = [
    "PySide6.QtSvg",
    "PySide6.QtSvgWidgets",
    "rdkit",
    "rdkit.Chem",
    "rdkit.Chem.AllChem",
    "rdkit.Chem.Descriptors",
    "rdkit.Chem.Draw",
    "rdkit.Chem.Draw.rdMolDraw2D",
    "rdkit.Chem.inchi",
    "rdkit.Chem.rdMolDescriptors",
]
if entry.name == "main.py" and (raiz / "lqo").exists():
    hidden += collect_submodules("lqo")

a = Analysis(
    [str(entry)],
    pathex=[str(raiz)],
    binaries=[],
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="LQO",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon=icono,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="LQO",
)
