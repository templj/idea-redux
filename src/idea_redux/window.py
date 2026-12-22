"""Desktop workspace for recorded and simulated measurements."""

from pathlib import Path

from PySide6.QtCore import QElapsedTimer, QPointF, QSignalBlocker, QTimer, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
import pyqtgraph as pg

from .demo import DURATION_S, RATE_HZ, example_signals
from .legacy import Trace, load_traces
from .script_preview import ScriptPreview
from .scripting.legacy import load_script

SAMPLE = "#007f79"
REFERENCE = "#cc691b"
DELTA = "#7053af"

STYLE = """
QWidget { color: #183149; font-size: 14px; }
QWidget#workspace { background: #f2f5f8; }
QWidget#header { background: #112d42; }
QLabel#brand { color: white; font-size: 21px; font-weight: 700; }
QLabel#mode { color: #a4f1de; background: #1b4855; border-radius: 12px;
              padding: 5px 12px; font-size: 12px; font-weight: 600; }
QLabel#title { font-weight: 600; font-size: 19px; }
QLabel#detail { color: #536a7c; font-size: 13px; }
QWidget#panel { background: white; border: 1px solid #d8e1e7; border-radius: 10px; }
QPushButton { padding: 8px 16px; border-radius: 6px; background: white;
              border: 1px solid #cbd7df; font-weight: 600; }
QPushButton:hover { background: #e6eef2; }
QPushButton:pressed { background: #d6e3e9; }
QPushButton#play { color: white; background: #007972; border-color: #007972; }
QPushButton#play:hover { background: #00645f; }
QPushButton#open { color: white; background: #24465b; border-color: #527083; }
QPushButton#open:hover { background: #365c71; }
QComboBox { background: white; border: 1px solid #cbd7df; border-radius: 6px;
            padding: 8px; min-width: 90px; }
QComboBox QAbstractItemView { background: white; selection-background-color: #007972;
                              selection-color: white; }
QPushButton:focus { border-color: #469cdb; }
QPushButton:disabled { color: #8696a4; background: #edf1f4; }
"""


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("IDEA Redux")
        self.resize(1000, 640)
        self.setMinimumSize(720, 460)
        self.setStyleSheet(STYLE)
        self.traces: list[Trace] = []
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.setInterval(33)
        self.timer.timeout.connect(self._advance)

        workspace = QWidget(objectName="workspace")
        self.setCentralWidget(workspace)
        layout = QVBoxLayout(workspace)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QWidget(objectName="header")
        bar = QHBoxLayout(header)
        bar.setContentsMargins(24, 14, 24, 14)
        bar.addWidget(QLabel("IDEA Redux", objectName="brand"))
        bar.addStretch()
        self.mode = QLabel(objectName="mode")
        bar.addWidget(self.mode)
        self.script_button = QPushButton("Preview script…", objectName="open")
        self.script_button.clicked.connect(self.choose_script)
        bar.addWidget(self.script_button)
        self.open_button = QPushButton("Open .dat…", objectName="open")
        self.open_button.setShortcut(QKeySequence.StandardKey.Open)
        self.open_button.clicked.connect(self.choose_file)
        bar.addWidget(self.open_button)
        layout.addWidget(header)

        body = QVBoxLayout()
        layout.addLayout(body, 1)
        body.setContentsMargins(24, 20, 24, 16)
        body.setSpacing(16)
        controls = QHBoxLayout()
        body.addLayout(controls)
        heading = QVBoxLayout()
        heading.setSpacing(3)
        self.title = QLabel(objectName="title")
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.title.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        heading.addWidget(self.title)
        self.status = QLabel(objectName="detail")
        heading.addWidget(self.status)
        controls.addLayout(heading, 1)
        self.light = QComboBox()
        self.light.setAccessibleName("Measuring light")
        self.light.currentIndexChanged.connect(self._show_trace)
        controls.addWidget(self.light)
        self.signal = QComboBox()
        self.signal.addItems(["Both voltages", "Sample", "Reference", "Stored delta"])
        self.signal.setAccessibleName("Signal to plot")
        self.signal.currentIndexChanged.connect(self._show_trace)
        controls.addWidget(self.signal)
        self.back = QPushButton("Simulation")
        self.back.clicked.connect(self.reset)
        controls.addWidget(self.back)
        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self.reset)
        controls.addWidget(self.reset_button)
        self.play_button = QPushButton(objectName="play")
        self.play_button.clicked.connect(self.toggle_playback)
        controls.addWidget(self.play_button)

        panel = QWidget(objectName="panel")
        body.addWidget(panel, 1)
        chart = QVBoxLayout(panel)
        chart.setContentsMargins(16, 14, 16, 12)
        legend = QHBoxLayout()
        chart.addLayout(legend)
        self.readout = QLabel()
        legend.addWidget(self.readout)
        legend.addStretch()
        fit = QPushButton("Fit view")
        fit.clicked.connect(self.fit_view)
        legend.addWidget(fit)

        self.plot = pg.PlotWidget(background="white", menuEnabled=False)
        chart.addWidget(self.plot, 1)
        self.plot.hideButtons()
        self.plot.setLabel("bottom", "Time", units="s")
        self.plot.setLabel("left", "Voltage", units="V")
        for side in ("bottom", "left"):
            axis = self.plot.getAxis(side)
            axis.setPen("#a0b0bf")
            axis.setTextPen("#445c70")
        self.plot.showGrid(x=True, y=True, alpha=0.22)
        self.sample_line = self.plot.plot(pen=pg.mkPen(SAMPLE, width=2), antialias=True)
        self.reference_line = self.plot.plot(pen=pg.mkPen(REFERENCE, width=2), antialias=True)
        self.delta_line = self.plot.plot(pen=pg.mkPen(DELTA, width=2), antialias=True)
        self.cursor = pg.InfiniteLine(angle=90, pen=pg.mkPen("#758899", style=Qt.PenStyle.DashLine))
        self.plot.addItem(self.cursor, ignoreBounds=True)
        self.plot.scene().sigMouseMoved.connect(self._inspect)
        footer = QHBoxLayout()
        footer.addWidget(QLabel("Hover to inspect   ·   Scroll to zoom   ·   Drag to pan", objectName="detail"))
        footer.addStretch()
        self.source = QLabel(objectName="detail")
        footer.addWidget(self.source)
        body.addLayout(footer)
        self.reset()

    def choose_script(self) -> None:
        name, _ = QFileDialog.getOpenFileName(
            self, "Preview legacy experiment", "", "IDEA Spec scripts (*.txt *.scr *.TXT *.SCR)"
        )
        if name:
            self.preview_script(Path(name))

    def preview_script(self, path: Path) -> None:
        try:
            plan = load_script(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Cannot preview script", str(exc))
            return
        ScriptPreview(path.name, plan, self).open()

    def choose_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(
            self, "Open IDEA Spec recording", "", "IDEA Spec recordings (*.dat *.DAT)"
        )
        if name:
            self.open_recording(Path(name))

    def open_recording(self, path: Path) -> None:
        try:
            traces = load_traces(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Cannot open recording", f"{path.name}\n\n{exc}")
            return

        self.timer.stop()
        self.traces = traces
        self._set_recording_mode(True)
        self.title.setText(path.name)
        self.title.setToolTip(str(path))
        with QSignalBlocker(self.light), QSignalBlocker(self.signal):
            self.light.clear()
            self.signal.setCurrentIndex(0)
            self.light.addItems([f"Light {i + 1}" for i in range(len(traces))])
        self.light.setEnabled(len(traces) > 1)
        self._show_trace()

    def _set_recording_mode(self, recording: bool) -> None:
        for widget in (self.light, self.signal, self.back):
            widget.setVisible(recording)
        self.play_button.setVisible(not recording)
        self.reset_button.setVisible(not recording)
        self.mode.setText("Recording" if recording else "Simulation mode")
        self.source.setText("Read-only recording" if recording else "Simulated data only")

    def _show_trace(self) -> None:
        if not self.traces or self.light.currentIndex() < 0:
            return
        trace = self.traces[self.light.currentIndex()]
        self.time = trace.time
        self.index = len(self.time) - 1
        self.status.setText(
            f"{len(self.time):,} points   ·   {self.time[0]:g} – {self.time[-1]:g} s"
        )
        selection = self.signal.currentText()
        if selection == "Stored delta":
            self.plot.setLabel("left", "Stored delta", units="")
        else:
            self.plot.setLabel("left", "Voltage", units="V")
        self.channels = []
        for line, label, color, values, unit in (
            (self.sample_line, "Sample", SAMPLE, trace.sample, " V"),
            (self.reference_line, "Reference", REFERENCE, trace.reference, " V"),
            (self.delta_line, "Stored delta", DELTA, trace.delta, ""),
        ):
            if selection == label or (selection == "Both voltages" and line is not self.delta_line):
                line.setData(trace.time, values)
                self.channels.append((label, color, values, unit))
            else:
                line.clear()
        self._read_values(self.index)
        self.fit_view()

    def fit_view(self) -> None:
        self.cursor.hide()
        if self.traces:
            self.plot.autoRange(padding=0.05)
        else:
            self.plot.setRange(xRange=(0, DURATION_S), yRange=(0.1, 1.0), padding=0)

    def reset(self) -> None:
        self.timer.stop()
        self.traces = []
        self._set_recording_mode(False)
        self.title.setText("Detector signals")
        self.title.setToolTip("")
        self.plot.setLabel("left", "Voltage", units="V")
        self.delta_line.clear()
        self.time, self.sample, self.reference = example_signals()
        self.channels = [
            ("Sample", SAMPLE, self.sample, " V"),
            ("Reference", REFERENCE, self.reference, " V"),
        ]
        self.fit_view()
        self._display(len(self.time) - 1, "Preview")
        self.play_button.setText("Run simulation")
        self.reset_button.setEnabled(False)

    def toggle_playback(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
            self._display(self.index, "Paused")
            self.play_button.setText("Resume")
            return

        self.start_index = self.index
        if self.index == len(self.time) - 1:
            self.start_index = 0
            self.fit_view()
        self._display(self.start_index, "Running")
        self.clock.start()
        self.timer.start()
        self.reset_button.setEnabled(True)
        self.play_button.setText("Pause")

    def _advance(self) -> None:
        # Derive the frame from elapsed time so a slow repaint cannot delay the trace.
        index = self.start_index + self.clock.elapsed() * RATE_HZ // 1000
        if index >= len(self.time) - 1:
            self.timer.stop()
            self._display(len(self.time) - 1, "Complete")
            self.play_button.setText("Run again")
        else:
            self._display(index, "Running")

    def _display(self, index: int, state: str) -> None:
        self.index = index
        duration = f"{DURATION_S} s"
        if index < len(self.time) - 1:
            duration = f"{self.time[index]:.2f} s of {duration}"
        self.status.setText(f"{state}   ·   {duration}   ·   {RATE_HZ} Hz")
        for line, values in ((self.sample_line, self.sample), (self.reference_line, self.reference)):
            line.setData(self.time[: index + 1], values[: index + 1])
        self.cursor.hide()
        self._read_values(index)

    def _inspect(self, position: QPointF) -> None:
        if self.timer.isActive():
            return
        view = self.plot.getViewBox()
        time = view.mapSceneToView(position).x()
        if view.sceneBoundingRect().contains(position) and self.time[0] <= time <= self.time[self.index]:
            index = int(self.time.searchsorted(time))
            if index and time - self.time[index - 1] < self.time[index] - time:
                index -= 1
            self.cursor.setPos(self.time[index])
            self.cursor.show()
            self._read_values(index)
        else:
            self.cursor.hide()
            self._read_values(self.index)

    def _read_values(self, index: int) -> None:
        precision = ".6g" if self.traces else ".3f"
        labels = [
            f'<b style="color:{color}">● {label}</b> &nbsp;{values[index]:{precision}}{unit}'
            for label, color, values, unit in self.channels
        ]
        labels.append(f"{self.time[index]:.7g} s")
        self.readout.setText(" &nbsp;&nbsp;&nbsp; ".join(labels))
