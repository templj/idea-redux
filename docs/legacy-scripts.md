# Previewing IDEA Spec experiments

Choose **Preview script…** in the desktop app or run the following example from the project directory.

```sh
uv run idea-redux legacy/IDEASpec_05_07_2019_AK/bin/_notes.txt
```

The preview extracts the script following the recorded notes. The **Measurements** tab shows each requested acquisition in order. **Expanded steps** shows the source filename, original line, and resolved command arguments. It also lists commands such as `auto_gain`, `json`, and `plot_raw`. The preview does not drive instruments, run calculations on measurements, sleep, or write output.

The example calls a fluorescence subroutine once, then eight more times in a loop. Each of the nine measurements uses six loops with 100 pulses each. The explicit waits add up to 2,457 seconds, excluding acquisition, device and processing time. The gain test in `rootdata/gain_test.txt` has no explicit acquisitions, so only the steps tab appears.

## Example

Save this as a plain text file with a `.txt` or `.scr` extension.

```text
' Two acquisitions with different actinic intensities
number_protocols(1)
current_protocol(1)
m_number_loops(2)
m_number_measuring_lights(1)
m_measuring_light(3)
measuring_pulse_duration(30u)
l_measuring_interval(2m,2m)
m_pulse_set(100,100)

number_traces(1)
current_trace(1)
save_mode(sequential)
time_mode(from_zero)
!level
#level(1)=60
lb(1,2)
    m_intensity(0,@level(1))
    wait(2)
    m_trace
    #level(1)+20
le(1)
end
```

The second loop of each acquisition uses intensity 60, then 80. The outer `lb` and `le` pair repeats script commands. The separate `m_number_loops` setting counts phases inside one measurement.

## Reading legacy syntax

- Commands are case insensitive. An apostrophe starts a comment. Commas, parentheses, semicolons and newlines separate fields. The reader also accepts the archived one-field-per-line format.
- Set the loop and light counts before entering their lists. Pulse widths and light IDs take one field per light. Pulse counts and intensities take one per loop. Intervals take one per light within each loop, in order. `l_measuring_interval` and `m_measuring_interval` are aliases.
- Each protocol starts with one active light and a 20 µs pulse width in every light slot. `measuring_pulse_duration(25u)` followed by `m_number_measuring_lights(2)` therefore gives 25 µs and 20 µs in a new protocol. Changing a loop or light count keeps every earlier value, so lowering a count hides the later slots and raising it exposes them again. The preview shows configured settings only. During acquisition, `auto_gain` can adjust pulse widths based on detector readings.
- Durations use seconds by default. The suffixes `s`, `m`, `u` and `n` mean seconds, milliseconds, microseconds and nanoseconds. The preview flags measuring pulses above the original application's 400 µs warning threshold. This is a format preview, with no hardware safety validation.
- Declare an indexed variable with `!name`, assign with `#name(1)=20`, and read with `@name(1)`. The update operators are `+`, `--`, `*` and `/`. The older `v_array`, `array_index`, `inc_array` and `dec_array` commands support indexed numeric lists.
- Call a subroutine with `sub(name)`. Place its `name|` label after `end` and terminate it with `return`. Nested calls and counted loops expand in the preview.
- File previews can include a local script with `>relative/path.txt` or `include(relative/path.txt)` on its own line. Includes must stay under the script directory and cannot be nested. The reader accepts UTF-8 and falls back to Windows-1252.

## Where the original program behaves differently

The preview warns when a script uses one of these forms. The first warning appears at the top, and the full list is under **Expanded steps**.

| Script text | Original program | Redux |
| --- | --- | --- |
| `wait(500m)` | Ignores the unit and waits 500 s | Waits 0.5 s |
| `wait(2.5)` | Rounds to whole seconds, with halves going to the even number (2 s) | Waits 2.5 s |
| `#x(1)--20` | Adds 20 | Subtracts 20 |
| `' settle, wait(60)` | Ends the comment at the comma and runs `wait(60)` | Ignores the whole comment |

`#x(1)-(20)` subtracts in both. Redux follows the original in two other cases, also with a warning. `lb(1,0)` runs its contents once, and fractional values for whole-number settings such as `m_intensity` are rounded, with halves going to the even number.

## Compatibility and future syntax

The reference is [run_the_script](../legacy/IDEASpec_05_07_2019_AK/ubi_2.4.vb#L3884). Tests compare the archived example scripts with the corresponding flattened token files and verify selected measurement settings. This does not establish equivalence with the running Windows application.

The reader checks control flow, argument counts for supported commands, and core protocol settings. Many device, analysis and file commands appear only as steps. It cannot resolve machine-specific `%` settings, dynamic `link` scripts or every historical command variant. Unknown commands on the expanded path produce an error with a source location. The reader limits expansion to 10,000 commands, a 100,000-field budget and 36 nested calls.

The [legacy reader](../src/idea_redux/scripting/legacy.py) exposes `load_script(path)` for files and `parse_script(text)` for standalone text. Both produce an immutable [Experiment](../src/idea_redux/experiment.py) with ordered steps, explicit waits and measurement snapshots. The snapshots use seconds and numeric values. Other operations retain their legacy names and arguments for inspection. A future syntax can target the same model as we give more operations typed representations.
