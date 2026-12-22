"""Read the tab-separated trace groups written by IDEA Spec's Dirk_Save."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class Trace:
    time: np.ndarray
    sample: np.ndarray
    reference: np.ndarray
    delta: np.ndarray


def load_traces(path: Path) -> list[Trace]:
    """Read one group of four columns per measuring light, in file order."""
    with path.open(encoding="utf-8-sig") as source:
        # Check for empty files explicitly because loadtxt only warns about them.
        first = next((line for line in source if line.strip()), None)
        if first is None:
            raise ValueError("This file is empty.")
        if len(first.rstrip("\r\n").split("\t")) % 4:
            raise ValueError(
                "Expected four tab-separated columns per light "
                "(time, sample, reference, delta)."
            )
        source.seek(0)
        try:
            rows = np.loadtxt(source, delimiter="\t", comments=None, ndmin=2)
        except ValueError as exc:
            raise ValueError("Check for missing columns or nonnumeric values.") from exc

    if len(rows) < 2:
        raise ValueError("A trace needs at least two measurement rows.")
    if not np.isfinite(rows).all():
        raise ValueError("The recording contains missing or infinite values.")
    if np.any(np.diff(rows[:, ::4], axis=0) <= 0):
        raise ValueError("Each light must have increasing timestamps. Check for calibration data or a clock reset.")
    return [Trace(*group.T) for group in np.split(rows, rows.shape[1] // 4, axis=1)]
