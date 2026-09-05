# 75% ANSI shield design evidence

Date: 2026-09-05. Schematic implementation is in `../shield75/`.

## Keyboard

Chosen variant is compact 84-key ANSI with dedicated function and arrow keys.
75% is a family of layouts, not a unique geometry or interchangeable case.
The [Keychron K2 manufacturer page](https://www.keychron.com/collections/keychron-k-series-keyboard/products/keychron-k2-wireless-mechanical-keyboard)
provides a market example of an 84-key design; our geometry and matrix are
defined independently in the local manifest, not copied CAD.

Kaihua identifies [CPG151101S11](https://www.kailhswitch.com/info/kailh-switch-pcb-hot-swapping-socket-33463528.html)
as an MX-compatible hot-swap socket requiring a compatible PCB. The
[CPG151101S11-16 drawing](https://www.kailhswitch.com/Content/upload/pdf/202215927/CPG151101S11-16.pdf?rnd=109)
is a variant-specific reference, not proof that its geometry is interchangeable
with the selected socket. No external footprint was downloaded. Socket
selection and land-pattern verification remain open.

The matrix uses the repository's documented `col2row` direction (diode
cathodes at rows), active-high column outputs and input rows with pull-downs.
Reference: `../../docs/docs/config/kscan.md`, matrix driver section.

## USB and power

[Diodes AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf)
documents SOT25 VIN=1, GND=2, EN=3, NC=4, VOUT=5 and ceramic bypass
requirements. Two AP2112K-3.3TRG1 regulators separate the always-on compute
supply from the controllable audio supply. The package thermal limit and USB
power constraints require assessment against measured loads.

[ST USBLC6-2 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
documents IO1=1/6, IO2=3/4, GND=2, VBUS=5. The circuit protects USB data
and references the connector's VBUS. Effective protection depends on placement.
Separate 5.1k resistors terminate CC1 and CC2 for the USB-C device role;
PD negotiation and increased Type-C current detection are not implemented.

## Audio

[TI PCM5102A datasheet](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf),
pin table and application/power sections, supports the selected stereo line
output with BCLK-derived clocking. The circuit uses its recommended output
filter values and charge-pump connections. Software controls supply and mute.
The DAC is unsuitable as a direct low-impedance headphone power driver.

[Same Sky SJ1-353XNG datasheet, manufacturer document hosted by Mouser](https://www.mouser.com/datasheet/2/1628/sj1_353xng-3511142.pdf)
defines the unswitched SJ1-3533NG contacts as sleeve=1, tip=2, ring=3.
The manufacturer URL returned HTTP 403 during research, so the distributor's
copy was used to verify the electrical mapping. Its land pattern and JLCPCB
procurement have not been qualified.

## Agent workflow observations

The 84 repeated key circuits were generated deterministically using existing
local KiCad drawing helpers. This avoids hundreds of component/wire MCP calls.
Native KiCad files remain editable; Konnect is used for review export. The
exported netlist is checked independently for each key, diode orientation,
pin mapping and key position. A clean ERC does not validate unassigned
footprints, USB certification, audio quality or manufacturing readiness.
