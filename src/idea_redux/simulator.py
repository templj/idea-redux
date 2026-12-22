"""Accelerated, hardware-free simulation of sequential legacy trace acquisition."""

from collections import Counter
from dataclasses import dataclass

import numpy as np

from .experiment import Experiment, Measurement

# GenerateTimeMap in ChrisBlasterIO_V0-05.vb adds 10, 5 and 2 us per light.
OVERHEAD_S = 17e-6


@dataclass
class Acquisition:
    measurement: Measurement
    sequence: int
    start_s: float
    times: np.ndarray
    intensity: np.ndarray
    baseline: tuple[int, int]
    auto_gain: bool
    delta_a: bool = False
    json_after_delta: bool = False
    saved_json: bool = False


def time_map(m: Measurement, widths_s) -> tuple[np.ndarray, float]:
    """Predict sample times in seconds, preserving time spent in unsampled loops."""
    count = len(m.lights)
    if len(widths_s) != count or sum(m.pulse_counts) * count > 2_000_000:
        raise ValueError(
            "Invalid light count or simulation exceeds two million points per trace"
        )
    intervals = np.asarray(m.intervals_s, dtype=float).reshape(-1, count)
    periods = intervals + np.asarray(widths_s, dtype=float) + OVERHEAD_S
    times = np.repeat(periods, m.pulse_counts, axis=0).cumsum()
    if not times.size:
        raise ValueError("Empty acquisition")
    mask = np.repeat(m.take_data, m.pulse_counts)
    return times.reshape(-1, count)[mask] - OVERHEAD_S, float(times[-1])


def simulate(plan: Experiment) -> list[Acquisition]:
    """Advance a virtual clock using only script inputs. Never read recordings here."""
    now = 0.0
    runs = []
    latest = {}
    sequences = Counter()
    protocol = trace = 1
    settings = {}
    links = {}
    total = 0
    for step in plan.steps:
        name, args = step.name, step.arguments
        now += float(step.wait_seconds)
        if name == "number_protocols":
            protocol = 1
            settings.clear()
        elif name == "current_protocol":
            protocol = int(args[0])
        elif name == "number_traces":
            trace = 1
            links.clear()
            latest.clear()
            sequences.clear()
        elif name == "current_trace":
            trace = int(args[0])
            protocol = links.get(trace, protocol)
        elif name == "trace_protocol":
            links[trace] = int(args[0])
        elif name in {"baseline_start", "baseline_end", "auto_gain"}:
            settings[protocol, name] = int(args[0]) if args else True
        elif name in {"pre_pulse", "m_pre_pulse", "xe_flash"}:
            settings[protocol, name] = any(v != "0" for v in args)
        elif step.measurement:
            m = step.measurement
            protocol, trace = m.protocol, m.trace
            if m.save_mode != "sequential":
                raise ValueError(
                    f"{step.source}: only sequential recordings are supported"
                )
            if any(
                settings.get((protocol, k))
                for k in ("pre_pulse", "m_pre_pulse", "xe_flash")
            ):
                raise ValueError(
                    f"{step.source}: pre-pulse and xenon timing are unsupported"
                )
            total += sum(m.pulse_counts) * len(m.lights)
            if total > 5_000_000:
                raise ValueError("Simulation exceeds five million points")
            times, duration = time_map(m, m.pulse_widths_s)
            intensity = np.repeat(m.intensities, m.pulse_counts)[
                np.repeat(m.take_data, m.pulse_counts)
            ]
            sequences[trace] += 1
            baseline = (
                settings.get((protocol, "baseline_start"), 0),
                settings.get((protocol, "baseline_end"), 0),
            )
            run = Acquisition(
                m,
                sequences[trace],
                now,
                times,
                intensity,
                baseline,
                settings.get((protocol, "auto_gain"), False),
            )
            runs.append(run)
            latest[trace] = run
            now += duration
        elif name in {"delta_a", "json"}:
            if trace not in latest:
                raise ValueError(f"{step.source}: no measurement for trace {trace}")
            if name == "delta_a":
                latest[trace].delta_a = True
            else:
                latest[trace].saved_json = True
                latest[trace].json_after_delta = latest[trace].delta_a
    return runs
