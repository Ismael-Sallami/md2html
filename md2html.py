#!/usr/bin/env python3
"""Launcher, so `python3 md2html.py` keeps opening the window as it always did.

The code moved to src/md2html/: `core` for the conversion, `gui` for the window.

@author Ismael Sallami Moreno
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from md2html.gui import main  # noqa: E402

if __name__ == "__main__":
    main()
