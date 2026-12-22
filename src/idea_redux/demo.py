"""Deterministic example voltages for exercising the desktop interface."""

import numpy as np

RATE_HZ = 100
DURATION_S = 12


def example_signals() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return time, sample and reference. These are illustrative waveforms."""
    time = np.arange(DURATION_S * RATE_HZ + 1) / RATE_HZ
    rng = np.random.default_rng(42)
    sample = 0.24 + rng.normal(0, 0.004, time.size)
    reference = 0.63 + rng.normal(0, 0.002, time.size)
    for start, height in [(1, 0.72), (4, 0.56), (7, 0.46), (10, 0.40)]:
        t = time[time >= start] - start
        response = (1 - np.exp(-t / 0.04)) * np.exp(-t / 1.05)
        sample[time >= start] += height * response
        reference[time >= start] += 0.045 * response
    return time, sample, reference
