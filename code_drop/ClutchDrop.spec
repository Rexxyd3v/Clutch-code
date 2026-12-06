# -*- mode: python ; coding: utf-8 -*-
import os
import mediapipe as _mp

_mp_dir = os.path.dirname(_mp.__file__)
_mp_hand_datas = [
    (os.path.join(_mp_dir, "modules", "hand_landmark"), os.path.join("mediapipe", "modules", "hand_landmark")),
    (os.path.join(_mp_dir, "modules", "palm_detection"), os.path.join("mediapipe", "modules", "palm_detection")),
]

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[],
    datas=[
        ("assets", "assets"),
        ("data", "data"),
    ] + _mp_hand_datas,
    hiddenimports=[
        "cv2",
        "pygame",
        "numpy",
        "mediapipe.python._framework_bindings",
        "mediapipe.python.solutions.hands",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "_tkinter",
        "matplotlib",
        "scipy",
        "pandas",
        "torch",
        "IPython",
        "pytest",
        "PIL",
        "pydoc",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ClutchDrop",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon="assets/images/app_icon.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ClutchDrop",
)
