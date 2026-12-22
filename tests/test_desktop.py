"""Smoke tests for the desktop entry point and simulated playback."""

import os
import unittest
from importlib.metadata import distribution
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QApplication

from idea_redux.app import main
from idea_redux.demo import DURATION_S, RATE_HZ
from idea_redux.window import MainWindow


ARCHIVE = Path(__file__).resolve().parents[1] / "legacy" / "IDEASpec_05_07_2019_AK" / "bin"


class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = MainWindow()
        self.window.show()
        self.app.processEvents()
        self.addCleanup(self.window.close)

    def test_launch(self):
        entry = distribution("idea-redux").entry_points["idea-redux"]
        self.assertIs(entry.load(), main)
        self.assertTrue(self.window.isVisible())
        self.assertEqual(self.window.windowTitle(), "IDEA Redux")
        self.assertFalse(self.window.timer.isActive())
        for curve in (self.window.sample_line, self.window.reference_line):
            times, values = curve.getData()
            self.assertEqual(len(times), len(values))
            self.assertEqual(times[-1], DURATION_S)

    def test_play_pause_resume_and_reset(self):
        window = self.window
        window.clock = Mock()
        window.play_button.click()
        self.assertTrue(window.timer.isActive())
        window.clock.elapsed.return_value = 1000
        window._advance()
        window.play_button.click()
        self.assertFalse(window.timer.isActive())
        self.assertEqual(window.index, RATE_HZ)
        window.play_button.click()
        window._advance()
        self.assertEqual(window.index, 2 * RATE_HZ)
        window.clock.elapsed.return_value = DURATION_S * 1000
        window._advance()
        self.assertFalse(window.timer.isActive())
        self.assertEqual(window.index, DURATION_S * RATE_HZ)
        window.play_button.click()
        self.assertEqual(window.index, 0)
        window.reset_button.click()
        self.assertFalse(window.timer.isActive())
        self.assertEqual(window.index, DURATION_S * RATE_HZ)

    def test_open_measurement_and_return_to_demo(self):
        window = self.window
        window.play_button.click()
        path = ARCHIVE / "10000001.dat"
        with patch("idea_redux.window.QFileDialog.getOpenFileName", return_value=(str(path), "")):
            window.open_button.click()
        self.assertFalse(window.timer.isActive())
        self.assertTrue(window.play_button.isHidden())
        self.assertEqual(window.light.count(), 3)
        window.light.setCurrentIndex(1)
        times, values = window.sample_line.getData()
        self.assertEqual(times[0], 0.002217)
        self.assertEqual(values[0], -1.015167)
        window.signal.setCurrentText("Stored delta")
        self.assertIsNone(window.sample_line.getData()[0])
        self.assertEqual(window.delta_line.getData()[1][0], 0.000513607370907504)
        window.back.click()
        self.assertTrue(window.play_button.isVisible())
        self.assertEqual(window.time[-1], DURATION_S)
        self.assertIsNone(window.delta_line.getData()[0])

    def test_invalid_file_preserves_current_recording(self):
        window = self.window
        window.open_recording(ARCHIVE / "0004.dat")
        self.assertFalse(window.light.isEnabled())
        with patch("idea_redux.window.QMessageBox.warning") as warning:
            window.open_recording(ARCHIVE / "rootdata" / "wheel_position.dat")
            warning.assert_called_once()
        self.assertEqual(window.title.text(), "0004.dat")
        self.assertEqual(window.index, 299)

    def test_inspect_nonuniform_times(self):
        window = self.window
        with TemporaryDirectory() as folder:
            path = Path(folder) / "irregular.dat"
            path.write_text("0.1\t1\t2\t3\n0.17\t4\t5\t6\n0.9\t7\t8\t9\n")
            window.open_recording(path)
        self.app.processEvents()
        position = window.plot.getViewBox().mapViewToScene(QPointF(0.21, 4))
        window._inspect(position)
        self.assertAlmostEqual(window.cursor.value(), 0.17)
        self.assertIn("0.17 s", window.readout.text())

    def test_preview_script_preserves_measurement(self):
        from PySide6.QtWidgets import QPlainTextEdit, QTableWidget
        from idea_redux.script_preview import ScriptPreview

        window = self.window
        window.open_recording(ARCHIVE / "0004.dat")
        with patch("idea_redux.window.QFileDialog.getOpenFileName", return_value=(str(ARCHIVE / "_notes.txt"), "")):
            window.script_button.click()
        dialog = window.findChild(ScriptPreview)
        self.assertTrue(dialog.isVisible())
        self.assertEqual(dialog.findChild(QTableWidget).rowCount(), 9)
        listing = dialog.findChild(QPlainTextEdit)
        self.assertTrue(listing.isReadOnly())
        self.assertIn("m_intensity(0, 200, 0, 0, 0, 0)", listing.toPlainText())
        dialog.close()
        self.assertEqual(window.title.text(), "0004.dat")

    def test_monitor_retries_partial_recording_and_pauses(self):
        from concurrent.futures import wait
        from idea_redux.replay import ExportReader
        from idea_redux.run_view import RunView
        from idea_redux.scripting.legacy import load_script
        from idea_redux.simulator import simulate

        plan = load_script(ARCHIVE / "_notes.txt")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            reader = ExportReader(folder, simulate(plan))
            view = RunView(reader, True, self.window)
            self.addCleanup(view.close)
            view.show()
            wait([view.pending], timeout=2)
            view.advance()
            self.assertIn("Waiting", view.status.text())
            (folder / "run_0001_0001.dat.json").write_text("{")
            view.advance()
            wait([view.pending], timeout=2)
            view.advance()
            self.assertTrue(view.timer.isActive())
            self.assertEqual(reader.frames, [])
            view.play.click()
            view.advance()
            self.assertIsNone(view.pending)
            self.assertFalse(view.timer.isActive())
