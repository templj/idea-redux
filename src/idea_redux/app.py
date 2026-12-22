"""Desktop entry point for uv run idea-redux."""

import sys
from importlib.metadata import version

from PySide6.QtWidgets import QApplication

from .window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("IDEA Redux")
    app.setApplicationVersion(version("idea-redux"))
    window = MainWindow()
    window.show()
    return app.exec()
