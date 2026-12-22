"""Smoke tests for the desktop entry point and simulated playback."""

import os
import unittest
from importlib.metadata import distribution
from unittest.mock import Mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from idea_redux.app import main
from idea_redux.demo import DURATION_S, RATE_HZ
from idea_redux.window import MainWindow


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
