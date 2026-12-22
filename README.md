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

## Test

```sh
uv run python -m unittest discover -s tests
```

## License

IDEA Redux is licensed under the [MIT License](LICENSE).
