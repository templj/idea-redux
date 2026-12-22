# IDEA Redux

IDEA Redux is a modern reimplementation of David Kramer's IDEA spectrometer software for photosynthesis research.

## Run the desktop app

Install [uv](https://docs.astral.sh/uv/) and run this command from the project directory.

```sh
uv run idea-redux
```

The first launch installs the project dependencies. The window opens in simulation mode with a 12-second preview of two synthetic detector signals. No instrument is required or contacted.

Choose **Run simulation** to play the trace. Pause to inspect voltages by hovering over the plot. Scroll to zoom, drag to pan, or choose **Fit view** to restore the axes. **Reset** returns to the full preview.

## Test

```sh
uv run python -m unittest discover -s tests
```

## License

IDEA Redux is licensed under the [MIT License](LICENSE).
