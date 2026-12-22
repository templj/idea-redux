"""Desktop entry point for uv run idea-redux."""

import argparse
import sys
from importlib.metadata import version
from pathlib import Path

from PySide6.QtWidgets import QApplication

from .window import MainWindow


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect IDEA Spec measurements.")
    parser.add_argument("recording", nargs="?", type=Path, help="Legacy .dat recording")
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName("IDEA Redux")
    app.setApplicationVersion(version("idea-redux"))
    window = MainWindow()
    window.show()
    if args.recording is not None:
        window.open_recording(args.recording)
    return app.exec()
