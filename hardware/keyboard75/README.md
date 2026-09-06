# Integrated 75% US ANSI keyboard

Open **keyboard75.kicad_pro** in KiCad 10. This is the primary hardware project:
one four-layer PCB containing the NORA-B106 compute circuitry, 84-key matrix,
USB/power and PCM5102A stereo line output.

[PCB preview](review/placement.png) · [Four-sheet schematic PDF](review/schematic.pdf)

## Design

The key field uses 19.05 mm pitch, ANSI Enter, 6.25u Space and 1.75u right Shift.
`layout.json` and `matrix.csv` define all 84 positions. The current PCB envelope
is a 316.8 × 126.3 mm rectangle: a 6 mm border around the key field, with no
electronics extension. Case and plate mechanics are provisional.

The NORA-B106 (U5) is on the underside beneath the spacebar, with its antenna
at the bottom edge. The audio DAC and supporting circuits are also underneath,
using the open space between the spacebar switch and stabilizers. USB-C faces
outwards from the top edge at x=82.2 mm (near F3/F4); the AUX jack is reserved
on the left edge at y=99.25 mm. Its exact body and mouth remain provisional
until the approved footprint is available. The two male headers, two female sockets and daughterboard mounting
holes have been removed. TP1–TP6 retain voltage reference, ground, SWD, reset
and optional SWO access. Fifteen unused GPIO are marked no-connect.

Three top-facing green status LEDs (D85–D87) sit in the right border at
x=313.8 mm, y=58/65/72 mm. STATUS1/2/3 use P1.00/P1.01/P1.04 respectively,
with individual 6.8k resistors and active-low drive. Each LED anode connects
to 3V3; its cathode returns through its resistor to the GPIO. Firmware defines
their meanings; these are not hardwired power indicators. Set GPIO high for
OFF and low for ON. Nominal current is about 0.19 mA for a 2.0 V LED at 3.3 V;
select efficient LEDs and verify brightness. The generic 0603 land pattern,
MPN, colour and polarity require part verification. Case/plate windows must
leave the LEDs visible.

Four copper layers, nominal 1.6 mm FR-4: outer layers carry signals/components
and both inner layers have GND zones, giving each component side an adjacent
reference. Zones are not yet filled. The antenna exclusion applies to every
copper layer. A JLCPCB dielectric stack-up and 90-ohm USB geometry must be
selected before routing; the current default trace geometry is provisional.

Defaults retained: MX hot-swap sockets, USB-only power and stereo AUX line output.
No battery, headphone amplifier, RGB or microphone is fitted. Firmware remains
the development-board version and needs a board definition, keymap and audio
power/mute sequencing before this hardware can operate.

## Review status

Checked 2026-09-06 with KiCad CLI 10.0.6:

- ERC: zero violations across four sheets.
- Exported schematic versus manifest: 218 components and 525 net assignments.
- PCB versus schematic/manifest: 387 pad assignments, all component UUID links,
  84 switch positions, four layers and no board-to-board connectors checked.
- PCB DRC: two existing USB-C footprint hole-clearance violations (0.2036 mm
  versus the 0.25 mm rule), plus 215 unconnected items.

**Unrouted and not for fabrication.** The 84 socket footprints and J4 audio
jack remain clearly marked mechanical placeholders without copper pads.
Unconnected-item counts therefore understate unfinished routing. Stabilizer
markers are guides, not drill patterns. Source approval, exact footprint and
assembly verification, USB footprint correction, routing, plane filling,
antenna/case checks, audio-jack ESD and power/thermal validation remain.
The module, DAC and connectors pass a conservative screen against 14 mm
switch-body rectangles, but this does not certify actual underside socket,
stabilizer wire, solder-tail or component-height clearance. The radio antenna
needs a metal-free case/plate region at the bottom edge; verify RF performance
with the real spacebar/stabilizer assembly.

`review/bom.csv` is an ungrouped design BOM, not an order-ready assembly BOM.
Source URLs awaiting approval are preserved in
[research/pcb-floorplan.md](../research/pcb-floorplan.md#pending-source-verification).

## Editing

Native KiCad schematics and PCB are authoritative. Save and close the Schematic
Editor before file-based edits. Review exports live under `review/` and shared
third-party libraries under `../libraries/`; local symbols and compute footprints
are included here. No legacy project is required.

```sh
kicad-cli sch erc hardware/keyboard75/keyboard75.kicad_sch --format json -o hardware/keyboard75/review/erc.json
python hardware/keyboard75/scripts/verify.py
kicad-cli pcb drc hardware/keyboard75/keyboard75.kicad_pcb --format json -o hardware/keyboard75/review/drc.json
```

`scripts/verify.py` exports the schematic independently and compares it with
`design.json` and the PCB; it refreshes the design BOM and verification report.
Update the manifest when intentionally changing the circuit.
`scripts/generate_pcb.py --out <fresh-directory> --netlist <exported-XML>` creates
a fresh placement comparison; it does not route or overwrite the active PCB.
Its output uses this project's local libraries and is intended for comparison,
not as a standalone relocated project.
