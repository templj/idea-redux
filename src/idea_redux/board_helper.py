"""Standalone helper that owns the ChrisBlaster timing board.

The board's library is a 32-bit DLL, which 64-bit Python cannot load. This file
runs under a separate 32-bit Python and takes one JSON request per line on stdin,
answering each on stdout. It uses only the standard library (Python 3.8 or later).
See docs/timing-board.md. Not yet tested on the instrument.

The helper turns the lights off when it connects, on request and whenever stdin
closes, so the lights go off if the program that started it exits or crashes.
"""

import argparse
import ctypes
import json
import os
import signal
import struct
import sys
import time

PROTOCOL_VERSION = 1

# Compiled into ChrisBlasterWindowsHost.dll. The header that named them is lost,
# and the value of the ready state is not known.
STATUS_RUNNING = 0x0F
STATUS_ERROR = 0xEE

MASK_LIMIT = 0xFFFFFF  # The legacy program never uses the top byte.
MEASURING_LIGHT = 0x1E00
MAX_LIT_US = 400  # The legacy program warns that longer pulses destroy the LED.
INT32_MAX = 2**31 - 1
UINT32_MAX = 2**32 - 1


class BoardError(Exception):
    """A refused request or a failed board call. The code is stable, the text is not."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class DllLibrary:
    """The calls we need from ChrisBlasterWindowsHost.dll."""

    simulated = False

    def __init__(self, path, driver_dir=None):
        if os.name != "nt" or struct.calcsize("P") != 4:
            raise BoardError(
                "setup", "The timing board DLL needs 32-bit Python on Windows."
            )
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            raise BoardError("setup", f"Timing board DLL not found: {path}")
        try:
            if driver_dir:
                os.add_dll_directory(os.path.abspath(driver_dir))
            self.dll = ctypes.WinDLL(path)
        except OSError as exc:
            raise BoardError(
                "setup",
                f"Windows could not load {path} ({exc}). It needs Digilent Adept "
                "(dpcutil.dll), the 32-bit Visual C++ 2010 runtime and .NET 4.",
            ) from exc
        handle, integer, unsigned = ctypes.c_void_p, ctypes.c_int32, ctypes.c_uint32
        signatures = {
            "initDrivers": [],
            "openChrisBlasterConnection": [ctypes.c_char_p, ctypes.POINTER(handle)],
            "closeChrisBlasterConnection": [handle],
            "getBoardStatus": [ctypes.POINTER(ctypes.c_ubyte), handle],
            "allocateNewProtocol": [integer, integer, integer, handle],
            "addBitmask": [integer, integer, unsigned, unsigned, handle],
            "repeatLoop": [integer, integer, integer, handle],
            "setTerminalBitmask": [integer, unsigned, handle],
            "startProtocol": [integer, handle],
            "killProtocol": [handle],
            "changeOutputBitmask": [unsigned, handle],
            "refreshBoard": [handle],
        }
        for name, arguments in signatures.items():
            function = getattr(self.dll, name)
            function.argtypes = arguments
            # C++ bool fills one byte. The rest of the register is undefined.
            function.restype = ctypes.c_bool
        self.dll.getClockFrequency.argtypes = [handle]
        self.dll.getClockFrequency.restype = integer
        self.dll.getErrorMessage.argtypes = [ctypes.c_char_p, ctypes.c_int]
        self.dll.getErrorMessage.restype = None
        self.handle = handle()

    def open(self, name):
        return self.dll.initDrivers() and self.dll.openChrisBlasterConnection(
            name.encode("ascii"), ctypes.byref(self.handle)
        )

    def clock(self):
        return self.dll.getClockFrequency(self.handle)

    def status(self):
        value = ctypes.c_ubyte()
        if self.dll.getBoardStatus(ctypes.byref(value), self.handle):
            return value.value
        return None

    def call(self, name, *arguments):
        return getattr(self.dll, name)(*arguments, self.handle)

    def last_error(self):
        buffer = ctypes.create_string_buffer(256)
        self.dll.getErrorMessage(buffer, 255)
        return buffer.value.decode("ascii", "replace")


class SimulatedLibrary:
    """Stands in for the DLL and board, running protocols in real time.

    It follows the DLL source and the way the legacy program uses the board. Real
    limits, the ready status and behaviour after errors or aborts are guesses.
    """

    simulated = True

    def __init__(self):
        self.output = 0
        self.protocols = {}
        self.running = None
        self.state = 0
        self.calls = []

    def open(self, name):
        return name == "Nexys2"

    def clock(self):
        return 50_000_000

    def last_error(self):
        return "Simulated failure"

    def status(self):
        if self.running and time.monotonic() >= self.running[0]:
            self.output = self.running[1]
            self.running = None
            self.state = 0
        return self.state

    def call(self, name, *arguments):
        self.calls.append((name, *arguments))
        self.status()
        if not getattr(self, "_" + name)(*arguments):
            self.state = STATUS_ERROR
        return True  # Like the DLL, this only means the command was delivered.

    def _allocateNewProtocol(self, index, loops, capacity):
        self.protocols[index] = {
            "loops": [{"steps": [], "repeats": 0} for _ in range(loops)],
            "capacity": capacity,
            "end": 0,
        }
        return True

    def _addBitmask(self, index, loop, mask, cycles):
        protocol = self.protocols.get(index)
        if not protocol or loop >= len(protocol["loops"]):
            return False
        steps = protocol["loops"][loop]["steps"]
        steps.append((mask, cycles))
        return len(steps) <= protocol["capacity"]

    def _repeatLoop(self, index, loop, repeats):
        protocol = self.protocols.get(index)
        if not protocol or loop >= len(protocol["loops"]):
            return False
        protocol["loops"][loop]["repeats"] = repeats
        return True

    def _setTerminalBitmask(self, index, mask):
        if index not in self.protocols:
            return False
        self.protocols[index]["end"] = mask
        return True

    def _startProtocol(self, index):
        protocol = self.protocols.get(index)
        if not protocol or self.running:
            return False
        cycles = sum(
            loop["repeats"] * sum(step[1] for step in loop["steps"])
            for loop in protocol["loops"]
        )
        self.running = time.monotonic() + cycles / self.clock(), protocol["end"]
        self.state = STATUS_RUNNING
        return True

    def _killProtocol(self):
        self.running = None
        self.output = self.state = 0
        return True

    def _changeOutputBitmask(self, mask):
        self.output = mask
        return not self.running

    def _refreshBoard(self):
        self.state = 0
        return True

    def _closeChrisBlasterConnection(self):
        return True


def whole(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise BoardError(
            "invalid", f"{name} must be a whole number from {low} to {high}."
        )
    return value


def longest_light(loops):
    """Longest continuous measuring light in clock cycles, across step and loop joins."""
    longest = current = 0
    for loop in loops:
        steps = loop["steps"]
        if all(mask & MEASURING_LIGHT for mask, _ in steps):
            current += loop["repeats"] * sum(cycles for _, cycles in steps)
            longest = max(longest, current)
            continue
        for _ in range(min(loop["repeats"], 2)):
            for mask, cycles in steps:
                current = current + cycles if mask & MEASURING_LIGHT else 0
                longest = max(longest, current)
    return longest


class Board:
    """Checks each request before anything is sent to the board."""

    def __init__(self, load_library):
        self.load_library = load_library
        self.library = None
        self.connected = False
        self.clock = 0
        self.programmed = {}

    def _call(self, name, *arguments):
        if not self.library.call(name, *arguments):
            raise BoardError(
                "board",
                f"{name} failed. Last library message: {self.library.last_error()}",
            )

    def _state(self):
        raw = self.library.status()
        if raw is None:
            raise BoardError(
                "board",
                "The board status could not be read. "
                f"Last library message: {self.library.last_error()}",
            )
        state = {STATUS_RUNNING: "running", STATUS_ERROR: "error"}.get(raw, "idle")
        return state, raw

    def _require_connection(self):
        if not self.connected:
            raise BoardError("not_connected", "Connect to the board first.")

    def _require_idle(self):
        self._require_connection()
        state, _ = self._state()
        if state == "running":
            raise BoardError("busy", "A protocol is running.")
        if state == "error":
            raise BoardError(
                "board", "The board reports an error. Send stop to turn it off."
            )

    def _check_accepted(self, action):
        if self._state()[0] == "error":
            raise BoardError("board", f"The board reported an error while {action}.")

    def _lights_off(self):
        """Try every step, even after one fails, then report what went wrong."""
        problems = []

        def state():
            try:
                return self._state()[0]
            except (BoardError, OSError) as exc:
                problems.append(str(exc))
                return "unknown"

        def send(*command):
            try:
                self._call(*command)
            except (BoardError, OSError) as exc:
                problems.append(str(exc))

        current = state()
        if current in ("running", "unknown"):
            send("killProtocol")
            deadline = time.monotonic() + 1
            while (current := state()) == "running" and time.monotonic() < deadline:
                time.sleep(0.01)
        if current == "error":
            send("refreshBoard")
        send("changeOutputBitmask", 0)
        current = state()
        if current in ("running", "error"):
            problems.append(f"The board still reports {current}.")
        if problems:
            raise BoardError(
                "lights",
                "The lights may still be on. Switch off the light power supply. "
                + " ".join(problems),
            )

    def hello(self):
        return {
            "version": PROTOCOL_VERSION,
            "bits": struct.calcsize("P") * 8,
            "python": sys.version.split()[0],
        }

    def connect(self, name="Nexys2"):
        if self.connected:
            raise BoardError("invalid", "Already connected.")
        if not isinstance(name, str) or not name.isascii() or not 0 < len(name) < 256:
            raise BoardError("invalid", "The board name must be plain text.")
        if self.library is None:
            self.library = self.load_library()
        if not self.library.open(name):
            raise BoardError(
                "board",
                f"Could not open a board named {name!r}. "
                f"Last library message: {self.library.last_error()}",
            )
        self.connected = True
        self.programmed = {}
        try:
            # A crashed run may have left lights on.
            self._lights_off()
            self.clock = self.library.clock()
            if self.clock < 1_000_000:
                raise BoardError(
                    "board",
                    f"The board reported an unusable clock speed ({self.clock} Hz).",
                )
        except BoardError:
            self.connected = False
            self.library.call("closeChrisBlasterConnection")
            raise
        return {
            "clock_hz": self.clock,
            "simulated": self.library.simulated,
            **self.status(),
        }

    def status(self):
        self._require_connection()
        state, raw = self._state()
        return {"state": state, "raw_status": raw}

    def program(self, index, loops, end_mask=0, allow_long_pulses=False):
        self._require_connection()
        whole(index, "The protocol index", 0, 255)
        whole(end_mask, "The end mask", 0, MASK_LIMIT)
        if type(allow_long_pulses) is not bool:
            raise BoardError("invalid", "allow_long_pulses must be true or false.")
        if not isinstance(loops, list) or not loops:
            raise BoardError("invalid", "A protocol needs at least one loop.")
        for loop in loops:
            if not isinstance(loop, dict) or set(loop) != {"repeats", "steps"}:
                raise BoardError("invalid", "Each loop needs only repeats and steps.")
            whole(loop["repeats"], "Loop repeats", 1, INT32_MAX)
            if not isinstance(loop["steps"], list) or not loop["steps"]:
                raise BoardError("invalid", "Each loop needs at least one step.")
            for step in loop["steps"]:
                if not isinstance(step, list) or len(step) != 2:
                    raise BoardError("invalid", "Each step must be [mask, cycles].")
                whole(step[0], "A step mask", 0, MASK_LIMIT)
                whole(step[1], "Step cycles", 1, UINT32_MAX)
        if end_mask & MEASURING_LIGHT:
            raise BoardError("unsafe", "The end mask would leave a measuring light on.")
        lit = longest_light(loops)
        if lit > self.clock * MAX_LIT_US // 1_000_000 and not allow_long_pulses:
            raise BoardError(
                "unsafe",
                f"A measuring light would stay on for {lit / self.clock * 1e6:g} µs. "
                f"More than {MAX_LIT_US} µs can destroy the LED.",
            )
        self._require_idle()

        self.programmed.pop(index, None)
        # The legacy program reserves at least 20 steps per loop, far more than it
        # uses. The board's real limits are unknown.
        capacity = max(20, 2 * max(len(loop["steps"]) for loop in loops))
        self._call("allocateNewProtocol", index, len(loops), capacity)
        for number, loop in enumerate(loops):
            for mask, cycles in loop["steps"]:
                self._call("addBitmask", index, number, mask, cycles)
            self._call("repeatLoop", index, number, loop["repeats"])
        self._call("setTerminalBitmask", index, end_mask)
        self._check_accepted("being programmed")
        cycles = sum(
            loop["repeats"] * sum(step[1] for step in loop["steps"]) for loop in loops
        )
        self.programmed[index] = cycles / self.clock
        return {"seconds": self.programmed[index]}

    def start(self, index):
        whole(index, "The protocol index", 0, 255)
        self._require_idle()
        if index not in self.programmed:
            raise BoardError("invalid", f"Protocol {index} has not been programmed.")
        self._call("startProtocol", index)
        self._check_accepted("starting")
        return {"seconds": self.programmed[index]}

    def set_output(self, mask):
        whole(mask, "The output mask", 0, MASK_LIMIT)
        if mask & MEASURING_LIGHT:
            raise BoardError(
                "unsafe", "Measuring lights can only be pulsed by a protocol."
            )
        self._require_idle()
        self._call("changeOutputBitmask", mask)
        self._check_accepted("changing the lights")
        return {}

    def stop(self):
        self._require_connection()
        self._lights_off()
        return {}

    def disconnect(self):
        if self.connected:
            try:
                self._lights_off()
            finally:
                self.connected = False
                self.library.call("closeChrisBlasterConnection")
        return {}


OPERATIONS = (
    "hello",
    "connect",
    "status",
    "program",
    "start",
    "set_output",
    "stop",
    "disconnect",
)


def answer(board, line):
    request_id = None
    try:
        request = json.loads(line)
        if not isinstance(request, dict):
            raise ValueError("a request must be a JSON object")
        request_id = request.pop("id", None)
        operation = request.pop("op", None)
        if operation not in OPERATIONS:
            raise ValueError(f"unknown operation {operation!r}")
        result = getattr(board, operation)(**request)
        return {"id": request_id, "ok": True, "result": result}
    except BoardError as exc:
        code, message = exc.code, str(exc)
    except (ValueError, TypeError) as exc:
        code, message = "invalid", f"Bad request: {exc}"
    except OSError as exc:  # ctypes reports a crash inside the DLL this way.
        code, message = "board", f"The timing board DLL crashed: {exc}"
    return {"id": request_id, "ok": False, "code": code, "message": message}


def serve(board, requests, responses):
    """Answer requests until the input closes, then turn the lights off."""
    try:
        for line in requests:
            print(json.dumps(answer(board, line)), file=responses, flush=True)
    finally:
        board.disconnect()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--dll", help="path to ChrisBlasterWindowsHost.dll")
    source.add_argument("--simulate", action="store_true")
    parser.add_argument("--driver-dir", help="folder that holds dpcutil.dll")
    args = parser.parse_args(argv)

    def load_library():
        if args.simulate:
            return SimulatedLibrary()
        return DllLibrary(args.dll, args.driver_dir)

    # Ctrl+C reaches the helper too. Leave the shutdown to the closing input.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    try:
        serve(Board(load_library), sys.stdin, sys.stdout)
    except BoardError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
