# Integrated 75% US ANSI keyboard

Open **keyboard75.kicad_pro** in KiCad 10. This is the primary hardware project:
one four-layer PCB containing the NORA-B106 compute circuitry, 84-key matrix,
USB/power and PCM5102A stereo line output.

[PCB preview](review/placement.png) · [Five-sheet schematic PDF](review/schematic.pdf)

## Design

The 84-key field uses 19.05 mm pitch, ANSI Enter, 6.25u Space and 1.75u right
Shift. `layout.json` and `matrix.csv` define the switch centers. The PCB is a
316.8 × 126.3 mm rectangle with a 6 mm border around the keys.

U5, the NORA-B106 radio module, mounts on the underside at (158.4, 8.05) mm
with its antenna tip flush with the straight top edge. The six antenna ground
pads sit fully on the PCB. The stepped antenna keepout extends 3.35 mm inward
on all four copper layers. F7 and F8 use sockets rotated 180° about their key
centers to clear the radio. Their diodes, the crystal, its load capacitors,
supply bypass and I²S source resistors sit on the underside.
Keep the plate, case metal and fasteners at least 10 mm from the antenna.
Check switch pin lengths, case depth and RF range with the assembled keyboard.
[Module integration manual](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf)

Kailh CPG151101S11 hot-swap sockets occupy the underside at all 84 key centers.
Backspace, Enter and left Shift use 2u Cherry PCB-mount stabilizers. Space uses
a 6.25u stabilizer with its wire facing the function row. The PCM5102A line DAC
and audio passives fit below the spacebar region. USB-C faces the top edge at
x = 82.2 mm. The SJ1-3533NG stereo jack faces left at y = 77.5 mm. Allow room
for both plug bodies in the case. TP1–TP6 provide voltage reference, ground,
SWD, reset and optional SWO access. [Footprint sources](Keyboard.pretty/SOURCES.md)

All soldered components mount on the underside. The three green status LEDs
(D85–D87) use Würth 156120VS75300 reverse-mount packages. Each shines through
a 2.1 mm unplated hole at x = 313.8 mm and y = 58, 65 or 72 mm. Align the
plate and case windows with these holes. The 6.8 kΩ series resistors sit next
to the LEDs. P1.00, P1.01 and P1.04 respectively turn the indicators on when
driven low. Verify brightness through the finished case at the intended
battery current. [LED drawing, reverse-use land pattern](https://www.we-online.com/components/products/datasheet/156120VS75300.pdf)

The top-side placement file and paste layer are empty. The MX switches and
Cherry stabilizers still install mechanically from above. Through-hole jack and
harness assembly remain separate operations from surface-mount reflow.

The four-layer, 1.6 mm board uses the JLC04161H-7628 stackup. Each outer
signal layer has an adjacent inner GND plane. The antenna rule area excludes
copper on all four layers. The USB90 class specifies 0.190 mm outer-layer
traces with a 0.127 mm gap for the 90 Ω differential target. Confirm finished
impedance with the fabricator before ordering.

## Battery and system power

The design supports USB and a removable protected single-cell LiPo. The
selected 500 mAh pack measures 36 × 29 × 4.75 mm. J5 accepts leads from a
keyed JST-PH pigtail, with red on pad 1 and black on pad 2. RT1 is an
insulated 103AT-2 thermistor bonded to the pouch and wired separately to the
PCB. Check polarity at J5 before connecting the pack.
[Battery](https://www.adafruit.com/product/1578) · [Pigtail](https://www.adafruit.com/product/3814)

The BQ24074 shares input current between the system and a nominal 100 mA
charger. The board starts in USB100 mode. Firmware controls EN1 (P1.08) and
EN2 (P1.09) for USB suspend and the negotiated operating current. A TLV6700
window comparator checks the pack sensor and gates charger enable. A TPS63030
buck-boost supplies a nominal 3.745 V to both 3.3 V regulators. U5 senses
USB presence on the fused VBUS rail. [Charger datasheet](https://www.ti.com/lit/ds/symlink/bq24074.pdf) · [Regulator datasheet](https://www.ti.com/lit/ds/symlink/tps63030.pdf)

The board drawing reserves a 40 × 33 mm pocket in a separate insulating case
tray under the left key field. Size its depth for the pack, lead exit,
strain relief and swelling allowance. Keep socket tails, screws and stabilizer
hardware clear of the pouch throughout key travel. The case and plate are
still open. Before release, check the fit using the actual parts, and bench
test charge current, termination, USB suspend, source handoff and charger
inhibit with hot, cold, open and shorted sensor inputs.

## Review status

KiCad 10.0.8 reports zero ERC violations across five sheets, zero placement DRC
violations and zero schematic-to-PCB parity issues. The independent netlist
check covers 244 components, 605 schematic pin assignments, 975 PCB pad
assignments and all 84 key positions. All electrical components have pads.

**Unrouted.** KiCad reports 450 unconnected items. The board contains zero
tracks and vias, and both ground planes await filling. Verify actual
socket, stabilizer, case, plate and antenna fit before routing. AUX jack ESD,
thermal performance and prototype measurements remain release checks.
The development-board firmware still needs a board definition, keymap and
power/audio sequencing. The review BOM records the design parts. Assembly
ordering requires verified part choices and polarity.

## Editing

Native KiCad schematics and PCB are authoritative. Save and close the Schematic
Editor before file-based edits. Review exports live under `review/` and shared
third-party libraries under `../libraries/`; local symbols and compute footprints
are included here. No legacy project is required.

```sh
kicad-cli sch erc hardware/keyboard75/keyboard75.kicad_sch --format json -o hardware/keyboard75/review/erc.json
python hardware/keyboard75/scripts/verify.py
kicad-cli pcb drc hardware/keyboard75/keyboard75.kicad_pcb --schematic-parity --format json -o hardware/keyboard75/review/drc.json
```

`scripts/verify.py` exports the schematic independently and compares it with
`design.json` and the PCB; it refreshes the design BOM and verification report.
Update the manifest when intentionally changing the circuit.
`scripts/generate_pcb.py --out <fresh-directory> --netlist <exported-XML>` creates
a fresh placement comparison; it does not route or overwrite the active PCB.
Its output uses this project's local libraries and is intended for comparison,
not as a standalone relocated project.
