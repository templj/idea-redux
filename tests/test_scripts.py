from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from idea_redux.scripting.legacy import ScriptError, load_script, parse_script

ARCHIVE = Path(__file__).resolve().parents[1] / "legacy" / "IDEASpec_05_07_2019_AK"


def steps_without_locations(path):
    return [replace(step, source="") for step in load_script(path).steps]


class ScriptTests(TestCase):
    def test_archived_parser_equivalence(self):
        for folder in (ARCHIVE / "rootdata", ARCHIVE / "bin/rootdata"):
            with self.subTest(folder=folder):
                expanded = steps_without_locations(folder / "include_temp.txt")
                flattened = steps_without_locations(folder / "parse_temp.txt")
                self.assertEqual(expanded, flattened)
        self.assertEqual(
            steps_without_locations(ARCHIVE / "bin/_notes.txt"),
            steps_without_locations(ARCHIVE / "bin/rootdata/parse_temp.txt"),
        )

    def test_fluorescence(self):
        experiment = load_script(ARCHIVE / "bin/_notes.txt")
        self.assertEqual(len(experiment.measurements), 9)
        self.assertEqual(experiment.wait_seconds, 30 + 8 * (240 + 60) + 9 * 3)
        self.assertEqual(sum(s.name == "json" for s in experiment.steps), 9)
        for measurement in experiment.measurements:
            self.assertEqual(measurement.intensities, (0, 200, 0, 0, 0, 0))
            self.assertEqual(measurement.far_red, (0, 0, 0, 1, 0, 0))
            self.assertEqual(measurement.pulse_counts, (100,) * 6)
            self.assertEqual(measurement.pulse_widths_s, (Decimal("0.0001"),))
            self.assertEqual(measurement.save_mode, "sequential")

    def test_measurements_capture_each_change(self):
        plan = load_script(ARCHIVE / "rootdata/include_temp.txt")
        self.assertEqual([m.lights for m in plan.measurements], [(i,) for i in range(1, 7)])
        self.assertEqual(plan.wait_seconds, 14)
        self.assertEqual(plan.measurements[0].save_mode, "file_append")
        self.assertEqual(plan.measurements[0].intervals_s, (Decimal("0.002"),) * 3)

    def test_gain_test(self):
        for folder in (ARCHIVE / "rootdata", ARCHIVE / "bin/rootdata"):
            plan = load_script(folder / "gain_test.txt")
            self.assertEqual(plan.steps[-1].name, "auto_gain")
            self.assertEqual(plan.wait_seconds, 1)
            self.assertFalse(plan.measurements)

    def test_multilight_and_trace_binding(self):
        plan = parse_script("""
            NUMBER_PROTOCOLS(2); number_traces(3)
            current_protocol(2); current_trace(3); trace_protocol(2)
            m_number_loops(2); m_number_measuring_lights(2)
            m_measuring_light(1,4)
            measuring_pulse_duration(500n,35u)
            m_measuring_interval(2m, .2m,
               1s, 2) ' one interval per light, then next loop
            m_pulse_set(20,10); m_take_data(0,1)
            current_protocol(1); current_trace(3); m_trace
        """)
        (m,) = plan.measurements
        self.assertEqual((m.protocol, m.trace), (2, 3))
        self.assertEqual(m.lights, (1, 4))
        self.assertEqual(m.take_data, (False, True))
        self.assertEqual(m.pulse_widths_s, (Decimal("5e-7"), Decimal("35e-6")))
        self.assertEqual(m.intervals_s, (Decimal(".002"), Decimal(".0002"), 1, 2))

    def test_control_flow_and_arithmetic(self):
        plan = parse_script("""
            !level
            #level(1)=2
            lb(1,2)
                lb(2,2)
                  sub(raise)
                le(2)
            le(1)
            end
            raise|
              #level(1)+2
              intensity(@level(1))
              return
        """)
        self.assertEqual([s.arguments for s in plan.steps], [("4",), ("6",), ("8",), ("10",)])

    def test_arrays(self):
        plan = parse_script(
            "v_array(1,2,2,5); array_index(1,1); wait(v,1); inc_array(1); wait(v,1)"
        )
        self.assertEqual(plan.wait_seconds, 7)

    def test_original_pulse_warning(self):
        self.assertFalse(parse_script("measuring_pulse_duration(400u)").warnings)
        self.assertIn("400 µs", parse_script("measuring_pulse_duration(.401m)").warnings[0])

    def test_pulse_widths_follow_protocol_light_slots(self):
        plan = parse_script("""
            number_protocols(2)
            measuring_pulse_duration(25u)
            m_number_loops(1); m_pulse_set(10)
            m_number_measuring_lights(2)
            m_measuring_light(5,6); l_measuring_interval(1m,1m)
            auto_gain; m_trace
            measuring_pulse_duration(30u,40u)
            m_number_measuring_lights(1); measuring_pulse_duration(15u)
            m_number_measuring_lights(2); m_trace
            current_protocol(2)
            m_number_loops(1); m_pulse_set(10)
            m_number_measuring_lights(3)
            m_measuring_light(1,2,3); l_measuring_interval(1m,1m,1m)
            m_trace
        """)
        widths = [tuple(t * 1_000_000 for t in m.pulse_widths_s) for m in plan.measurements]
        self.assertEqual(widths, [(25, 20), (15, 40), (20, 20, 20)])

    def test_pulse_width_command_still_needs_all_active_lights(self):
        with self.assertRaisesRegex(ScriptError, "missing argument"):
            parse_script("m_number_measuring_lights(2); measuring_pulse_duration(25u)")

    def test_local_include(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "demo.scr"
            part = path.with_name("Part.txt")
            part.write_text("wait(2)")
            path.write_text(">Part.txt\nwait(5)")
            plan = load_script(path)
            self.assertEqual(plan.wait_seconds, 7)
            self.assertEqual(plan.steps[0].source, "Part.txt:1")
            part.write_text(">demo.scr")
            with self.assertRaisesRegex(ScriptError, "top-level"):
                load_script(path)
            path.write_text(">../outside.txt")
            with self.assertRaisesRegex(ScriptError, "local"):
                load_script(path)

    def test_diagnostics_and_bounds(self):
        for text, message in [
            ("' comment\ninvalid(0)", "script:2: invalid"),
            ("wait(1", "missing closing"),
            ("wait(-1)", "negative duration"),
            ("lb(1,3); le(2)", "does not match"),
            ("lb(1,2)", "missing le"),
            ("lb(1,999999); wait(0); le(1)", "exceeded"),
            ("sub(a); end; a|; sub(a)", "depth"),
            ("return", "outside"),
            ("wait(@x(1))", "undefined"),
            ("number_protocols(2); current_protocol(3)", "exceeds"),
            ("m_number_loops(3); m_pulse_set(2,3)", "missing argument"),
            ("m_number_loops(1); m_trace", "m_measuring_light"),
            ("wait(%machine_setting)", "unavailable"),
        ]:
            with self.subTest(text=text), self.assertRaisesRegex(ScriptError, message):
                parse_script(text)
