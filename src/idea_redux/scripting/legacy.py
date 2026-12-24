"""Translate IDEA Spec text into a bounded, read-only experiment plan.

See run_the_script and Advance_Script in legacy/.../ubi_2.4.vb. The original
reader splits fields before interpreting commands. Argument counts can depend
on settings chosen at runtime, including inside loops and subroutines.
"""

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

from ..experiment import Experiment, Measurement, Step


class ScriptError(ValueError):
    """A script could not be resolved at the indicated source location."""


@dataclass(frozen=True)
class Token:
    value: str
    source: str


MAX_COMMANDS = 10_000
MAX_FIELDS = 100_000
MAX_LIGHTS = 32
DEFAULT_PULSE_WIDTHS = ("20u",) * MAX_LIGHTS
MARKER = "TEXT OF SCRIPT FILE USED:"


def _read(path: Path) -> str:
    with path.open("rb") as stream:
        data = stream.read(2_000_001)
    if len(data) > 2_000_000:
        raise ScriptError(f"{path.name}: script exceeds 2 MB")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252")


def _comment_tail(raw: str) -> str:
    """Return comment text the original reader would run as commands.

    VB's Input() splits each line at commas before comments are removed, so a
    comment ends at its first comma. Later pieces are live until the next quote.
    """
    pieces = raw.split(",")
    first = next((i for i, piece in enumerate(pieces) if "'" in piece), len(pieces))
    live = (piece.partition("'")[0].strip() for piece in pieces[first + 1 :])
    return ", ".join(piece for piece in live if piece.strip("(); \t"))


def _tokens(text: str, name: str, warnings: list[str], folder: Path | None = None):
    lines = text.splitlines()
    start = lines.index(MARKER) + 1 if MARKER in lines else 0
    depth = 0
    include_count = 0
    for number, raw in enumerate(lines[start:], start + 1):
        source = f"{name}:{number}"
        line = raw.partition("'")[0].strip()
        if start and line.startswith("*****"):
            break
        tail = _comment_tail(raw)
        if tail:
            warnings.append(
                f"{source}: the original program ends this comment at its first comma and "
                f"reads {tail[:80]!r} as commands. Redux ignores the whole comment."
            )
        if not line:
            continue
        include = re.fullmatch(r"(?:>\s*(.+)|include\((.+)\))", line, re.I)
        if include:
            include_count += 1
            if include_count > 32:
                raise ScriptError(f"{source}: too many includes")
            if folder is None or depth:
                raise ScriptError(f"{source}: include requires a top-level script file")
            relative = (include[1] or include[2]).strip().replace("\\", "/")
            target = (folder / relative).resolve()
            if not target.is_relative_to(folder) or target.suffix.lower() not in (".txt", ".scr"):
                raise ScriptError(
                    f"{source}: include must be a local .txt or .scr under the script folder"
                )
            try:
                content = _read(target)
            except OSError as exc:
                raise ScriptError(f"{source}: cannot read {relative}") from exc
            yield from _tokens(content, relative, warnings)
            continue

        for char in line:
            if char == "(":
                depth += 1
                opening = source
            elif char == ")":
                depth -= 1
                if depth < 0:
                    raise ScriptError(f"{source}: unexpected closing parenthesis")
        if re.search(r"[(,]\s*[,)]", line):
            raise ScriptError(f"{source}: empty argument")
        # VB uses -- for subtraction so a single minus can prefix a number.
        for field in re.split(r"[,();]|(--|[=+*/])", line):
            if field and field.strip():
                yield Token(field.strip().lower(), source)
    if depth:
        raise ScriptError(f"{opening}: missing closing parenthesis")


def load_script(path: Path) -> Experiment:
    """Read a script, allowing one level of local includes."""
    warnings = []
    return _compile(_tokens(_read(path), path.name, warnings, path.resolve().parent), warnings)


def parse_script(text: str) -> Experiment:
    """Parse standalone source in memory without opening any files."""
    warnings = []
    return _compile(_tokens(text, "script", warnings), warnings)


def _compile(tokens, warnings: list[str]) -> Experiment:
    fields = []
    for token in tokens:
        if len(fields) >= MAX_FIELDS:
            raise ScriptError(f"{token.source}: too many script fields")
        if len(token.value) > 512:
            raise ScriptError(f"{token.source}: field exceeds 512 characters")
        fields.append(token)
    if not fields:
        raise ScriptError("No script commands found")
    return _Reader(fields, warnings).compile()


def _number(value: str) -> Decimal:
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e-?\d{1,2})?", value):
        raise ValueError(f"expected a number, got {value!r}")
    return Decimal(value)


def _integer(value: str, minimum: int = 0) -> int:
    # Script arithmetic can yield whole numbers such as 75.0.
    try:
        number = _number(value)
    except ValueError:
        number = None
    if number is None or number != int(number) or number < minimum:
        raise ValueError(f"expected an integer of at least {minimum}, got {value!r}")
    return int(number)


def _seconds(value: str) -> Decimal:
    units = {"s": 0, "m": -3, "u": -6, "n": -9}
    suffix = value[-1]
    seconds = _number(value[:-1] if suffix in units else value).scaleb(units.get(suffix, 0))
    if seconds < 0:
        raise ValueError("negative duration")
    return seconds


# Fixed-arity commands are retained for inspection, including file and device
# operations. No step in this module dispatches to a driver or opens an output.
_NO_ARGS = set(
    """
    set_base_file auto_base_file note_query record_script shut_down resetint
    upload_protocol upload m_trace m_trace_r offset clear_gain_window auto_gain
    kin_mode delta_a ratio_calc normalize_to_integration_time purge_file home_wheel
    plot_clear combine_json json
""".split()
)
_ONE_ARG = set(
    """
    number_protocols current_protocol number_traces current_trace trace_protocol
    wait save_mode time_mode trace_note trace_label gain_slop gain_target ref_channel
    ref_mode set_base_file_pre record_events make_note append_base
    dointsteps disengageaftermove delaybeforemove delayafteremove engagemono
    move_every increase_wl set_temperature set_external_par set_spnm step_delay
    set_lambda set_linear set_linear_index protocol_label m_number_loops
    m_separate_reference_trace baseline_start baseline_end laser m_number_measuring_lights
    m_pre_pulse_light pre_pulse_light m_pre_pulse_measuring_light
    m_pre_pulse_actinic_intensity m_pre_pulse_xe m_pre_pulse_blue m_pre_pulse_far_red
    m_pre_pulse_sat in_channel meas_in_channel aux_in_channel ref_in_channel
    ref_channel_number aux_ref_in_channel aux_ref_channel spec_mode intstepmode
    intstepsize start_lambda delta_lambda xe_intensity f_shutter stir delta_a_s
    zero_point load_file blocking_filter wheel_position give_flash nmp detector_gain
    gain adc_gain mass_flow_2 mass_flow_room mass_flow_3 mass_flow_scrub intensity
    blue_actinic flash leaf_actinic far_red recovery_number_points no_plot plot_file
    plot_raw plot_delta plot_delta_linear plot_ref add_plot_raw add_plot_delta
    add_plot_delta_linear add_plot_ref calc_delta aux_plot_raw aux_plot_delta
    aux_plot_delta_linear aux_plot_ref aux_add_plot_raw add_aux_plot_raw
    aux_add_plot_delta add_aux_plot_delta aux_add_plot_delta_linear
    aux_add_plot_ref add_aux_plot_ref aux_calc_delta record_files att_sat
""".split()
)
_FIXED = {
    **dict.fromkeys(_NO_ARGS, 0),
    **dict.fromkeys(_ONE_ARG, 1),
    "beep": 2,
    "set_servo": 2,
    "message": 2,
    "subtract": 3,
    "dice_average": 3,
    "simmer": 3,
    "graph_labels": 6,
}
_LOOP_FIELDS = set(
    """
    m_intensity m_far_red m_blue_actinic m_flash m_leaf_actinic xe_flash q_switch
    m_pulse_set m_take_data m_pre_pulse pre_pulse m_pre_pulse_delay pre_delay
""".split()
)
_LIGHT_FIELDS = set(
    """
    measuring_pulse_duration wasp_pulse_duration m_plot_trace m_measuring_light
    m_measuring_light_names wasp m_choke_actinic m_detector_gain m_set_auto_gain
    m_reference_gain
""".split()
)
# VB stores these in Short or Integer variables.
_WHOLE = set(
    """
    number_protocols number_traces current_protocol current_trace trace_protocol
    m_number_loops m_number_measuring_lights baseline_start baseline_end in_channel
    ref_channel_number m_take_data m_far_red m_intensity m_measuring_light m_pulse_set
""".split()
)
_INTERVALS = {"m_measuring_interval", "l_measuring_interval"}
_TIMES = _INTERVALS | {
    "measuring_pulse_duration",
    "wasp_pulse_duration",
    "m_pre_pulse",
    "pre_pulse",
    "m_pre_pulse_delay",
    "pre_delay",
}


class _Reader:
    def __init__(self, tokens: list[Token], warnings: list[str]):
        self.tokens = tokens
        self.pos = 0
        self.labels = {}
        for index, token in enumerate(tokens):
            if token.value.endswith("|"):
                name = token.value[:-1]
                if name in self.labels:
                    raise ScriptError(f"{token.source}: duplicate label {name}")
                self.labels[name] = index + 1
        self.calls = []
        self.loops = []
        self.variables = {}
        self.arrays = {}
        self.indices = {}
        self.protocols = {}
        self.traces = {}
        self.protocol = self.trace = 1
        self.protocol_count = self.trace_count = None
        self.remaining = MAX_FIELDS
        self.warnings = warnings
        self.hazards = []

    def _pop(self) -> str:
        if self.pos == len(self.tokens):
            raise ValueError("missing argument")
        self.remaining -= 1
        if self.remaining < 0:
            raise ValueError("expanded script exceeds the field limit")
        value = self.tokens[self.pos].value
        self.pos += 1
        return value

    def _value(self) -> str:
        value = self._pop()
        if value.startswith("%"):
            raise ValueError("machine-specific settings are unavailable")
        if not value.startswith("@"):
            return value
        name = value[1:]
        index = _integer(self._pop())
        if index not in self.variables.get(name, {}):
            raise ValueError(f"undefined variable @{name}({index})")
        return self.variables[name][index]

    def _argument(self, command: str) -> str:
        value = self._value()
        if value != "v" or command not in {
            "wait",
            "intensity",
            "current_trace",
            "m_intensity",
            "message",
        }:
            return value
        key = _integer(self._value())
        index = self.indices.get(key, 1)
        if key not in self.arrays or not 1 <= index <= len(self.arrays[key]):
            raise ValueError(f"undefined array element {key} at index {index}")
        return self.arrays[key][index - 1]

    def _rounded(self, value: str, source: str, minimum: int | None = 0) -> str:
        """Round to a whole number as VB does when storing Val() in a Short."""
        number = _number(value)
        whole = int(number.to_integral_value(ROUND_HALF_EVEN))
        if minimum is not None and whole < minimum:
            raise ValueError(f"expected an integer of at least {minimum}, got {value!r}")
        if whole != number:
            self.warnings.append(
                f"{source}: {value} is rounded to {whole}, as in the original program."
            )
        return str(whole)

    def _array(self, name: str):
        key = _integer(self._value())
        if name == "v_array":
            count = _integer(self._value(), 1)
            values = tuple(self._value() for _ in range(count))
            for value in values:
                _number(value)
            self.arrays[key] = values
            self.indices[key] = 1
        elif key not in self.arrays:
            raise ValueError(f"undefined array {key}")
        elif name == "array_index":
            self.indices[key] = _integer(self._value(), 1)
        else:
            self.indices[key] += 1 if name == "inc_array" else -1

    def _assign(self, name: str, source: str):
        if name not in self.variables:
            raise ValueError(f"undeclared variable {name}")
        index = _integer(self._value())
        op = self._pop()
        value = _number(self._value())
        previous = _number(self.variables[name].get(index, "0"))
        if op == "+":
            value = previous + value
        elif op in ("--", "-"):
            if op == "--" and value:
                # The original reader leaves the second minus on the value.
                self.warnings.append(
                    f"{source}: the original program does not subtract with '--'. A plain "
                    f"number is added instead. Redux subtracts {value.normalize():f}."
                )
            value = previous - value
        elif op == "*":
            value = previous * value
        elif op == "/":
            if not value:
                raise ValueError("division by zero")
            value = previous / value
        elif op != "=":
            raise ValueError(f"unsupported variable operator {op}")
        if abs(value.adjusted()) > 99:
            raise ValueError("variable outside supported numeric range")
        self.variables[name][index] = format(value.normalize(), "f")

    def compile(self) -> Experiment:
        steps = []
        for _ in range(MAX_COMMANDS):
            if self.pos == len(self.tokens):
                break
            token = self.tokens[self.pos]
            name = token.value
            try:
                self._pop()
                if name == "end":
                    break
                if name == "lb":
                    loop_id = _integer(self._value())
                    count = _integer(self._value())
                    if not count:
                        self.warnings.append(
                            f"{token.source}: lb({loop_id}, 0) runs its contents once, "
                            "as in the original program."
                        )
                    self.loops.append((loop_id, count, self.pos, len(self.calls)))
                elif name == "le":
                    loop_id = _integer(self._value())
                    if not self.loops:
                        raise ValueError("loop end without lb")
                    expected, count, start, depth = self.loops.pop()
                    if expected != loop_id or depth != len(self.calls):
                        raise ValueError(f"loop end does not match lb({expected}, ...)")
                    if count > 1:
                        self.loops.append((loop_id, count - 1, start, depth))
                        self.pos = start
                elif name == "sub":
                    label = self._value()
                    if label not in self.labels:
                        raise ValueError(f"unknown subroutine {label}")
                    if len(self.calls) >= 36:
                        raise ValueError("subroutine call depth exceeded")
                    self.calls.append(self.pos)
                    self.pos = self.labels[label]
                elif name == "return":
                    if not self.calls:
                        raise ValueError("return outside a subroutine")
                    if self.loops and self.loops[-1][3] == len(self.calls):
                        raise ValueError("unclosed loop in subroutine")
                    self.pos = self.calls.pop()
                elif name.endswith("|"):
                    continue
                elif name in {"v_array", "array_index", "inc_array", "dec_array"}:
                    self._array(name)
                elif name.startswith("!"):
                    self.variables[name[1:]] = {}
                elif name.startswith("#"):
                    self._assign(name[1:], token.source)
                else:
                    steps.append(self._step(name, token.source))
            except ValueError as exc:
                raise ScriptError(f"{token.source}: {name}: {exc}") from exc
        else:
            raise ScriptError(f"{token.source}: exceeded {MAX_COMMANDS} commands")
        if self.loops:
            raise ScriptError(f"{token.source}: missing le({self.loops[-1][0]})")
        if self.calls:
            raise ScriptError(f"{token.source}: missing return")
        return Experiment(tuple(steps), tuple(dict.fromkeys(self.hazards + self.warnings)))

    def _step(self, name: str, source: str) -> Step:
        protocol = self.protocols.setdefault(self.protocol, {})
        trace = self.traces.setdefault(self.trace, {})
        loops = int(protocol.get("m_number_loops", ("0",))[0])
        lights = int(protocol.get("m_number_measuring_lights", ("1",))[0])
        if name in _LOOP_FIELDS | _INTERVALS:
            if not loops:
                raise ValueError("set m_number_loops first")
            count = loops * lights if name in _INTERVALS else loops
        elif name in _LIGHT_FIELDS:
            count = lights
        elif name in {"servo_positions", "extract_points_delta", "extract_points_raw"}:
            first = self._value()
            size = self._value()
            data = tuple(self._value() for _ in range(_integer(size, 1)))
            return Step(source, name, (first, size, *data))
        elif name in _FIXED:
            count = _FIXED[name]
        else:
            raise ValueError("unknown command or extra argument")

        args = tuple(self._argument(name) for _ in range(count))
        if name in _WHOLE:
            args = tuple(self._rounded(value, source) for value in args)
        elif name in {"intensity", "far_red"}:
            args = tuple(self._rounded(value, source, None) for value in args)
        measurement = None
        wait = Decimal(0)
        if name == "number_protocols":
            self.protocol_count = _integer(args[0], 1)
            self.protocols.clear()
            self.protocol = 1
        elif name == "number_traces":
            self.trace_count = _integer(args[0], 1)
            self.traces.clear()
            self.trace = 1
        elif name == "current_protocol":
            self.protocol = _integer(args[0], 1)
            self._check_protocol(self.protocol)
        elif name == "current_trace":
            self.trace = _integer(args[0], 1)
            if self.trace_count and self.trace > self.trace_count:
                raise ValueError("trace exceeds number_traces")
            linked = self.traces.get(self.trace, {}).get("trace_protocol")
            if linked:
                self.protocol = int(linked)
                self._check_protocol(self.protocol)
        elif name == "trace_protocol":
            self._check_protocol(_integer(args[0], 1))
            trace[name] = args[0]
        elif name in ("save_mode", "time_mode"):
            choices = (
                {"file_replace", "overwrite", "average_into", "file_append", "sequential"}
                if name == "save_mode"
                else {"sequential", "from_zero"}
            )
            if args[0] not in choices:
                raise ValueError(f"invalid mode {args[0]}")
            trace[name] = args[0]
        elif name == "wait":
            wait = _seconds(args[0])
            # VB reads the leading number, ignores any unit and rounds to a Long.
            number = _number(args[0].rstrip("smun"))
            original = number.to_integral_value(ROUND_HALF_EVEN)
            if original != wait:
                self.warnings.append(
                    f"{source}: the original program waits {original:f} s for "
                    f"wait({args[0]}). Redux reads it as {wait.normalize():f} s."
                )
        elif name in {
            "stir",
            "f_shutter",
            "set_temperature",
            "set_external_par",
        }:
            _number(args[0])
        elif name in ("m_number_loops", "m_number_measuring_lights"):
            limit = 100 if name == "m_number_loops" else MAX_LIGHTS
            if _integer(args[0], 1) > limit:
                raise ValueError(f"maximum is {limit}")
            if name == "m_number_loops":
                loops = int(args[0])
                # VB enables acquisition for the active loops only.
                previous = protocol.get("m_take_data", ())
                protocol["m_take_data"] = ("1",) * loops + previous[loops:]
            protocol[name] = args
        elif name in _LOOP_FIELDS | _LIGHT_FIELDS | _INTERVALS:
            for value in args:
                if name in _TIMES:
                    seconds = _seconds(value)
                    if name == "measuring_pulse_duration" and seconds > Decimal("0.0004"):
                        self.hazards.append(
                            f"{source}: {value} exceeds the legacy 400 µs pulse warning threshold."
                        )
                elif name != "m_measuring_light_names":
                    _number(value)
            # VB keeps one slot per loop and light, and writes only the active ones.
            # Lowering a count hides later slots and raising it exposes them again.
            if name in _INTERVALS:
                slots = protocol.setdefault("intervals", {})
                for index, value in enumerate(args):
                    slots[divmod(index, lights)] = value
            else:
                default = DEFAULT_PULSE_WIDTHS if name == "measuring_pulse_duration" else ()
                protocol[name] = args + protocol.get(name, default)[count:]
        elif name in ("m_trace", "m_trace_r"):
            measurement = self._measurement(protocol, trace, loops, lights)
        return Step(source, name, args, measurement, wait)

    def _measurement(self, protocol, trace, loops: int, lights: int) -> Measurement:
        if not loops:
            raise ValueError("set m_number_loops first")
        self.remaining -= loops * lights
        if self.remaining < 0:
            raise ValueError("expanded measurements exceed the field limit")

        def field(key, size, default=None):
            values = protocol.get(key)
            if values is None and default is not None:
                return (default,) * size
            if not values or len(values) < size:
                raise ValueError(f"expected {size} values for {key}")
            return values[:size]

        def intervals():
            slots = protocol.get("intervals", {})
            keys = [(loop, light) for loop in range(loops) for light in range(lights)]
            if not all(key in slots for key in keys):
                raise ValueError(f"expected {len(keys)} values for intervals")
            return [slots[key] for key in keys]

        widths = protocol.get("measuring_pulse_duration", DEFAULT_PULSE_WIDTHS)
        return Measurement(
            protocol=self.protocol,
            trace=self.trace,
            lights=tuple(map(int, field("m_measuring_light", lights))),
            pulse_widths_s=tuple(map(_seconds, widths[:lights])),
            intervals_s=tuple(map(_seconds, intervals())),
            pulse_counts=tuple(map(int, field("m_pulse_set", loops))),
            intensities=tuple(map(int, field("m_intensity", loops, "0"))),
            take_data=tuple(int(v) > 0 for v in field("m_take_data", loops, "1")),
            far_red=tuple(map(int, field("m_far_red", loops, "0"))),
            save_mode=trace.get("save_mode", "average_into"),
            time_mode=trace.get("time_mode", "from_zero"),
        )

    def _check_protocol(self, number: int):
        if self.protocol_count and number > self.protocol_count:
            raise ValueError("protocol exceeds number_protocols")
