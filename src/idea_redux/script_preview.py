"""Read-only experiment preview. This view has no instrument connections."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QFileDialog,
    QMessageBox,
    QLabel,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QAbstractItemView,
)

from .experiment import Experiment
from .replay import ExportReader
from .run_view import RunView
from .simulator import simulate


class ScriptPreview(QDialog):
    def __init__(self, name: str, plan: Experiment, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Script preview — {name}")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(880, 550)
        self.setStyleSheet("""
            QDialog { background: #f2f5f8; }
            QTabWidget::pane, QTableWidget, QPlainTextEdit { background: white; color: #183149; }
            QTabBar::tab, QHeaderView::section { background: #e1eaf0; padding: 8px; }
            QTabBar::tab:selected { background: #007972; color: white; }
            QTableWidget { gridline-color: #d8e1e7; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(12)
        measurements = plan.measurements
        layout.addWidget(
            QLabel(
                f"{len(measurements):,} measurements   ·   {len(plan.steps):,} steps"
                f"   ·   {plan.wait_seconds:,f} s of explicit waits",
                objectName="title",
            )
        )
        layout.addWidget(
            QLabel("Preview only. No commands are sent and no data files are written.")
        )
        if plan.warnings:
            message = plan.warnings[0]
            if len(plan.warnings) > 1:
                message += f"\n{len(plan.warnings) - 1} more under Expanded steps."
            warning = QLabel(message)
            warning.setTextFormat(Qt.TextFormat.PlainText)
            warning.setWordWrap(True)
            warning.setStyleSheet("color: #994500; font-weight: 600;")
            layout.addWidget(warning)
        tabs = QTabWidget()
        layout.addWidget(tabs, 1)

        if measurements:
            headers = [
                "Protocol",
                "Trace",
                "Light IDs",
                "Loops",
                "Pulses per loop",
                "Save mode",
            ]
            table = QTableWidget(len(measurements), len(headers))
            table.setHorizontalHeaderLabels(headers)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            table.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.Stretch
            )
            table.horizontalHeader().setSectionResizeMode(
                4, QHeaderView.ResizeMode.Interactive
            )
            table.setColumnWidth(4, 200)
            for row, measurement in enumerate(measurements):
                values = (
                    str(measurement.protocol),
                    str(measurement.trace),
                    ", ".join(map(str, measurement.lights)),
                    str(len(measurement.pulse_counts)),
                    ", ".join(map(str, measurement.pulse_counts)),
                    measurement.save_mode,
                )
                for col, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    item.setToolTip(value)
                    table.setItem(row, col, item)
            tabs.addTab(table, "Measurements")

        listing = QPlainTextEdit()
        listing.setReadOnly(True)
        font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        listing.setStyleSheet(f"font-family: '{font.family()}'; padding: 6px;")
        listing.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        lines = [*plan.warnings, ""] if plan.warnings else []
        for index, step in enumerate(plan.steps, 1):
            args = f"({', '.join(step.arguments)})" if step.arguments else ""
            lines.append(f"{index:4}    {step.source:<26}  {step.name}{args}")
        listing.setPlainText("\n".join(lines))
        tabs.addTab(listing, "Expanded steps")
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        if measurements:
            for title, follow in [("Replay folder…", False), ("Monitor folder…", True)]:
                button = buttons.addButton(
                    title, QDialogButtonBox.ButtonRole.ActionRole
                )
                button.clicked.connect(
                    lambda checked=False, live=follow: self.open_run(plan, live)
                )
        layout.addWidget(buttons)

    def open_run(self, plan, follow):
        folder = QFileDialog.getExistingDirectory(
            self, "Choose a single experiment output folder"
        )
        if not folder:
            return
        try:
            reader = ExportReader(Path(folder), simulate(plan))
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot load experiment", str(exc))
            return
        RunView(reader, follow, self).open()
