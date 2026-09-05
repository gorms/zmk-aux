# Compute-board schematic draft

The authoritative schematic is `../zmk-aux/zmk-aux.kicad_sch`, opened through
the existing `zmk-aux.kicad_pro` project. It contains 15 physical components:
NORA-B106-00B (U1, three symbol units), two 32-contact shield headers, five
capacitors, a 32.768 kHz crystal, and six debug test pads. Three PWR_FLAG
symbols declare externally supplied rails for ERC.

## Interface and scope

- The shield supplies regulated 3.3 V to VDD and VDDH; USB VBUS is a separate
  USB supply input, not a GPIO supply. The shield owns the regulator, USB-C
  connector, USB protection, battery circuitry, and audio codec.
- All 46 GPIO remaining after reserving P0.00/XL1 and P0.01/XL2 for the
  crystal are exposed exactly once on J1/J2. The header numbering is captured
  in `../zmk-aux/review/compute-connector-pinout.csv`.
- I2S uses P1.12 BCLK, P1.13 LRCK, P1.14 DOUT and P1.15 DIN, matching the
  existing firmware overlay's provisional assignments. P1.11 MCLK and
  P1.02/P1.03 I2C are proposals; no firmware changes were made.
- SWDIO, SWDCLK and RESET_N are exposed at both the shield interface and
  test pads. TP1 is voltage reference, TP2 ground, and TP6 optional SWO.
  Reset can be asserted by momentarily connecting TP5 to TP2.

## Validation and remaining decisions

Checked on 2026-09-05 with KiCad CLI 10.0.6: final ERC reports zero errors
and warnings, including project symbol and footprint resolution. An exported
KiCad XML netlist was compared with the intended circuit: all 164 pin
assignments, 82 module pads and 64 header contacts matched. The schematic
was rendered for visual inspection, and Konnect was used for the PDF snapshot.
The main schematic was generated from the existing local generator, not
placed component-by-component through MCP. Its original root UUID and project
name are preserved. No PCB layout was copied into the active project.

This is a reviewable schematic draft, not a fabrication release:

- The 2x16, 2 mm mating connectors have no selected supplier or mating height.
  Confirm their mechanics and footprint against the selected parts.
- The 22 pF crystal capacitors are initial values for a 12.5 pF load crystal.
  Disable internal LF load capacitors and verify effective load and startup.
- Configure NFC-capable P0.02/P0.03 for their intended GPIO use in firmware.
- Check the shield power budget, USB VBUS decoupling/protection, I2C pull-ups,
  and electrical compatibility when designing the shield.
- Verify custom module/connector footprints and antenna clearance during
  layout. Procurement, PCB routing and assembly checks remain outstanding.
- LCSC identifiers are carried from the existing draft; stock and availability
  must be rechecked before ordering.

## Sources and editing

Pad assignments and normal-voltage operation were checked against the
[u-blox NORA-B1 datasheet R13](https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf),
sections 2.1–2.3 and Table 6. Antenna and host-board guidance is in the
[integration manual R10](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf).
Module procurement research is in `../research/nrf5340-antenna-modules.md`.

Native KiCad files are authoritative after generation. To generate a comparison
draft without a PCB, use `scripts/generate.py --schematic-only --out <fresh-dir>`.
Do not regenerate over the active project. Save and close the Schematic Editor
before external edits, then reopen it for review. The local `Compute.kicad_sym`
and `Compute.pretty` libraries are registered in the project library tables.
