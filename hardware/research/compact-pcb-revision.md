# Compact integrated revision — 2026-09-06

User requested removal of the top-right extension, underside compute/audio,
lower-left AUX, USB-C near the top-left centre, and three LEDs on the right.

Implemented in `../keyboard75/keyboard75.kicad_pro`:

- 316.8 × 126.3 mm rectangular PCB, four layers, 1.6 mm nominal thickness.
  The key field remains 304.8 × 114.3 mm at 19.05 mm pitch, with 6 mm borders.
  The previous 170.3 mm height is reduced by 44 mm. Bounding-box area is
  25.8% smaller; actual fabrication savings require a new quote.
- USB-C centre (82.2, 4) mm, on B.Cu, rotated to face the top edge. This is
  between F3 and F4, roughly one-quarter of the board width from the left.
- AUX placeholder centre (6, 99.25) mm on B.Cu, reserved for a left-facing
  port near the bottom-left. It is not a confirmed connector drill/body pattern.
- Compute U5 centre (161, 118.25) mm on B.Cu, facing the bottom edge. It uses
  the free space under the spacebar, between the switch and right stabilizer.
- Audio U4 centre (110, 111) mm on B.Cu in the spacebar's left free region.
  All compute/audio support parts and reset/debug access are underneath.
- Three top-side 0603 status LEDs at (313.8, 58/65/72) mm, with their resistors
  directly beneath. P1.00/P1.01/P1.04 now drive them; fifteen GPIO remain unused.
  Meanings are software-defined. Green efficient LEDs and 6.8k resistors are
  provisional component choices, about 0.19mA nominal at Vf=2V and VDD=3.3V.

The antenna exclusion is transformed with the actual bottom-side module
orientation and applies to all four layers. The manufacturer calls for a
ground reference beneath the module and clearance from nearby metal. Review
the spacebar stabilizer, plate, case and solder-tail positions against the
actual module geometry before fabrication. A compact placement and passing
DRC do not establish antenna performance.
[NORA integration manual](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf)

No extra assets or tools were downloaded. Socket/jack source approvals remain
pending. The module, DAC and connector placements were screened against
14 mm switch-body rectangles; final sockets/stabilizer footprints and heights
are still required for an assembly clearance check. The LED land pattern
comes from the existing D_0603 library and needs verification for the selected
LED MPN. The status LEDs require corresponding firmware GPIO setup and visible
openings in the case/plate.

Validation: four-sheet ERC zero violations; 218 components, 525 schematic pin
assignments, 387 PCB pad assignments, 84 key positions, component sides and
LED electrical paths checked. DRC retains the same two USB-C footprint hole
clearance issues, with 215 unconnected items. All routing remains outstanding;
84 socket and one jack footprints still have no electrical pads.
