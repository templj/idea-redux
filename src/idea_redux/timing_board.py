"""Controls the timing board through the 32-bit helper process.

Not yet tested on the instrument. See docs/timing-board.md.
"""

import argparse
import json
import queue
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from idea_redux.board_helper import PROTOCOL_VERSION, BoardError

HELPER = Path(__file__).with_name("board_helper.py")
LEGACY_DLL = (
    Path(__file__).parents[2]
    / "legacy/IDEASpec_05_07_2019_AK/lib/ChrisBlasterWindowsHost.dll"
)
LIGHTS_WARNING = (
    "The lights may still be on. Reconnect to turn them off, "
    "or switch off the light power supply."
)


def make_mask(
    *,
    actinic=0,
    trigger=False,
    measuring_light=0,
    sample_gain=0,
    reference_gain=0,
    far_red=False,
    saturating=False,
    blue=False,
    flash=False,
    hold=False,
):
    """Combine outputs into the board's bitmask, using the legacy pin layout.

    The two gains are raw detector bits. As in the legacy program, an actinic
    intensity above 255 also switches on the saturating pulse.
    """
    for name, value, limit in (
        ("actinic", actinic, 511),
        ("measuring_light", measuring_light, 15),
        ("sample_gain", sample_gain, 7),
        ("reference_gain", reference_gain, 7),
    ):
        if not 0 <= value <= limit:
            raise ValueError(f"{name} must be from 0 to {limit}, not {value}.")
    return (
        actinic & 0xFF
        | bool(trigger) << 8
        | measuring_light << 9
        | sample_gain << 13
        | reference_gain << 16
        | bool(far_red) << 19
        | bool(saturating or actinic & 256) << 20
        | bool(blue) << 21
        | bool(flash) << 22
        | bool(hold) << 23
    )


class TimingBoard:
    """A connected board. Use it in a with block so the lights go off at the end.

    Pass the path of a 32-bit Windows Python, or simulate=True to use no hardware.
    """

    def __init__(
        self,
        python32=None,
        *,
        simulate=False,
        dll=LEGACY_DLL,
        driver_dir=None,
        name="Nexys2",
        timeout=15,
    ):
        if simulate == bool(python32):
            raise ValueError("Choose either a 32-bit Python or simulate=True.")
        if simulate:
            command = [sys.executable, "-I", str(HELPER), "--simulate"]
        else:
            command = [str(python32), "-I", str(HELPER), "--dll", str(dll)]
            if driver_dir:
                command += ["--driver-dir", str(driver_dir)]
        self.timeout = timeout
        self._lock = threading.Lock()
        self._next_id = 0
        self._responses = queue.Queue()
        self._errors = tempfile.TemporaryFile()
        self._process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self._errors,
            text=True,
            encoding="utf-8",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()
        try:
            version = self._request("hello")["version"]
            if version != PROTOCOL_VERSION:
                raise BoardError("setup", f"Unsupported helper version {version}.")
            info = self._request("connect", name=name)
        except BaseException:
            self._abandon()
            raise
        self.clock_hz = info["clock_hz"]
        self.simulated = info["simulated"]

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _read(self):
        for line in self._process.stdout:
            self._responses.put(line)
        self._responses.put(None)

    def _abandon(self):
        """End the helper. It turns the lights off itself if it still responds."""
        try:
            self._process.stdin.close()
        except OSError:
            pass
        try:
            self._process.wait(5)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait()
        self._reader.join()
        self._process.stdout.close()
        self._errors.seek(0)
        self._error_text = self._errors.read().decode("utf-8", "replace").strip()
        self._errors.close()

    def _receive(self, deadline):
        while True:
            line = self._responses.get(timeout=max(0, deadline - time.monotonic()))
            if line is None:
                raise OSError("The helper closed its output.")
            response = json.loads(line)
            # Ctrl+C can interrupt a request and leave its reply behind.
            if response["id"] >= self._next_id:
                return response

    def _request(self, operation, *, extra_time=0, **arguments):
        with self._lock:
            if self._process.stdin.closed:
                raise BoardError("closed", "The connection to the board is closed.")
            self._next_id += 1
            message = {"id": self._next_id, "op": operation, **arguments}
            try:
                self._process.stdin.write(json.dumps(message) + "\n")
                self._process.stdin.flush()
                response = self._receive(time.monotonic() + self.timeout + extra_time)
            except queue.Empty:
                # The DLL waits forever if the board stops answering.
                problem = "The helper stopped responding."
            except OSError:
                problem = "The helper exited."
            except (ValueError, TypeError, KeyError) as exc:
                problem = f"The helper sent an unexpected reply ({exc!r})."
            else:
                problem = None
            if problem:
                self._abandon()
                raise BoardError(
                    "lights", f"{problem} {LIGHTS_WARNING} {self._error_text}".strip()
                )
        if not response["ok"]:
            raise BoardError(response["code"], response["message"])
        return response["result"]

    def cycles(self, seconds):
        """Convert a duration to board clock cycles."""
        return round(seconds * self.clock_hz)

    def status(self):
        """Return "idle", "running" or "error"."""
        return self._request("status")["state"]

    def program(self, index, loops, *, end_mask=0, allow_long_pulses=False):
        """Store a protocol and return its programmed length in seconds.

        Each loop is (repeats, [(mask, cycles), ...]). Nothing is sent if any
        part is invalid or a measuring light would stay on for over 400 µs.
        """
        loops = [
            {"repeats": repeats, "steps": [list(step) for step in steps]}
            for repeats, steps in loops
        ]
        return self._request(
            "program",
            extra_time=0.25 * sum(len(loop["steps"]) + 1 for loop in loops),
            index=index,
            loops=loops,
            end_mask=end_mask,
            allow_long_pulses=allow_long_pulses,
        )["seconds"]

    def start(self, index):
        """Start a stored protocol and return its programmed length in seconds."""
        return self._request("start", index=index)["seconds"]

    def run(self, index):
        """Run a stored protocol to the end. Turns the lights off if it overruns."""
        seconds = self.start(index)
        deadline = time.monotonic() + seconds * 1.1 + 5
        try:
            while (state := self.status()) == "running":
                if time.monotonic() > deadline:
                    raise BoardError("timeout", f"Protocol {index} did not finish.")
                time.sleep(0.05)
            if state == "error":
                raise BoardError("board", f"The board failed in protocol {index}.")
        except BaseException:
            if not self._process.stdin.closed:
                self.stop()
            raise

    def set_output(self, mask):
        """Set the steady lights between protocols. Refuses measuring lights."""
        self._request("set_output", mask=mask)

    def stop(self):
        """Abort any protocol and turn every light off."""
        self._request("stop")

    def close(self):
        """Turn the lights off and end the helper. Raises if it could not."""
        with self._lock:
            if self._process.stdin.closed:
                return
            self._abandon()
            if self._process.returncode:
                raise BoardError("lights", self._error_text or LIGHTS_WARNING)


def check(board):
    """Send 500 ADC triggers 2 ms apart with every light off."""
    pause, pulse = board.cycles(1900e-6), board.cycles(100e-6)
    seconds = board.program(
        0, [(500, [(make_mask(), pause), (make_mask(trigger=True), pulse)])]
    )
    started = time.monotonic()
    board.run(0)
    return seconds, time.monotonic() - started


def main():
    parser = argparse.ArgumentParser(
        description="Check the timing board connection with every light off."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--simulate", action="store_true", help="use no hardware")
    source.add_argument("--python32", help="path to a 32-bit Windows python.exe")
    parser.add_argument("--dll", default=LEGACY_DLL)
    parser.add_argument("--driver-dir", help="folder that holds dpcutil.dll")
    parser.add_argument("--name", default="Nexys2", help="board name in Adept")
    parser.add_argument(
        "--triggers",
        action="store_true",
        help="also send 500 ADC triggers 2 ms apart, with no lights",
    )
    args = parser.parse_args()
    try:
        with TimingBoard(
            args.python32,
            simulate=args.simulate,
            dll=args.dll,
            driver_dir=args.driver_dir,
            name=args.name,
        ) as board:
            kind = "Simulated board" if board.simulated else "Board"
            print(f"{kind} connected, clock {board.clock_hz / 1e6:g} MHz.")
            if args.triggers:
                seconds, elapsed = check(board)
                print(f"Programmed {seconds:.3f} s, took about {elapsed:.2f} s.")
        print("Board closed with the lights-off command accepted.")
    except (BoardError, OSError) as exc:
        raise SystemExit(f"Timing board check failed: {exc}") from exc


if __name__ == "__main__":
    main()
