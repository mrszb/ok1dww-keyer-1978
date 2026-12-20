# OK1DWW electronic keyer (1978) — QSPICE model

A QSPICE schematic and simulation of a TTL electronic Morse keyer with dot and dash memories,
published by Boris Kačírek, OK1DWW, in *Amatérské radio* A/2 1978 (pp. 51–55),
*Moderní poloautomatické klíče* — "Modern electronic keyers". The design won the ÚRRk
telegraphy committee's construction contest and was verified by the AR editors.

The article's figure captions call the design "IMK 0" (block diagram: "IMKO") but never say what
the name means, so this project is named after the author's callsign and the year instead.

*Poloautomatický klíč* translates literally as "semi-automatic key", but in English that means
the mechanical bug; this device is an **electronic keyer** (squeeze/iambic capable). See
[docs/article_reference.md](docs/article_reference.md) for a summary of the article, the parts
lists, the connector pinout and a Czech–English glossary.

![Wired schematic preview](ok1dww-keyer-1978_preview.png)

## Quick start

Open **`ok1dww-keyer-1978.qsch`** in QSPICE and run it (0.6 s transient, about 1 s to simulate).
Plot `V(10K1)` (key output), `V(9K1)` (sidetone), `V(7K1)` (clock) against the paddle drives
`V(pdash)`, `V(pdot)`.

Settings, in the `.param` line on the sheet:

| param | default | meaning |
|---|---|---|
| `SPEED` | 1.7k | R22 *rychlost* (speed pot, 0–10 k): 1.7 k ≈ 23 ms per unit, ~52 WPM |
| `TONE` | 5k | R21 trimmer (0–10 k): 5 k ≈ 840 Hz sidetone |
| `MEZERA` | 0 | switch M *mezera*: 0 = 4K1–5K1 (no automatic character space), 1 = 4K1–1K1 (automatic character space) |
| `TEST` | 0 | button T *test*: 1 = key held down (transmitter tuning) |

The paddle presses are PWL sources `VPDASH` / `VPDOT` in the test bench at the bottom of the
sheet (5 V = contact closed).

## What the circuit does

Each paddle contact sets a **first memory** (R/S latch H3A/H3B for dashes, H2A/H2B for dots).
The request moves into a **second memory** (7474 H1A / H1B) — at once through the *stop
overwrite* gate when the keyer is idle, or through the cross-*blocked input* gate on the next
transfer pulse while it is sending, which makes squeeze keying alternate dots and dashes. The
**shaping circuits** (H5A, H6A, H6B, H7A) count clock steps: one step for a dot, three for a
dash, then one step of space; the **end circuits** (H5B, H4C, H4D) start and stop the clock
generator (T3/T4) and, with M in the 5–4 position, add a three-step character space. The
**output gate** H7B drives the open-collector key transistor T1 (10K1) and switches the
T6/T2 sidetone multivibrator through T5 (9K1). The article explains every step:
[docs/article_reference.md](docs/article_reference.md#how-the-circuit-works-obr-2).

## Model

- **Logic:** MH7400 / MH7410 / MH7474 as QSPICE digital gates and D flip-flops, with typical TTL
  delays (15 ns gates, 25 ns flip-flops). The 7474's preset/clear are active-low and QSPICE's
  D-FLOP's active-high, so each driven S/R input has a small inverter (`U<flop>S` / `U<flop>R`)
  that counts as part of that 7474. QSPICE's gates switch between the supply rails, so their
  output-high level is ≈ 5 V, like 74HCT, not the ≈ 3.4 V of real TTL (see *first step* below).
- **Discretes:** values from the article's parts list; T1–T3, T5, T6 as 2N3904, T4 as 2N3906,
  D1–D3 as 1N4148 (standard models on the sheet); original Tesla types are listed in the docs.
- **Front panel** (article's Obr. 5): R22 between 8K1 and 7K1, switch M and button T as
  parameter-controlled switches. Monitor routing switch Z is not modelled.
- **Supply:** ideal 5 V source in place of the article's MAA723H regulator.
- **Test bench** (not in the article): paddle contacts as switches to ground, 1 k pull-up on the
  key output 10K1, 1 k load on 9K1.

## Verification

- The schematic is drawn from the parts list in `tools/keyer_parts.py`, which also writes the
  reference netlist `ok1dww-keyer-1978_ref.cir`. QSPICE's own netlist of the schematic matches the
  reference net for net (no opens, no shorts) — `tools/compare_netlists.py`.
- Simulation of the schematic and of the reference netlist give identical results:

| check | result |
|---|---|
| clock | 22.9 ms per unit at SPEED = 1.7 k; runs only while sending |
| dot / dash | 1 unit on, 1 off / 3 units on, 1 off once the clock is running; an element started from idle has a 1.2-unit first step (27.7 ms), so a dash from idle measures 3.2 units — a modelling effect, see *first step* below |
| squeeze (both paddles) | dash, dot, dash, dot … with 1-unit gaps |
| memory | a dot tapped during a dash follows it |
| MEZERA = 1 | next character waits for a 3-unit character space, as the article describes |
| TEST = 1 | key held down |
| key output | T1 pulls 10K1 to 0.08 V |
| sidetone | 842 Hz at TONE = 5 k (article: 700–1250 Hz) |

- Every signal path of the article's block diagram (Obr. 1) is present.
- **First step after idle is 1.2 units, not 1.** While the keyer is idle, H5B's Q̄ pre-charges
  the clock capacitor C12 through D1 to (gate output-high − one diode drop). After a paddle press,
  C12 discharges through R10 + R22 + R11 until T3/T4 fire at ≈ 0.83 V; from then on T3 recharges
  C12 itself, to ≈ 3.06 V, so the running unit does not depend on the logic family. Only the
  first discharge starts from the gate's level, and QSPICE's rail-to-rail gates pre-charge C12 to
  4.29 V. Simulated with variants of the reference netlist (pre-charge path changed only):

  | pre-charge path | C12 idle | first step | dash from idle |
  |---|---|---|---|
  | model as drawn (rail-to-rail gate, like 74HCT) | 4.29 V | 27.7 ms = 1.2 u | 3.2 u |
  | TTL-like output-high 3.4 V, then D1 | 2.80 V | 20.5 ms = 0.9 u | 2.9 u |
  | rail-to-rail gate + D1 + 1 extra diode | 3.70 V | 25.2 ms = 1.1 u | 3.1 u |
  | rail-to-rail gate + D1 + 2 extra diodes | 3.12 V | 22.4 ms = 1.0 u | 3.0 u |

  The running unit stays 22.9 ms in every case. So a real TTL build sends the first element
  about 10% short (TTL output-high also varies from part to part), and a **74HCT** build sends it
  about 20% long; for 74HCT, two 1N4148 in series with D1 make the first step match the running
  unit. In the model this is a test only — the schematic keeps the article's single D1.

  ![C12 voltage, clock pulses and dash length for three pre-charge variants](docs/first_step.png)

  C12 parks at a different level in each run (grey area, D1 conducting), so the first
  discharge to the 0.83 V firing point takes a different time; after the first pulse all three
  follow the same 3.06 V → 0.83 V cycle. Regenerate the table and chart with
  `uv run tools\first_step_test.py` (variant netlists go to `build/`, which git ignores).
- **Nanosecond glitches on H7B.** When the keyer stops, gates switching on the same clock edge
  produce ~26 ns spikes on H7B (a race set by the model's gate delays); T1's storage time
  stretches them to ~0.2 µs on the key line, far too short to key a transmitter.
  `tools/analyze_run.py` lists them separately from real elements.
- Known behaviour: at power-up QSPICE's flip-flops start with Q = 0, which reads as "dash in
  progress", so the model sends one element and goes idle (real 7474s power up random). With
  MEZERA = 1, dash then dot tapped during the last two units of an element sends only the dash
  (both stop-overwrite gates fire when the keyer goes idle).

## Repository layout

| path | contents |
|---|---|
| `ok1dww-keyer-1978.qsch` | the schematic (generated — edit `tools/keyer_parts.py`, then rebuild) |
| `ok1dww-keyer-1978_ref.cir` | reference netlist (generated by `tools/keyer_parts.py`) |
| `ok1dww-keyer-1978_preview.png` | preview image of the schematic |
| `docs/article_reference.md` | the original article: summary, parts lists, pinout, glossary |
| `tools/keyer_parts.py` | parts list and netlist — single source of truth |
| `tools/build_schematic.py` | draws the `.qsch` with QSPICE's own symbols and routes all wires |
| `tools/compare_netlists.py` | QSPICE netlist of the schematic vs the reference, by connectivity |
| `tools/analyze_run.py` | clock, key-down intervals and sidetone from a `.qraw` |
| `tools/trace_logic.py` | logic-state changes between two times (reference run) |
| `tools/check_layout.py`, `tools/preview_schematic.py` | layout overlap check, preview PNG |
| `tools/first_step_test.py` | first-step-after-idle experiment: pre-charge variants, table, `docs/first_step.png` |

Rebuilding needs Python 3.11+ and [uv](https://docs.astral.sh/uv/); QSPICE is found in its
default folder or via `QSPICE_DIR`. Run from the repository root:

```powershell
uv run tools\keyer_parts.py                   # writes ok1dww-keyer-1978_ref.cir
uv run tools\build_schematic.py               # writes ok1dww-keyer-1978.qsch
& "C:\Program Files\QSPICE\QUX.exe" -Netlist ok1dww-keyer-1978.qsch
uv run tools\compare_netlists.py              # expect: MATCH
& "C:\Program Files\QSPICE\QSPICE64.exe" ok1dww-keyer-1978.cir
uv run tools\analyze_run.py
uv run tools\preview_schematic.py ok1dww-keyer-1978.qsch ok1dww-keyer-1978_preview.png
uv run tools\first_step_test.py               # optional: first-step chart in docs/
```

### Python dependencies

There is no `pyproject.toml` or virtual environment to set up. The tools are standalone scripts,
and the four that need third-party packages declare them in a comment block at the top of the
file ([PEP 723 inline script metadata](https://peps.python.org/pep-0723/)):

```python
# /// script
# requires-python = ">=3.11"
# dependencies = ["spicelib"]
# ///
```

`uv run tools\<script>.py` reads that block, installs the packages into a cached environment
for that script and runs it. Which scripts need what:

| Script | Packages |
|---|---|
| `analyze_run.py`, `trace_logic.py` | `spicelib` (brings `numpy`) — reads QSPICE `.qraw` files |
| `preview_schematic.py` | `matplotlib` |
| `first_step_test.py` | `spicelib`, `matplotlib` |
| all others | standard library only |

The standard-library scripts also run with plain `python tools\<script>.py`. Without uv, install
the packages yourself (`pip install spicelib matplotlib`) and use `python` for all of them.

## Source

Boris Kačírek, OK1DWW: *Moderní poloautomatické klíče*. Amatérské radio, řada A, 2/1978,
pp. 51–55. The article is not reproduced here; this repository is an independent model of the
published circuit.
