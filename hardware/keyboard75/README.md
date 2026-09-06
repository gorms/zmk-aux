# Integrated 75% US ANSI keyboard

Open **keyboard75.kicad_pro** in KiCad 10. This is the primary hardware project:
one four-layer PCB containing the NORA-B106 compute circuitry, 84-key matrix,
USB/power and PCM5102A stereo line output.

[PCB preview](review/placement.png) · [Four-sheet schematic PDF](review/schematic.pdf)

## Design

The key field uses 19.05 mm pitch, ANSI Enter, 6.25u Space and 1.75u right Shift.
`layout.json` and `matrix.csv` define all 84 positions. The current PCB envelope
is 316.8 × 170.3 mm, with a 62 × 44 mm top-right electronics extension.
The main keyboard portion is 126.3 mm tall. Case and plate mechanics are provisional.

The NORA-B106 (U5) is directly on the PCB near the centre of the extension's
top edge. The two male headers, two female sockets and daughterboard mounting
holes have been removed. TP1–TP6 retain voltage reference, ground, SWD, reset
and optional SWO access. Eighteen unused GPIO are marked no-connect.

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
- Exported schematic versus manifest: 212 components and 510 net assignments.
- PCB versus schematic/manifest: 375 pad assignments, all component UUID links,
  84 switch positions, four layers and no board-to-board connectors checked.
- PCB DRC: two existing USB-C footprint hole-clearance violations (0.2036 mm
  versus the 0.25 mm rule), plus 206 unconnected items.

**Unrouted and not for fabrication.** The 84 socket footprints and J4 audio
jack remain clearly marked mechanical placeholders without copper pads.
Unconnected-item counts therefore understate unfinished routing. Stabilizer
markers are guides, not drill patterns. Source approval, exact footprint and
assembly verification, USB footprint correction, routing, plane filling,
antenna/case checks, audio-jack ESD and power/thermal validation remain.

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
