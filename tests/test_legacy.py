import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from idea_redux.legacy import load_traces

ARCHIVE = Path(__file__).resolve().parents[1] / "legacy" / "IDEASpec_05_07_2019_AK"


class LegacyTests(unittest.TestCase):
    def test_archived_measurements(self):
        paths = sorted((ARCHIVE / "bin").glob("*.dat"))
        self.assertEqual(len(paths), 16)
        for path in paths:
            with self.subTest(path=path.name):
                traces = load_traces(path)
                rows = path.read_text().splitlines()
                self.assertEqual(len(traces) * 4, len(rows[0].split("\t")))
                for index, trace in enumerate(traces):
                    self.assertEqual(len(trace.time), len(rows))
                    for row in (0, len(rows) // 2, -1):
                        expected = list(map(float, rows[row].split("\t")))
                        actual = [trace.time[row], trace.sample[row], trace.reference[row], trace.delta[row]]
                        self.assertEqual(actual, expected[index * 4 : index * 4 + 4])

    def test_bad_recordings(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bad.dat"
            for data in (
                "  \n",
                "25\n50\n",
                "1\t2\t3\t4\n",
                "1\t2\t3\t4\n2\t3\t4",
                "1\t2\t3\t4\n2\t3\t4\tbad",
                "1\t2\t3\t4\n2\t3\t4\tNaN",
                "1\t2\t3\t4\n0\t3\t4\t5",
            ):
                with self.subTest(data=data):
                    path.write_text(data)
                    with self.assertRaises(ValueError):
                        load_traces(path)
