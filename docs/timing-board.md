# Timing board helper

The ChrisBlaster timing board switches the lights and triggers the detector readings. Its library, `ChrisBlasterWindowsHost.dll`, is 32-bit, so the 64-bit Python that runs Redux cannot load it. Redux starts a small helper under a second, 32-bit Python and sends it requests.

**This has not been tested on the instrument.** Nothing in the desktop app uses it yet.

| File | Runs in | Purpose |
|---|---|---|
| `src/idea_redux/board_helper.py` | 32-bit Python on Windows | Loads the DLL, checks requests and talks to the board |
| `src/idea_redux/timing_board.py` | Normal Redux Python | Starts the helper and offers it as a `TimingBoard` object |

## Try it without hardware

```sh
uv run python -m idea_redux.timing_board --simulate --triggers
```

The simulated board runs protocols in real time. It is based on the DLL source and on how the legacy program uses the board. How the real board reacts to errors, aborts and very long protocols is a guess.

## First test on the instrument PC

You need the following on the PC.

- Digilent Adept, which provides `dpcutil.dll`. If the legacy program runs there, this is already installed.
- The 32-bit Visual C++ 2010 runtime and .NET Framework 4, which the legacy program needs too.
- 32-bit Python 3.8 or later. Use the "Windows installer (32-bit)" from python.org, or run `uv python install cpython-3.13-windows-x86-none` and then `uv python find cpython-3.13-windows-x86-none` for its path.

Close the legacy program, **switch off the light power supply** and put no sample in the instrument. Then work through these steps.

1. Connect. This sends the lights-off command and reads the clock, which should be about 50 MHz.

   ```sh
   uv run python -m idea_redux.timing_board --python32 "C:\path\to\32-bit\python.exe"
   ```

2. Add `--triggers` to send 500 ADC triggers, each 100 µs long and 2 ms apart, with no lights. An oscilloscope on the ADC trigger line should show that spacing. This checks that the board keeps the times it is given. It does not settle whether the legacy timestamps are right, because that depends on the steps the legacy program sends.
3. With a dummy load or a meter in place of the LEDs, check `set_output`, then `stop` during a protocol. Also end the Redux process from Task Manager during a protocol and confirm that the outputs go off.

The abort command needs particular care in step 3. The DLL provides it, but the legacy program never used it.

If Windows cannot find `dpcutil.dll`, pass its folder with `--driver-dir`. If the board has another name in Adept, pass `--name`.

## Use it from Python

```python
from idea_redux.timing_board import TimingBoard, make_mask

with TimingBoard(simulate=True) as board:
    dark = make_mask(actinic=50)
    pulse = make_mask(actinic=50, measuring_light=1)
    steps = [(dark, board.cycles(10e-3)), (pulse, board.cycles(100e-6))]
    board.program(0, [(100, steps)], end_mask=dark)
    board.run(0)
```

A protocol is a list of loops, each with a repeat count and a list of steps. A step holds one combination of outputs for a number of clock cycles. After the last loop the board holds `end_mask`. Leaving the `with` block turns every light off, including lights in `end_mask`.

The helper runs exactly the steps it is given. Translating a legacy script into steps is separate work, which should wait for the oscilloscope check of the legacy timing.

## Safety

- The lights-off command is sent on connecting, on `stop`, on closing, and when the main program exits or crashes.
- A measuring light that would stay on for more than 400 µs is refused, counting across adjoining steps, repeats and loops. The legacy program warns that longer pulses destroy the LED. `allow_long_pulses=True` overrides this for one protocol.
- A measuring light can never be left on between protocols. There is no override.
- `run` stops the board if a protocol takes much longer than programmed.
- Invalid protocols are refused before anything is sent.

Software cannot cover everything. The lights can stay on in these cases, so keep the light power switch within reach.

- The board stops answering, or its USB cable or the PC fails. The DLL then waits forever. Redux gives up after 15 seconds or more, ends the helper and raises an error saying that the lights may still be on.
- The main program freezes without exiting.
- The helper itself is ended from Task Manager. Reconnecting sends the lights-off command.

"Lights off" means that the board accepted the command. The board cannot confirm the light itself.

## Message format

The helper reads one JSON object per line and answers each with one line. Closing its input turns the lights off and ends it.

```json
{"id": 1, "op": "connect", "name": "Nexys2"}
{"id": 1, "ok": true, "result": {"clock_hz": 50000000, "simulated": false, "state": "idle", "raw_status": 0}}
{"id": 2, "op": "set_output", "mask": 512}
{"id": 2, "ok": false, "code": "unsafe", "message": "Measuring lights can only be pulsed by a protocol."}
```

| Operation | Arguments |
|---|---|
| `hello`, `status`, `stop`, `disconnect` | none |
| `connect` | `name` |
| `program` | `index`, `loops` as `[{"repeats": 1, "steps": [[mask, cycles]]}]`, `end_mask`, `allow_long_pulses` |
| `start` | `index` |
| `set_output` | `mask` |

The status codes for running (`0x0F`) and error (`0xEE`) were read from the compiled DLL, because the header that defined them is missing. Any other value counts as idle. Check `raw_status` during the first hardware test.
