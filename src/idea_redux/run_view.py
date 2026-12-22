"""Playback and monitoring of recorded acquisitions. No device commands."""

from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)
import pyqtgraph as pg

from .replay import ExportReader


class RunView(QDialog):
    def __init__(self, reader: ExportReader, follow: bool, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle("IDEA Redux — " + reader.folder.name)
        self.resize(960, 650)
        self.setStyleSheet("QDialog {background: #f2f5f8;}")
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.finished.connect(
            lambda: self.worker.shutdown(wait=False, cancel_futures=True)
        )
        self.pending = None
        self.reader = reader
        self.follow = follow
        self.position = 0
        self.elapsed = 0.0
        self.complete = False
        self.timer = QTimer(self)
        self.timer.setInterval(1000 if follow else 40)
        self.timer.timeout.connect(self.advance)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        header = QHBoxLayout()
        layout.addLayout(header)
        header.addWidget(
            QLabel(
                "Folder monitor" if follow else "Experiment replay", objectName="title"
            )
        )
        header.addStretch()
        header.addWidget(QLabel("Read only   ·   No instrument control"))
        self.progress = QProgressBar()
        self.progress.setRange(0, len(reader.runs))
        self.progress.setValue(0)
        self.progress.setFormat("%v / %m acquisitions")
        layout.addWidget(self.progress)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        controls = QHBoxLayout()
        layout.addLayout(controls)
        self.selector = QComboBox()
        self.selector.setAccessibleName("Acquisition")
        self.selector.currentIndexChanged.connect(self.select_frame)
        controls.addWidget(self.selector, 1)
        self.light = QComboBox()
        self.light.setAccessibleName("Light")
        self.light.currentIndexChanged.connect(self.draw)
        controls.addWidget(self.light)
        self.channel = QComboBox()
        self.channel.addItems(["Primary", "Auxiliary"])
        self.channel.currentIndexChanged.connect(self.draw)
        controls.addWidget(self.channel)
        self.plots = []
        for label in ("Voltage (V)", "Stored delta"):
            plot = pg.PlotWidget(background="white", menuEnabled=False)
            plot.setLabel("left", label)
            plot.showGrid(x=True, y=True, alpha=0.2)
            plot.addLegend(offset=(10, 5))
            self.plots.append(plot)
            layout.addWidget(plot, 1)
        self.plots[1].setLabel(
            "bottom", "Reconstructed time from trace start", units="s"
        )
        self.plots[1].setXLink(self.plots[0])
        self.curves = [
            self.plots[0].plot(name="Sample", pen=pg.mkPen("#007f79", width=2)),
            self.plots[0].plot(name="Reference", pen=pg.mkPen("#cc691b", width=2)),
            self.plots[1].plot(name="Stored delta", pen=pg.mkPen("#7053af", width=2)),
        ]
        footer = QHBoxLayout()
        layout.addLayout(footer)
        self.detail = QLabel(objectName="detail")
        footer.addWidget(self.detail, 1)
        self.speed = QComboBox()
        self.speed.addItems(["1×", "10×", "100×", "Maximum"])
        self.speed.setCurrentIndex(2)
        self.speed.setVisible(not follow)
        footer.addWidget(self.speed)
        self.play = QPushButton("Pause", objectName="play")
        self.play.clicked.connect(self.toggle)
        footer.addWidget(self.play)
        stop = QPushButton("Stop monitoring" if follow else "Abort replay")
        self.stop_button = stop
        stop.clicked.connect(self.reject)
        footer.addWidget(stop)
        self.selector.setEnabled(False)
        self.timer.start()
        self.advance()

    def toggle(self):
        if self.timer.isActive():
            self.timer.stop()
            self.play.setText("Resume")
            self.selector.setEnabled(True)
        else:
            if self.complete:
                self.stop_button.setText("Abort replay")
                self.progress.setValue(0)
                self.position = 0
                self.elapsed = 0
                self.complete = False
            self.selector.setEnabled(False)
            self.play.setText("Pause")
            self.timer.start()
            self.advance()

    def select_frame(self, index):
        if index < 0:
            return
        frame = self.reader.frames[index]
        old = self.light.currentIndex()
        self.light.blockSignals(True)
        self.light.clear()
        self.light.addItems(
            [
                f"Light {n} · {label}"
                for n, label in zip(frame.run.measurement.lights, frame.labels)
            ]
        )
        self.light.setCurrentIndex(max(0, min(old, len(frame.labels) - 1)))
        self.light.blockSignals(False)
        for plot in self.plots:
            plot.enableAutoRange()
        self.draw()

    def draw(self):
        index, light = self.selector.currentIndex(), self.light.currentIndex()
        if min(index, light) < 0:
            return
        frame = self.reader.frames[index]
        t = frame.times[:, light]
        data = frame.auxiliary if self.channel.currentIndex() else frame.primary
        count = len(t)
        if index == self.position and not self.follow and not self.complete:
            count = int(t.searchsorted(self.elapsed, side="right"))
        for col, curve in enumerate(self.curves, 1):
            curve.setData(t[:count], data[:count, light * 4 + col])
        self.detail.setText(
            f"{count:,} / {len(t):,} points   ·   Light ID {frame.run.measurement.lights[light]}"
        )

    def advance(self):
        frames = self.reader.frames
        if self.complete or not self.timer.isActive():
            return
        if self.pending is None and self.position == len(frames):
            self.status.setText(f"Reading acquisition {self.position + 1}…")
            self.pending = self.worker.submit(self.reader.next_frame)
            self.timer.setInterval(40)
            return
        if self.pending is not None:
            if not self.pending.done():
                return
            future, self.pending = self.pending, None
            self.timer.setInterval(1000 if self.follow else 40)
            try:
                frame = future.result()
            except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
                self.status.setText(f"Acquisition {self.position + 1} · {exc}")
                if not self.follow:
                    self.timer.stop()
                    self.play.setText("Retry")
                    self.selector.setEnabled(True)
                return
            m = frame.run.measurement
            self.selector.addItem(
                f"{self.position + 1}   ·   Protocol {m.protocol}   ·   Trace {m.trace}   ·   #{frame.run.sequence}"
            )
        frame = frames[self.position]
        last = self.position + 1 == len(self.reader.runs)
        duration = float(frame.times[-1, -1])
        if self.follow or self.speed.currentIndex() == 3:
            self.elapsed = duration
        else:
            self.elapsed += (
                self.timer.interval() / 1000 * (10 ** self.speed.currentIndex())
            )
        self.selector.setEnabled(False)
        self.selector.setCurrentIndex(self.position)
        self.draw()
        self.status.setText(
            "Following saved measurements"
            if self.follow
            else f"Replaying acquisition {self.position + 1} · {min(self.elapsed, duration):.2f} / {duration:.2f} s · Gaps skipped"
        )
        if self.elapsed >= duration:
            self.progress.setValue(self.position + 1)
            self.elapsed = 0
            self.position += 1
            if last:
                self.timer.stop()
                self.complete = True
                self.selector.setEnabled(True)
                self.stop_button.setText("Close")
                self.play.setVisible(not self.follow)
                self.play.setText("Replay again")
                self.status.setText(
                    "Complete · Select an acquisition to review its signals."
                )
