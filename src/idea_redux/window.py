"""Desktop workspace for previewing and playing a simulated measurement."""

from PySide6.QtCore import QElapsedTimer, QPointF, QTimer, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
import pyqtgraph as pg

from .demo import DURATION_S, RATE_HZ, example_signals

SAMPLE = "#007f79"
REFERENCE = "#cc691b"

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
        self.time, self.sample, self.reference = example_signals()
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
        bar.addWidget(QLabel("Simulation mode", objectName="mode"))
        layout.addWidget(header)

        body = QVBoxLayout()
        layout.addLayout(body, 1)
        body.setContentsMargins(24, 20, 24, 16)
        body.setSpacing(16)
        controls = QHBoxLayout()
        body.addLayout(controls)
        heading = QVBoxLayout()
        heading.setSpacing(3)
        heading.addWidget(QLabel("Detector signals", objectName="title"))
        self.status = QLabel(objectName="detail")
        heading.addWidget(self.status)
        controls.addLayout(heading)
        controls.addStretch()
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
        self.cursor = pg.InfiniteLine(angle=90, pen=pg.mkPen("#758899", style=Qt.PenStyle.DashLine))
        self.plot.addItem(self.cursor, ignoreBounds=True)
        self.plot.scene().sigMouseMoved.connect(self._inspect)
        footer = QHBoxLayout()
        footer.addWidget(QLabel("Hover while paused to inspect   ·   Scroll to zoom   ·   Drag to pan", objectName="detail"))
        footer.addStretch()
        footer.addWidget(QLabel("Simulated data only", objectName="detail"))
        body.addLayout(footer)
        self.reset()

    def fit_view(self) -> None:
        self.plot.setRange(xRange=(0, DURATION_S), yRange=(0.1, 1.0), padding=0)

    def reset(self) -> None:
        self.timer.stop()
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
        index = round(view.mapSceneToView(position).x() * RATE_HZ)
        if view.sceneBoundingRect().contains(position) and 0 <= index <= self.index:
            self.cursor.setPos(self.time[index])
            self.cursor.show()
            self._read_values(index)
        else:
            self.cursor.hide()
            self._read_values(self.index)

    def _read_values(self, index: int) -> None:
        self.readout.setText(
            f'<b style="color:{SAMPLE}">● Sample</b> &nbsp;{self.sample[index]:.3f} V'
            f' &nbsp;&nbsp;&nbsp; <b style="color:{REFERENCE}">● Reference</b> &nbsp;{self.reference[index]:.3f} V'
            f' &nbsp;&nbsp;&nbsp; {self.time[index]:.2f} s'
        )
