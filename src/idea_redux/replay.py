"""Read sequential IDEA Spec exports without opening instrument devices."""

from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np

from .simulator import Acquisition, time_map
from .verify import compare


@dataclass
class Frame:
    run: Acquisition
    start_ms: float
    times: np.ndarray
    primary: np.ndarray
    auxiliary: np.ndarray
    labels: list[str]


def read_frame(run: Acquisition, path: Path) -> Frame:
    meta = json.loads(path.read_text(encoding="utf-8-sig"))
    result = compare(run, path, meta, include_arrays=True)
    if result["errors"]:
        raise ValueError(
            f"{path.name} differs from the script or is incomplete: "
            + ", ".join(result["errors"])
        )
    times, _ = time_map(run.measurement, meta["measuring_pulse_duration"])
    if not len(times):
        raise ValueError("No recorded points")
    return Frame(
        run,
        float(meta["start_time"]),
        times,
        result["primary"],
        result["auxiliary"],
        meta["measuring_light_names"],
    )


class ExportReader:
    """Consume a single sequential experiment in script order, retrying partial writes."""

    def __init__(self, folder: Path, runs: list[Acquisition]):
        if not runs or not all(run.saved_json for run in runs):
            raise ValueError("Each sequential acquisition needs a JSON export.")
        self.folder = folder
        self.runs = runs
        self.frames: list[Frame] = []
        self.prefix = None

    def next_frame(self):
        run = self.runs[len(self.frames)]
        suffix = f"_{run.sequence:04}_{run.measurement.trace:04}.dat.json"
        paths = [p for p in self.folder.glob("*.dat.json") if p.name.endswith(suffix)]
        if not paths:
            raise FileNotFoundError(f"Waiting for {suffix}")
        if len(paths) > 1:
            raise ValueError("Choose a folder containing only one experiment.")
        prefix = paths[0].name.removesuffix(suffix)
        if self.prefix is not None and prefix != self.prefix:
            raise ValueError("Different experiment filenames in this folder.")
        frame = read_frame(run, paths[0])
        if self.frames and frame.start_ms < self.frames[-1].start_ms:
            raise ValueError("Acquisition start times are out of order.")
        self.frames.append(frame)
        self.prefix = prefix
        return frame
