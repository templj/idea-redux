"""Desktop entry point for uv run idea-redux."""

import argparse
import sys
from importlib.metadata import version
from pathlib import Path

from PySide6.QtWidgets import QApplication

from .window import MainWindow


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect IDEA Spec measurements and scripts.")
    parser.add_argument(
        "path", nargs="?", type=Path, help="Recording (.dat) or experiment (.txt, .scr)"
    )
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName("IDEA Redux")
    app.setApplicationVersion(version("idea-redux"))
    window = MainWindow()
    window.show()
    if args.path is not None:
        if args.path.suffix.lower() in {".txt", ".scr"}:
            window.preview_script(args.path)
        else:
            window.open_recording(args.path)
    return app.exec()
