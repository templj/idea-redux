"""Compare a simulated sequential experiment to an original IDEA Spec export."""

import argparse
import json
from pathlib import Path

import numpy as np

from .scripting.legacy import load_script
from .simulator import Acquisition, simulate, time_map


def delta_a(sample, baseline):
    """Reproduce VB Delta_A_calculate_smooth_reference with ref_mode=0."""
    first, last = baseline
    if not 1 <= first < last <= len(sample):
        raise ValueError("Invalid delta_a baseline")
    # Legacy uses an inclusive range but divides by the difference, not the count.
    data = sample.astype(np.float32)
    base = data[first - 1 : last].cumsum(axis=0)[-1] / (last - first)
    return -np.log((data / base).astype(float))


def _printed(values):
    """Legacy positive Single values were written with seven significant digits."""
    values = np.asarray(values, dtype=float)
    units = 10.0 ** (np.floor(np.log10(np.where(values > 0, values, 1))) - 6)
    return np.floor(values / units + 0.5) * units


def matches_time_map(start, times, recorded):
    """Require one common float32 offset to explain every printed timestamp.

    Sequential mode in Dirk_Save adds an elapsed millisecond counter directly
    to relative seconds. The JSON start is also rounded, so enumerate only the
    possible Singles that print as that start. Never fit offsets per point.
    """
    if not np.isfinite(start) or start < 0 or not np.isfinite(times).all():
        return False
    if start == 0:
        candidates = [np.float32(0)]
    else:
        unit = 10.0 ** (np.floor(np.log10(start)) - 6)
        candidates = np.unique(
            np.linspace(start - unit, start + unit, 129, dtype=np.float32)
        )
    relative = times.astype(np.float32)
    for offset in candidates:
        if not np.isclose(_printed(offset), start, rtol=1e-12, atol=0):
            continue
        if np.allclose(_printed(relative + offset), recorded, rtol=1e-12, atol=0):
            return True
    return False


def compare(run: Acquisition, path: Path, data: dict, *, include_arrays=False) -> dict:
    m = run.measurement
    checks = {}
    expected = {
        "protocol_number": m.protocol,
        "trace_number": m.trace,
        "number_loops": len(m.pulse_counts),
        "number_measuring_lights": len(m.lights),
        "measuring_light": list(m.lights),
        "number_pulses": list(m.pulse_counts),
        "actinic_intensity": list(m.intensities),
        "far_red": list(m.far_red),
        "measuring_interval": list(map(float, m.intervals_s)),
        "actinic_intensity_per_point": run.intensity.tolist(),
    }
    for key, value in expected.items():
        if data.get(key) != value:
            checks[key] = "mismatch"

    stem = path.name.removesuffix(".json")
    suffix = f"_{run.sequence:04}_{m.trace:04}.dat"
    if not stem.endswith(suffix):
        raise ValueError(f"expected sequence/trace suffix {suffix}")
    primary = np.loadtxt(path.with_name(stem), ndmin=2)
    aux = np.loadtxt(
        path.with_name(stem.removesuffix(suffix) + "_aux_" + suffix), ndmin=2
    )
    shape = (len(run.times), 4 * len(m.lights))
    for array in (primary, aux):
        if array.shape != shape or not np.isfinite(array).all():
            raise ValueError(
                f"expected finite data of shape {shape}, got {array.shape}"
            )
    if not np.array_equal(primary[:, ::4], aux[:, ::4]):
        checks["auxiliary timestamps"] = "mismatch"

    widths = data["measuring_pulse_duration"]
    changed = widths != list(map(float, m.pulse_widths_s))
    if changed and not run.auto_gain:
        checks["unexpected pulse widths"] = widths
    replay, _ = time_map(m, widths)
    start = data["start_time"] if m.time_mode == "sequential" else 0
    nominal_match = matches_time_map(start, run.times, primary[:, ::4])
    replay_match = matches_time_map(start, replay, primary[:, ::4])
    if not replay_match:
        checks["replayed timestamps"] = "mismatch"
    names = data["measuring_light_names"]
    if len(names) != len(m.lights):
        raise ValueError("Wrong number of light names")
    for light, label in enumerate(names):
        for array, keys in [
            (primary, ("_time", "_I", "_I0", "_calc")),
            (aux, ("auxtime", "_Ia", "_I0a", "_calca")),
        ]:
            for col, key in enumerate(keys):
                # JSON may have been written before delta_a overwrote the DAT file.
                if (
                    array is primary
                    and col == 3
                    and run.delta_a
                    and not run.json_after_delta
                ):
                    continue
                values = np.asarray(data[label + key])
                signal = array[:, light * 4 + col]
                if values.shape != signal.shape or not np.allclose(
                    values, signal, rtol=1e-6 if col else 0, atol=1e-8
                ):
                    checks[label + key] = "JSON/DAT mismatch"
    delta_error = None
    if run.delta_a:
        delta_error = float(
            np.max(abs(delta_a(primary[:, 1::4], run.baseline) - primary[:, 3::4]))
        )
        if not delta_error <= 1e-6:
            checks["delta_a"] = delta_error
    return dict(
        **({"primary": primary, "auxiliary": aux} if include_arrays else {}),
        file=stem,
        protocol=m.protocol,
        trace=m.trace,
        sequence=run.sequence,
        predicted_start_s=run.start_s,
        recorded_start_ms=data["start_time"],
        points=run.times.size,
        changed_widths=changed,
        configured_widths_s=list(map(float, m.pulse_widths_s)),
        recorded_widths_s=widths,
        nominal_timing_match=nominal_match,
        replay_timing_match=replay_match,
        delta_a_max_error=delta_error,
        errors=checks,
    )


def verify(script: Path, folder: Path):
    plan = load_script(script)
    runs = simulate(plan)
    files = [(p, json.loads(p.read_text())) for p in folder.glob("*.dat.json")]
    files.sort(key=lambda pair: pair[1]["start_time"])
    if (
        not runs
        or len(files) != len(runs)
        or len(list(folder.glob("*.dat"))) != 2 * len(runs)
    ):
        raise ValueError(
            f"Expected {len(runs)} acquisitions with one JSON and two DAT files each"
        )
    rows = []
    for run, (path, data) in zip(runs, files, strict=True):
        if not run.saved_json:
            raise ValueError("Each acquisition needs a JSON export")
        rows.append(compare(run, path, data))
    return dict(
        scope="Sequential time-map simulation and recorded-data replay. No hardware or detector-response model.",
        delta_a_checks=sum(r["delta_a_max_error"] is not None for r in rows),
        acquisition_errors=sum(bool(r["errors"]) for r in rows),
        steps=len(plan.steps),
        wait_seconds=float(plan.wait_seconds),
        measurements=len(rows),
        points=sum(row["points"] for row in rows),
        configured_timing_matches=sum(r["nominal_timing_match"] for r in rows),
        replay_timing_matches=sum(r["replay_timing_match"] for r in rows),
        predicted_first_to_last_start_s=runs[-1].start_s - runs[0].start_s,
        recorded_first_to_last_start_s=(
            files[-1][1]["start_time"] - files[0][1]["start_time"]
        )
        / 1000,
        results=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        report = verify(args.script, args.folder)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(any(r["errors"] for r in report["results"]))


if __name__ == "__main__":
    raise SystemExit(main())
