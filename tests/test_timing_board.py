import io
import json
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from idea_redux import timing_board
from idea_redux.board_helper import (
    Board,
    BoardError,
    SimulatedLibrary,
    longest_light,
    serve,
)
from idea_redux.timing_board import TimingBoard, make_mask

LIGHT = make_mask(measuring_light=1)
DARK = make_mask()


def loop(*steps, repeats=1):
    return {"repeats": repeats, "steps": [list(step) for step in steps]}


class MaskTests(TestCase):
    def test_matches_legacy_pin_layout(self):
        # Worked by hand from makeBitmask in ChrisBlasterIO_V0-05.vb.
        self.assertEqual(make_mask(actinic=200, trigger=True), 0x0001C8)
        self.assertEqual(make_mask(measuring_light=5, sample_gain=7), 0x00EA00)
        self.assertEqual(make_mask(reference_gain=7, far_red=True), 0x0F0000)
        self.assertEqual(make_mask(blue=True, flash=True, hold=True), 0xE00000)
        self.assertEqual(make_mask(actinic=256), make_mask(saturating=True))

    def test_out_of_range_values_do_not_spill_into_other_pins(self):
        for values in ({"actinic": 512}, {"measuring_light": 16}, {"sample_gain": -1}):
            with self.assertRaises(ValueError):
                make_mask(**values)


class BoardTests(TestCase):
    def setUp(self):
        self.library = SimulatedLibrary()
        self.board = Board(lambda: self.library)
        self.board.connect()
        self.library.calls.clear()

    def refuses(self, code, function, *arguments, **options):
        with self.assertRaises(BoardError) as caught:
            function(*arguments, **options)
        self.assertEqual(caught.exception.code, code)
        return str(caught.exception)

    def test_programs_in_legacy_order(self):
        end = make_mask(actinic=10)
        result = self.board.program(
            3, [loop((DARK, 100), (LIGHT, 50), repeats=4), loop((DARK, 400))], end
        )
        self.assertEqual(result, {"seconds": 1000 / 50_000_000})
        self.assertEqual(
            self.library.calls,
            [
                ("allocateNewProtocol", 3, 2, 20),
                ("addBitmask", 3, 0, DARK, 100),
                ("addBitmask", 3, 0, LIGHT, 50),
                ("repeatLoop", 3, 0, 4),
                ("addBitmask", 3, 1, DARK, 400),
                ("repeatLoop", 3, 1, 1),
                ("setTerminalBitmask", 3, end),
            ],
        )

    def test_long_measuring_light_is_refused_before_anything_is_sent(self):
        limit = 20_000  # 400 µs at 50 MHz
        self.board.program(0, [loop((DARK, 1), (LIGHT, limit))])
        self.library.calls.clear()
        for loops in (
            [loop((DARK, 1), (LIGHT, limit + 1))],
            [loop((LIGHT, limit // 2), (LIGHT, limit // 2 + 1), (DARK, 1))],
            [loop((LIGHT, 100), repeats=1000)],
            [loop((LIGHT, 15_000), (DARK, 1), (LIGHT, 15_000), repeats=2)],
            [loop((DARK, 1), (LIGHT, 15_000)), loop((LIGHT, 15_000), (DARK, 1))],
        ):
            self.refuses("unsafe", self.board.program, 0, loops)
        self.assertEqual(self.library.calls, [])
        self.board.program(0, [loop((LIGHT, limit + 1))], allow_long_pulses=True)

    def test_light_is_not_joined_where_a_loop_does_not_repeat(self):
        loops = [loop((LIGHT, 7), (DARK, 1), (LIGHT, 5))]
        self.assertEqual(longest_light(loops), 7)
        loops[0]["repeats"] = 2
        self.assertEqual(longest_light(loops), 12)

    def test_steady_measuring_light_is_always_refused(self):
        self.refuses("unsafe", self.board.set_output, LIGHT)
        self.refuses(
            "unsafe",
            self.board.program,
            0,
            [loop((DARK, 1))],
            LIGHT,
            allow_long_pulses=True,
        )

    def test_malformed_protocols_are_refused(self):
        good = loop((DARK, 1))
        for index, loops in (
            (256, [good]),
            (True, [good]),
            (0, []),
            (0, [loop()]),
            (0, [loop((DARK, 0))]),
            (0, [loop((DARK, 1.5))]),
            (0, [loop((1 << 24, 1))]),
            (0, [loop((DARK, 1), repeats=0)]),
        ):
            self.refuses("invalid", self.board.program, index, loops)
        self.assertEqual(self.library.calls, [])

    def test_running_protocol_blocks_changes_until_stopped(self):
        self.board.program(0, [loop((DARK, 50_000_000), repeats=60)], 5)
        self.board.start(0)
        self.assertEqual(self.board.status()["state"], "running")
        self.refuses("busy", self.board.set_output, 0)
        self.refuses("busy", self.board.start, 0)
        self.refuses("busy", self.board.program, 1, [loop((DARK, 1))])
        self.library.output = 5
        self.board.stop()
        self.assertEqual(self.board.status()["state"], "idle")
        self.assertEqual(self.library.output, 0)

    def test_failed_programming_cannot_be_started(self):
        self.board.program(0, [loop((DARK, 1))])
        call = self.library.call

        def fail(name, *arguments):
            return name != "repeatLoop" and call(name, *arguments)

        with patch.object(self.library, "call", fail):
            message = self.refuses("board", self.board.program, 0, [loop((DARK, 1))])
        self.assertIn("repeatLoop", message)
        self.refuses("invalid", self.board.start, 0)

    def test_board_error_is_reported_and_stop_recovers(self):
        self.library.state = 0xEE
        self.assertEqual(self.board.status(), {"state": "error", "raw_status": 0xEE})
        self.refuses("board", self.board.set_output, 1)
        self.board.stop()
        self.assertEqual(self.board.status()["state"], "idle")

    def test_stop_still_sends_lights_off_when_other_steps_fail(self):
        self.board.set_output(9)
        with (
            patch.object(self.library, "status", return_value=None),
            patch.object(self.library, "_killProtocol", side_effect=OSError("lost")),
        ):
            self.library.calls.clear()
            message = self.refuses("lights", self.board.stop)
        self.assertIn(("changeOutputBitmask", 0), self.library.calls)
        self.assertIn("may still be on", message)

    def test_connecting_clears_lights_left_on(self):
        self.library.output = 200
        self.library.state = 0x0F
        self.library.running = time.monotonic() + 60, 200
        Board(lambda: self.library).connect()
        self.assertEqual((self.library.output, self.library.state), (0, 0))


class ProtocolTests(TestCase):
    def exchange(self, *lines):
        self.library = SimulatedLibrary()
        output = io.StringIO()
        serve(Board(lambda: self.library), lines, output)
        return [json.loads(line) for line in output.getvalue().splitlines()]

    def test_bad_requests_get_answers_and_do_not_end_the_helper(self):
        replies = self.exchange(
            "nonsense\n",
            "[]\n",
            '{"id": 1, "op": "_call"}\n',
            '{"id": 2, "op": "status"}\n',
            '{"id": 3, "op": "stop", "extra": 1}\n',
            '{"id": 4, "op": "connect"}\n',
        )
        self.assertEqual(
            [reply.get("code") for reply in replies],
            ["invalid", "invalid", "invalid", "not_connected", "invalid", None],
        )
        self.assertEqual(replies[-1]["result"]["clock_hz"], 50_000_000)

    def test_lights_go_off_when_the_input_closes(self):
        replies = self.exchange(
            '{"id": 1, "op": "connect"}\n',
            '{"id": 2, "op": "set_output", "mask": 200}\n',
        )
        self.assertTrue(all(reply["ok"] for reply in replies))
        self.assertEqual(self.library.output, 0)
        self.assertEqual(self.library.calls[-2][0], "changeOutputBitmask")


class ClientTests(TestCase):
    def test_runs_a_protocol_through_the_helper_process(self):
        with TimingBoard(simulate=True) as board:
            self.assertTrue(board.simulated)
            pulse = [(DARK, board.cycles(2e-3)), (LIGHT, board.cycles(100e-6))]
            self.assertAlmostEqual(board.program(1, [(100, pulse)]), 0.21)
            board.run(1)
            self.assertEqual(board.status(), "idle")
            with self.assertRaises(BoardError) as caught:
                board.program(1, [(1, [(LIGHT, board.cycles(1e-3))])])
            self.assertEqual(caught.exception.code, "unsafe")
        with self.assertRaises(BoardError):
            board.status()
        board.close()

    def test_connection_failure_is_reported(self):
        with self.assertRaisesRegex(BoardError, "Could not open"):
            TimingBoard(simulate=True, name="Missing")

    def test_overrun_stops_the_board(self):
        with TimingBoard(simulate=True) as board:
            board.program(0, [(1, [(DARK, board.cycles(30))])])
            with patch.object(TimingBoard, "start", autospec=True) as start:
                start.side_effect = lambda self, index: (
                    self._request("start", index=index) and -10
                )
                with self.assertRaisesRegex(BoardError, "did not finish"):
                    board.run(0)
            self.assertEqual(board.status(), "idle")

    def test_reply_left_by_an_interrupted_request_is_skipped(self):
        with TimingBoard(simulate=True) as board:
            board._responses.put('{"id": 1, "ok": true, "result": {}}\n')
            self.assertEqual(board.status(), "idle")

    def test_dead_or_stuck_helper_raises_a_lights_warning(self):
        replies = (
            "import json, sys, time\n"
            "for line in sys.stdin:\n"
            "    r = json.loads(line)\n"
            "    if r['op'] == 'status': {}\n"
            "    v = dict(version=1, clock_hz=1, simulated=True)\n"
            "    print(json.dumps(dict(id=r['id'], ok=True, result=v)), flush=True)\n"
        )
        cases = {
            "sys.exit('driver lost')": "exited.*may still be on.*driver lost",
            "print('oops', flush=True); continue": "unexpected.*may still be on",
            "time.sleep(1); continue": "stopped responding.*may still be on",
        }
        with TemporaryDirectory() as folder:
            helper = Path(folder) / "helper.py"
            for action, message in cases.items():
                helper.write_text(replies.format(action))
                with (
                    self.subTest(action),
                    patch.object(timing_board, "HELPER", helper),
                ):
                    board = TimingBoard(sys.executable)
                    board.timeout = 0.3 if "sleep" in action else 15
                    with self.assertRaisesRegex(BoardError, message):
                        board.status()
