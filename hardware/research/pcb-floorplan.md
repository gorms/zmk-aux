# PCB floorplan — 2026-09-05

Historical separate-board proposal, superseded on 2026-09-06 by the integrated
four-layer project in `../keyboard75`. Old project paths below refer to files
removed at the user's request and available in Git history. The integrated
board now uses the approved socket, stabilizer and jack sources.
[Current placement and review status](../keyboard75/README.md)

## Mechanical proposal

- Compute: 36 × 40 mm, four copper layers, 1.6 mm thick. The existing two
  2×16, 2 mm headers determine the size. Headers face down into shield sockets.
- Shield: two copper layers, 1.6 mm thick; 84-key compact 75% US ANSI,
  19.05 mm pitch. Key field 304.8 × 114.3 mm, with a 6 mm PCB border.
- An electronics bay extends upward at the top right. Overall envelope is
  316.8 × 170.3 mm; the main keyboard portion is 126.3 mm tall, with a
  62 × 44 mm extension. This is a proposed custom case shape.
- Compute origin is (276.8, 0) on the shield. It sits above the function row,
  avoiding overlap with switch/socket bodies. USB and audio occupy the adjacent
  portion of the bay. Mounting holes and all 64 mating contacts are aligned.
- Antenna copper exclusions exist on both boards. Enclosure, plate, metal
  hardware and connector stacking height still need mechanical verification.
- Assumptions pending user preference: MX hot-swap, USB-only power, stereo
  line output. No battery circuit or headphone amplifier is included.

## Review files and checks

- `../shield75/pcb-review/shield75.kicad_pcb`: 201 schematic components placed.
  84 switch/socket footprints and the jack remain explicit mechanical
  placeholders with no copper pads. Stabilizer markers are alignment guides,
  not drilling patterns. Do not manufacture these placeholders.
- `../zmk-aux/pcb-review/zmk-aux.kicad_pcb`: compute placement, with updated
  footprint paths matched to the authoritative compute schematic. Its adjacent
  schematic is a review snapshot; the parent project remains authoritative.
- Both directories contain `placement.svg`, `placement.png`, and `drc.json`.
- Compute DRC: zero placement violations, **102 unconnected items**.
- Shield DRC: **2 hole-to-copper clearance violations**, **178 unconnected
  items**. Both clearance issues are inside the existing USB-C footprint:
  0.2036 mm versus the current 0.25 mm rule. Resolve against the actual
  connector drawing and fabrication constraints before routing/release.
- Unconnected counts understate missing shield routing because placeholders
  have no electrical pads. Zero placement violations does not mean a finished
  board. Ground zones are not yet filled or verified.
- `python hardware/shield75/scripts/verify_pcb_interface.py` checks contact
  XY coordinates, expected net mapping, mounting alignment and layer counts.

## Two-layer feasibility and routing

Two layers are the target for the shield; feasibility remains to be demonstrated
by completed routing. Route matrix rows/columns predominantly on opposite layers,
keep USB short in the bay, and preserve return paths around audio and USB.
The compact compute board uses four layers for module escape and ground planes.
JLCPCB lists controlled impedance for four or more layers, so the proposed
two-layer shield does not obtain that standard service. USB geometry and signal
integrity need review before release. See [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)
and [impedance service](https://jlcpcb.com/impedance).

The rotated module antenna exclusions derive from the
[NORA-B1 datasheet](https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf)
and [integration manual](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf).
Placement alone does not establish RF performance.

## Pending source verification

User instructions require URL verification before downloads/installations.
These sources have been proposed; no approval or download has occurred:

- Hot-swap/stabilizer library: https://github.com/ebastler/marbastlib
- Jack footprint: https://github.com/KiCad/kicad-footprints/blob/master/Connector_Audio.pretty/Jack_3.5mm_CUI_SJ1-3533NG_Horizontal.kicad_mod
- Jack drawing: https://www.mouser.com/datasheet/2/1628/sj1_353xng-3511142.pdf
- Socket drawing: https://www.kailhswitch.com/Content/upload/pdf/202215927/CPG151101S11-16.pdf?rnd=109
- Router: https://github.com/freerouting/freerouting/releases/download/v2.4.1/freerouting-2.4.1.jar

The upstream jack uses S/T/R pad labels; adapt and verify the schematic's
1/2/3 mapping against the current drawing. Confirm socket variant, orientation
and stabilizer mechanical holes before replacing placeholders. Freerouting is
an optional routing aid; its output still requires KiCad DRC and engineering
review. Java 26 is already installed; no router has been installed.

## Agent workflow findings

Native KiCad files are reviewable and remain the deliverable. Small Python
pcbnew generators make repeated placement much cheaper than editing PCB text
by hand. On KiCad 10/Python 3.14, some SWIG drawing iterators fail, and reusing
the same PCB_IO plugin for footprint library loading and board saving caused
incorrect board serialization. Using `pcbnew.SaveBoard` and reloading the
result fixed the latter. Verify saved coordinates, nets and DRC rather than
trusting the in-memory result. These scripts accelerate placement; they do
not substitute for routing, mechanical review, or fabrication checks.
