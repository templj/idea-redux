"""Resolved experiment data shared by script readers and the desktop preview."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Measurement:
    """Settings at acquisition time. Intervals are in loop-major order."""

    protocol: int
    trace: int
    lights: tuple[int, ...]
    pulse_widths_s: tuple[Decimal, ...]
    intervals_s: tuple[Decimal, ...]
    pulse_counts: tuple[int, ...]
    intensities: tuple[int, ...]
    take_data: tuple[bool, ...]
    far_red: tuple[int, ...]
    save_mode: str
    time_mode: str


@dataclass(frozen=True)
class Step:
    source: str
    name: str
    arguments: tuple[str, ...]
    measurement: Measurement | None = None
    wait_seconds: Decimal = Decimal(0)


@dataclass(frozen=True)
class Experiment:
    steps: tuple[Step, ...]
    warnings: tuple[str, ...] = ()

    @property
    def measurements(self) -> tuple[Measurement, ...]:
        return tuple(s.measurement for s in self.steps if s.measurement is not None)

    @property
    def wait_seconds(self) -> Decimal:
        return sum((s.wait_seconds for s in self.steps), Decimal(0))
