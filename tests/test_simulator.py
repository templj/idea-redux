import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from idea_redux.scripting.legacy import parse_script
from idea_redux.replay import ExportReader
from idea_redux.simulator import simulate
from idea_redux.verify import delta_a, matches_time_map, verify


SCRIPT = """
number_protocols(1)
m_number_loops(2)
m_number_measuring_lights(1)
m_measuring_light(2)
m_pulse_set(1,1)
m_intensity(0,10)
measuring_pulse_duration(30u)
m_measuring_interval(1m,2m)
number_traces(2)
current_trace(1)
save_mode(sequential)
wait(3)
m_trace
json
"""


class SimulationTests(TestCase):
    def test_schedule_and_sequence_per_trace(self):
        runs = simulate(
            parse_script(
                SCRIPT
                + """
            current_trace(2); save_mode(sequential); m_trace
            current_trace(1); wait(1); m_trace
        """
            )
        )
        self.assertEqual([r.sequence for r in runs], [1, 1, 2])
        np.testing.assert_allclose(runs[0].times[:, 0], [0.001030, 0.003077])
        self.assertAlmostEqual(runs[2].start_s, 4 + 2 * 0.003094)

    def test_skipped_loop_advances_clock(self):
        (run,) = simulate(parse_script(SCRIPT.replace("wait(3)", "m_take_data(0,1)")))
        np.testing.assert_allclose(run.times, [[0.003077]])
        np.testing.assert_array_equal(run.intensity, [10])

    def test_repeated_printed_times_with_one_offset(self):
        t = np.array([[0.001], [0.002], [0.101]])
        self.assertTrue(
            matches_time_map(350000, t, np.array([[350000], [350000], [350000.1]]))
        )
        self.assertFalse(
            matches_time_map(350000, t, np.array([[350000], [350000], [350000.3]]))
        )

    def test_legacy_delta_inclusive_baseline(self):
        np.testing.assert_allclose(
            delta_a(np.array([[2.0], [4.0]]), (1, 2)), np.log([[3.0], [1.5]]), rtol=1e-6
        )

    def test_detect_changed_output(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            script = folder / "script.txt"
            script.write_text(SCRIPT)
            primary = folder / "sample_0001_0001.dat"
            aux = folder / "sample_aux__0001_0001.dat"
            primary.write_text("0.00103\t1\t2\t0\n0.003077\t3\t4\t0\n")
            aux.write_bytes(primary.read_bytes())
            meta = dict(
                start_time=0,
                protocol_number=1,
                trace_number=1,
                number_loops=2,
                number_measuring_lights=1,
                measuring_light=[2],
                number_pulses=[1, 1],
                actinic_intensity=[0, 10],
                far_red=[0, 0],
                measuring_interval=[0.001, 0.002],
                actinic_intensity_per_point=[0, 10],
                measuring_pulse_duration=[0.00003],
                measuring_light_names=["a"],
                a_time=[0.00103, 0.003077],
                a_I=[1, 3],
                a_I0=[2, 4],
                a_calc=[0, 0],
                aauxtime=[0.00103, 0.003077],
                a_Ia=[1, 3],
                a_I0a=[2, 4],
                a_calca=[0, 0],
            )
            sidecar = primary.with_suffix(".dat.json")
            sidecar.write_text(json.dumps(meta))
            self.assertEqual(verify(script, folder)["results"][0]["errors"], {})
            reader = ExportReader(folder, simulate(parse_script(SCRIPT)))
            sidecar.write_text("{")
            with self.assertRaises(ValueError):
                reader.next_frame()
            self.assertFalse(reader.frames)
            sidecar.write_text(json.dumps(meta))
            frame = reader.next_frame()
            np.testing.assert_allclose(frame.times[:, 0], [0.00103, 0.003077])
            np.testing.assert_array_equal(frame.primary[:, 1], [1, 3])
            meta["number_pulses"] = [2, 0]
            sidecar.write_text(json.dumps(meta))
            aux.write_text("0.00103\t8\t2\t0\n0.003077\t3\t4\t0\n")
            errors = verify(script, folder)["results"][0]["errors"]
            self.assertEqual(set(errors), {"a_Ia", "number_pulses"})
