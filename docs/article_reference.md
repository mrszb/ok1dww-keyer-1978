# Reference: the original article

**Boris Kačírek, OK1DWW — *Moderní poloautomatické klíče* (Modern electronic keyers).**
*Amatérské radio*, řada A (series A), No. 2, 1978, pp. 51–55. Rubric *Vybrali jsme na obálku*
(cover story); marked *Ověřeno v redakci AR* (verified by the AR editors).

The keyer described is called **IMK 0** (Obr. 1: *Blokové schéma klíče IMKO*, Obr. 2: *Schéma klíče IMK 0*). The article never explains the name, and the two captions spell it differently (IMKO / IMK 0), so this repository is called `ok1dww-keyer-1978`.

This document summarises the article in English for this project. The original scan is not
included in the repository; consult the magazine for the figures and full text.

## Terminology

In Czech amateur usage a *poloautomatický klíč* ("semi-automatic key") is any key that forms
dots and dashes automatically while the operator forms the characters: the mechanical bug as
well as electronic keyers. In English, "semi-automatic key" means the mechanical bug only, so
the correct English term for this device is **electronic keyer** (with dot/dash memories,
squeeze/iambic capable).

| Czech | English |
|---|---|
| poloautomatický klíč | electronic keyer (here); mechanical bug in older usage |
| pastička, „squezze" pastička | paddle, squeeze (dual-lever) paddle |
| tečka / čárka / mezera | dot / dash / space |
| znaková mezera | character (letter) space |
| krok | step = one unit (the length of a dot) |
| 1. / 2. paměť čárky, tečky | 1st / 2nd dash, dot memory |
| blokovaný vstup | blocked input |
| stop přepis | stop overwrite (transfer while stopped) |
| obvody ukončení | end circuits |
| tvarovací obvody, tvarovací hradlo | shaping circuits, shaping gate |
| odbavení čárky / tečky | dash / dot dispatch |
| výstupní hradlo | output gate |
| klíčovací obvod, výstup klíče | keying circuit, key output |
| generátor hodinových impulsů | clock-pulse generator |
| mazání první paměti | clearing (erasing) the first memory |
| čtení z druhé paměti | reading from the second memory |
| stop impuls nulování | stop / reset pulse |
| rychlost | speed |
| odposlech, monitor | sidetone, monitor |
| zdroj | power supply |
| uvádění do chodu | commissioning (bringing into operation) |
| měřicí bod (MB) | test point |

## Background (from the introduction and the editors' note)

- Manual keys make the operator's work harder, lower the quality of sending and limit speed;
  in contests poor keying costs points. Electronic keyers solve this.
- Development went from the mechanical bug, through valve and transistor keyers (whose
  dot/space and dash/space ratios had to be re-adjusted with speed and drifted), to keyers built
  from digital ICs that keep the ratios constant over a wide speed range. In the early 1970s
  the dual-lever *squeeze* paddle and iambic operation became widespread, along with automatic
  character spacing.
- The article aims at a keyer simple and reliable enough to be part of every transmitter, for
  everyday amateur and professional operation and for telegraphy contests. Higher functions
  (automatic word spacing, digital speed display, fixed and RAM memories) are left as later
  additions.
- The editors' note: the IMK 0 won the construction contest announced the previous year by the
  telegraphy committee of the ÚRRk, chosen as a compromise between performance and cost with
  emphasis on simplicity and compactness. The double-sided PCB is harder to make at home (it was
  to be sold by the Svazarm shop, Budečská 7, Praha 2). Without plated-through holes most parts
  must be soldered on both sides; in the verified sample two unplated via holes stopped it from
  working. With pre-tested parts it works at first switch-on. Recommended for training and
  contest use.

## Specifications (*Stručná charakteristika klíče*)

- Constant dash : dot : space ratio.
- Speed range 30–1500 PARIS (characters per minute, i.e. about 6–300 WPM), with the option of a
  narrower range. Clock step 4–200 ms.
- Automatic character space (switchable).
- Squeeze paddle or single-lever paddle.
- TTL ICs and transistors; 5 V supply; current about 75 mA average, 100 mA maximum.

## Principle (Obr. 1, block diagram)

A paddle press is stored in the **first memory**. If the keyer is stopped (irregular keying,
long gaps, or automatic spacing not used, so the clock generator has stopped), the information
goes from the first to the **second memory** through the **stop overwrite** gate. Otherwise it
goes through the **blocked input** gate, which is what makes a squeeze paddle usable. The second
memory, with the **dispatch** and **shaping** circuits, then forms a dot or a dash independently
of the inputs. While an element plus its basic space is being sent, writing the *same* element
into the first memory is blocked from the second memory, but the *opposite* element can be
stored, which makes keying smooth without training. The **end circuits** form the automatic
character space and stop the clock generator.

## How the circuit works (Obr. 2)

Inputs (first and second memory, blocked input, stop overwrite) are identical for dots and
dashes; the article describes the dash side.

- **First memory** H3A/H3B is an R/S flip-flop. S (H3A pin 9) receives the paddle contact;
  R (H3B pin 1) clears it and blocks unwanted writing. Q (H3A pin 8) passes the request either
  through H3D to the R input of the D flip-flop H1A (when stopped) or through H3C to its D input.
  Q̄ (H3B pin 3) blocks simultaneous transfer of a dot from first to second memory; so with both
  squeeze contacts closed, dots and dashes alternate.
- **Second memories** H1A, H1B determine what the keyer does. When either goes to L, H4C and
  H4D (wired as an inverter) set H5B through its S input, which starts the clock generator via
  diode D1.
- **Character space:** H5B also forms the character space. With 5K1 and 4K1 not joined and
  4K1 held H from 1K1 through R1, H5B adds a character space after each character; with 5K1 and
  4K1 joined, no character space is formed.
- **Shaping circuits:** three D flip-flops H5A, H6A, H6B and the three-input gate H7A. Obr. 3
  and Obr. 4 show the waveforms.
- **Dot** (Obr. 3): starts when H1B flips; its Q̄ goes H and through H4B sets H7B high. H5B has
  started the clock; the first clock pulse comes one dot length later (one *step*). H5A's R was
  already released by H5B's Q, while H6A/H6B are held reset by H5A's Q. Pulse 1 flips only H5A
  (D = H); its Q̄ going L ends the dot through H4B and H7B, and H7A prepares L on H5A's D.
  Pulse 2 flips H5A back; the L→H edge on its Q̄ clocks H1A/H1B — the *interrogation and
  transfer pulse* from first to second memories. With nothing stored, H1B returns to its rest
  state, H4C/H4D release H5B's S input, and H5B's Q̄ (stop H) blocks *stop overwrite*; so even a
  dot or dash stored after the basic space is transferred and sent only after the character
  space. Since H4C is now L, H7A prepares H on H5A's D before pulse 3; pulse 3 flips only H5A,
  whose Q releases H6A/H6B. Pulse 4 flips H5A and H6A; H5A's Q̄ produces another transfer pulse,
  and if still nothing is stored, H6A's Q (L→H) flips H5B, ending the dot with a character
  space of three steps.
- **Dash** (Obr. 4): starts when H1A flips; its Q̄ goes H and through H4A sets H7B high. Pulse 1
  flips H5A, releasing H6A/H6B; pulse 2 flips only H6A (a divide-by-two, like H6B); H5B sees L→H
  on its clock but its D is H, so it stays; pulse 3 flips H6A again, its Q̄ L→H flips H6B, whose
  Q̄ going L ends the dash through H4A and H7B; H7A puts L on H5A's D. Pulse 4 flips H5A, resets
  H6A and produces the transfer pulse for H1A/H1B; with nothing stored, H1A returns, H4C/H4D
  release H5B's S and H7A goes H — the same state as after pulse 2 of a dot. From here it is
  identical and ends with pulse 6: a dash with a three-step character space.
- **Clock generator** T3/T4: when stopped, C12 is charged to H from H5B's Q̄ minus the drop of
  D1. After start, C12 discharges through R10, R11 and the speed pot R22. When its voltage is
  0.65 V below T3's base (set by R20, R17 and R11), T3 and T4 switch on: T3 recharges C12 and T4
  forms the clock pulse. R10, R22 or C12 set the speed range; 4–200 ms per step, i.e. tempo
  30–1500 PARIS.
- **Sidetone and output:** T6/T2 form a multivibrator, switched by T5 through R16 and D3 from the
  output gate H7B; 700–1250 Hz, set with trimmer R21. From the same point, R19 and D2 drive the
  open-collector output transistor T1.

## Construction and external wiring (Obr. 5, 6, 7)

- Double-sided PCB **M06** (Obr. 6 component layout, Obr. 7 both copper sides), arranged for
  easy assembly and measurement and laid out to work in strong RF fields.
- All inputs and outputs on connector **K1 (WK 46206)**, so the keyer is a module for any
  transmitter.
- Obr. 5: supply and connector wiring. **T** (*test*) keys continuously for tuning;
  **M** (*mezera*) switches automatic character spacing on/off; **R22** (*rychlost*) sets the
  speed. 9K1 gives a signal for the receiver's AF stage, or headphones of any impedance between
  9K1 and 11K1. Jacks: paddle (*pastička*), monitor I, monitor II / external source (selected by
  switch Z), key output (*výstup klíče*).

| K1 pin | function |
|---|---|
| 1K1 | output-gate enable (H7B pin 9), R1 pull-up; T grounds it (key down) |
| 2K1 | +5 V |
| 3K1 | dot paddle contact |
| 4K1 | H5B clear: M to 5K1 (no space) or to 1K1 (automatic character space) |
| 5K1 | H4C output |
| 6K1 | dash paddle contact |
| 7K1 | clock pulses (R11), one end of R22 |
| 8K1 | other end of R22 (via R10 to C12) |
| 9K1 | sidetone output (C5) |
| 10K1 | key output, open collector of T1 |
| 11K1, 12K1 | ground |

## Power supply (Obr. 5, *Rozpiska součástek zdroje*)

Bridge rectifier D1–D4 from a mains transformer (not drawn; secondary 10–15 V) or an external
DC source of 10–20 V; about 80 mA. Regulator MAA723H (H1) with series pass transistor KU611 (T1)
to +5 V.

| Ref | Value / type | Ref | Value / type |
|---|---|---|---|
| R1 | TR 151, 2.4 kΩ | C1 | TE 986, 500 µF |
| R2 | TR 151, 7.5 kΩ | C2 | TE 005, 20 µF |
| R3 | TR 151, 30 kΩ | C3 | TE 005, 20 µF |
| R4 | TR 151, 1.3 kΩ | C4 | TK 783, 47 nF |
| R5 | TR 151, 3.3 kΩ | C5 | TE 003, 100 µF |
| R6 | TR 151, 1.6 kΩ | C6 | TC 281, 270 pF |
| R7 | TR 635, 10 Ω | C7 | TE 002, 200 µF |
| R8 | not fitted | D1–D4 | KY132/150 |
| R9 | TR 151, 1 kΩ | D5 | KY130/150 |
| R10 | TR 151, 1 MΩ | T1 | KU611 |
| | | H1 | MAA723H |

## Commissioning (*Uvádění do chodu*)

With tested ICs and transistors, bringing the keyer up is easy; the faults to expect are broken
tracks and solder bridges. Procedures assume the ICs are soldered in (with sockets, pulling an
IC helps).

- Check the clock generator at test point **MB1** with an oscilloscope. If the generator cannot
  be started with the external controls, unsolder one lead of D1 — it should then run.
- Check the logic with an ordinary meter at **MB2**, and the levels at gate and flip-flop inputs
  and outputs against the description of the idle state.
- If the generator works but will not start: pressing the paddle towards dots (or dashes) must
  change the level on R of H1B (or H1A) from H to L. With the first memories and stop overwrite
  working, the same change on S of H5B shows the second memories work; it must happen when a dot
  or dash is pressed.
- Faults in the shaping circuits show in various ways but are easy to fix knowing how the D
  flip-flops work.

## Keyer parts list (*Rozpiska součástek klíče*)

Original Czech (Tesla) types, and what the QSPICE model uses.

| Ref | Original | Value | Model |
|---|---|---|---|
| R1 | TR 151 | 3.3 kΩ | 3.3 kΩ |
| R2, R3 | TR 151 | 100 Ω | 100 Ω |
| R4, R5 | TR 151 | 3.9 kΩ | 3.9 kΩ |
| R6 | TR 151 | 0.1 MΩ | 100 kΩ |
| R7 | TR 151 | 150 Ω | 150 Ω |
| R8 | TR 191 | 10 Ω | 10 Ω |
| R9 | TR 151 | 1 kΩ | 1 kΩ |
| R10\* | TR 151 | 3.3 kΩ | 3.3 kΩ |
| R11 | TR 191 | 82 Ω | 82 Ω |
| R12, R14 | TR 151 | 18 kΩ | 18 kΩ |
| R13 | TR 191 | 22 Ω | 22 Ω |
| R15 | TR 151 | 1 kΩ | 1 kΩ |
| R16, R19 | TR 151 | 6.8 kΩ | 6.8 kΩ |
| R17 | TR 151 | 18 kΩ | 18 kΩ |
| R18 | TR 151 | 27 kΩ | 27 kΩ |
| R20 | TR 151 | 47 kΩ | 47 kΩ |
| R21 | TP 095 trimmer | 10 kΩ | `.param TONE` |
| R22 | TP 195 pot | 10 kΩ/N | `.param SPEED` (8K1–7K1) |
| C1, C11, C16 | TE 981 | 50 µF | 50 µF |
| C10 | TE 002 | 50 µF | 50 µF |
| C2, C6 | TK 744 | 3.3 nF | 3.3 nF |
| C3 | TK 744 | 2.2 nF | 2.2 nF |
| C4 | TK 754 | 68 pF | 68 pF |
| C5 | TC 180 | 0.22 µF | 0.22 µF |
| C7, C8 | TK 782 | 22 nF | 22 nF |
| C9, C15 | TC 235 | 33 nF | 33 nF |
| C12\* | TE 122 (TE 125) | 3.3 µF | 3.3 µF |
| C13 | TK 783 | 10 nF | 10 nF |
| C14 | TK 783 | 6.8 nF | 6.8 nF |
| T1 | KF258 (KF504) | NPN | 2N3904 |
| T2, T5, T6 | KC508 | NPN | 2N3904 |
| T3 | KFY46 (KF508) | NPN | 2N3904 |
| T4 | KFY18 (KF517) | PNP | 2N3906 |
| D1 | KA206 | Si | 1N4148 |
| D2, D3 | KA255 | Si | 1N4148 |
| H1, H5, H6 | MH7474 | dual D flip-flop | QSPICE D-FLOP + S/R inverters |
| H2, H3, H4 | MH7400 | quad 2-input NAND | QSPICE AND (¬Q) |
| H7 | MH7410 | triple 3-input NAND | QSPICE AND (¬Q) |

\* selected on test (the article marks R10 and C12 with an asterisk).

## Figures in the article

| Figure | Content |
|---|---|
| Obr. 1 | Block diagram of keyer IMK 0 |
| Obr. 2 | Schematic of keyer IMK 0 |
| Obr. 3 | Waveforms when sending a dot with character space |
| Obr. 4 | Waveforms when sending a dash with character space |
| Obr. 5 | Power supply and connector K1 wiring |
| Obr. 6 | Component layout on PCB M06 |
| Obr. 7 | Both copper sides of PCB M06 |
