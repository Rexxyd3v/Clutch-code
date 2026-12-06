"""
EXE-aware path helpers for bundled assets vs. writable user data.
"""

import os
import sys


def get_bundled_root() -> str:
    """Return the root directory where read-only bundled assets/data live."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_writable_data_dir() -> str:
    """Return the writable data directory (next to the .exe when frozen)."""
    if getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(sys.executable), "data")
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
