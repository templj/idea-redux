# IDEA Redux

IDEA Redux is a modern reimplementation of David Kramer's IDEA spectrometer software for photosynthesis research.

## Run the desktop app

Install [uv](https://docs.astral.sh/uv/) and run this command from the project directory.

```sh
uv run idea-redux
```

The first launch installs the project dependencies. The window opens in simulation mode with a 12-second preview of two synthetic detector signals. No instrument is required or contacted.

Choose **Run simulation** to play the trace. Pause to inspect voltages by hovering over the plot. Scroll to zoom, drag to pan, or choose **Fit view** to restore the axes. **Reset** returns to the full preview.

## Inspect an archived measurement

Choose **Open .dat…** (⌘O on macOS or Ctrl+O on Windows and Linux), or launch directly into a recording from the project directory.

```sh
uv run idea-redux legacy/IDEASpec_05_07_2019_AK/bin/10000001.dat
```

Select a measuring light to see its own timestamps and voltages. Use the signal menu to isolate the sample or reference, or choose **Stored delta** to inspect the fourth column exactly as saved. Hover to read the nearest recorded point. **Simulation** returns to the synthetic preview. Opening files is read-only.

The viewer expects at least two rows of tab-separated numbers without headers. Each measuring light occupies four columns in order (seconds, sample voltage, reference voltage, stored delta). Timestamps must increase within each light. Calibration tables, empty files and recordings with a clock reset are unsupported.

## Preview an experiment

Choose **Preview script…** to inspect a legacy text script. The preview expands loops, calls and variables without sending instrument commands. [See the syntax guide and compatibility limits](docs/legacy-scripts.md).

```sh
uv run idea-redux legacy/IDEASpec_05_07_2019_AK/bin/_notes.txt
```

## Test

Create a local `test-data/` folder for experiments and recordings. Git ignores files you add there.

```sh
uv run python -m unittest discover -s tests
```

## License

IDEA Redux is licensed under the [MIT License](LICENSE).

## Verify a sequential legacy experiment

Run the accelerated timing simulation and compare it with a folder containing one primary DAT, auxiliary DAT and JSON sidecar per measurement.

```sh
uv run python -m idea_redux.verify "test-data/script.txt" "test-data/recordings"
```

The command prints JSON. It predicts trace numbering, acquisition order, light schedules and relative sample times from the script. It then repeats the timing comparison with recorded pulse widths because automatic gain depends on the instrument. Each timing match requires one start offset consistent with every timestamp after legacy single-precision rounding. The original sequential format adds relative seconds directly to a millisecond start counter.

The verifier also compares recorded channels between JSON and DAT and reprocesses unsmoothed, reference-off `delta_a` from recorded voltages. When the script writes JSON before `delta_a`, only the final DAT contains the updated calculation. A successful exit covers replay and consistency checks. Inspect configured timing matches and first-to-last start times separately.

This is an offline diagnostic for sequential runs. The virtual clock counts explicit waits and trace acquisition, excluding device setup, automatic gain, processing and file I/O. It does not predict optical signals or provide hardware timing guarantees. Pre-pulse and xenon timing are unsupported.
