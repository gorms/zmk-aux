# 75% US ANSI keyboard shield

Open `shield75.kicad_pro` in KiCad 10. This is a **schematic and key-layout
draft**, with three sheets and 201 physical components. PCB placement,
routing, outline, plate, case and manufacturing outputs have not been made.
The separate compute-board project remains in `../zmk-aux/`.

## Layout

![84-key physical layout](review/layout.png)

Compact 84-key ANSI: function row, dedicated arrows, right navigation column,
ANSI Enter, 6.25u Space, 1.75u right Shift. Key spacing is 19.05 mm; the key
field occupies 304.8 x 114.3 mm, excluding the case border and electronics
clearance. This is a custom layout, not a claim of compatibility with an
existing commercial case or plate.

`layout.json` records each key's width and switch center in millimetres;
`matrix.csv` maps legends and references to scan coordinates. Four stabilized
keys are required: Backspace, Enter, left Shift (2u stabilizers), and Space
(6.25u stabilizer). Right Shift is 1.75u and does not use a stabilizer.

The following defaults were used while the optional preference questions were
unanswered: MX hot-swap sockets, USB-only power, stereo AUX line output.
Battery, RGB, encoder, microphone and headphone amplifier are absent.

## Circuit

- **Compute/USB/power:** J1/J2 mate pin-for-pin to the compute board. J3 is
  a USB-C USB2 device connector with separate 5.1k CC pull-downs, USBLC6-2SC6
  data protection, and a provisional 500mA PTC. U2 supplies digital 3.3 V.
  SW85 resets the compute module.
- **Matrix:** SW1–SW84 each have a 1N4148W diode. Six rows use P0.04–P0.09;
  sixteen columns use P0.12–P0.27. Diode cathodes (pin 1) connect to rows.
  Configure ZMK `col2row`, active-high outputs and active-high input rows
  with pull-downs. Twelve of the 96 matrix positions are unused.
- **Audio:** PCM5102APWR receives BCLK/LRCK/DOUT on P1.12/13/14 through 33R
  resistors. SCK is grounded for BCLK-derived clocking; FMT, FLT and DEMP
  are low. The charge pump, LDO and supply bypass capacitors are included.
  Output filters are 470R/2.2nF. J4 is a proposed SJ1-3533NG stereo jack:
  pin 1 sleeve/GND, pin 2 tip/left, pin 3 ring/right. This is line output
  for a high-impedance input, not a headphone driver.

## Firmware handoff

The existing firmware is still the development-board version. This schematic
does not by itself create a working firmware target.

`review/gpio-map.csv` and `review/compute-interface.csv` define the required
mapping. Use `matrix.csv` for the 84-entry physical-to-matrix transform and
keymap. P0.00/01, NFC P0.02/03, SWD and SWO P0.11 are not used by scanning.

P1.06 enables the audio regulator; a 100k pull-down defaults it OFF. P1.07
controls XSMT, with another 100k pull-down defaulting to MUTED. Before enabling
audio, hold I2S and XSMT low. Allow supplies and clocks to settle before
unmuting. Mute and wait at least 3 ms before stopping clocks and powering down.
Hold I2S low while the DAC is unpowered to prevent back-powering. Disable audio
during USB suspend and validate total USB current before and after enumeration.
The current firmware needs this power/mute sequencing added before playback.

## Validation and release limits

KiCad CLI 10.0.6 ERC: **zero violations** across all three sheets. Exported
XML netlist checks pass for 84 switch/diode paths, 502 pin assignments, 64
compute contacts and all key positions without overlap. The rendered schematic
was visually inspected; Konnect produced the review PDF. This validates the
implemented connections, not the final hardware or component sourcing.

Before PCB design/fabrication:

1. Select and verify the hot-swap socket and SJ1-3533NG land patterns. These
   85 components intentionally have **no footprint assignment**; ERC does not
   catch that omission. Do not treat the zero-violation report as PCB readiness.
2. Confirm connector mating height, orientation and supplier drawings. J1/J2
   reuse the compute header hole pattern provisionally. Verify J3's exact
   HX-TYPE-C-16PIN package and the PTC's selected MPN/trip curve.
3. Fit the compute board without conflicts with sockets, stabilizers, plate
   or case. Preserve the NORA antenna clearance through the entire stack.
   The key-field rectangle does not reserve that space.
4. Design USB and audio-jack ESD protection/layout as a complete system;
   audio-jack TVS selection remains outstanding. Route USB at 90 ohms
   differential and keep the DAC charge pump away from analog outputs.
5. Recheck the AP2112 package thermal budget, USB current/inrush/suspend limits,
   regulator transient response and analog noise under radio/key activity.
   A 600mA regulator rating is not a 600mA board or USB power budget.
6. Select exact passive MPNs and verify JLCPCB availability, socket assembly,
   jack procurement and THT assembly. `review/bom.csv` is a design BOM,
   not an order-ready JLCPCB BOM/CPL. No stock reservation or downloads occurred.

Design evidence and source links: `../research/shield75-design.md`.

## Editing and regeneration

The native KiCad files are authoritative. `scripts/generate.py --out <fresh-dir>`
can produce a comparison draft but refuses to overwrite an existing schematic.
It imports small drawing helpers and the connector definition from the compute
generator. Project-relative library paths are intended for projects directly
under `hardware/`; keep the shared libraries and compute project alongside it.
No external packages need installing.

To recheck edited schematics:

```sh
kicad-cli sch erc hardware/shield75/shield75.kicad_sch --format json --output /tmp/shield75-erc.json
kicad-cli sch export netlist hardware/shield75/shield75.kicad_sch --format kicadxml --output /tmp/shield75-netlist.xml
python3 hardware/shield75/scripts/verify.py /tmp/shield75-netlist.xml
```

Update `design.json` when intentionally changing electrical intent so the
independent exported-netlist comparison continues to check the intended design.
