# Keyboard footprint sources

Socket, socket STEP model and Cherry PCB-mount stabilizers come from
[marbastlib](https://github.com/ebastler/marbastlib/tree/6b0a9a73f579e377816d60b58eac2b3252de7868).
The project uses the CPG151101S11 variant on the underside and four unplated
stabilizer holes per stabilized key. The STEP path is project-relative.
See LICENSE-marbastlib for CERN-OHL-P-2.0 terms.

The [KiCad SJ1-3533NG footprint](https://github.com/KiCad/kicad-footprints/blob/master/Connector_Audio.pretty/Jack_3.5mm_CUI_SJ1-3533NG_Horizontal.kicad_mod)
uses CC-BY-SA-4.0 with the KiCad library exception. Pads S/T/R were renamed
1/2/3 per the [Same Sky contact table](https://www.sameskydevices.com/product/resource/sj1-353xng.pdf).
Silkscreen for the barrel overhang was removed. The three plated slots retain
the upstream 2 × 1 mm drills.

The J3 land pattern is derived from the vendored PCM_JLCPCB HX footprint.
The two outer ground lands have 0.24 mm chamfers on the corners facing the
alignment pegs. Copper remains under the contact centerlines. Hole positions,
drill sizes and all terminal centers are preserved. The project retains its
0.25 mm copper-to-hole rule. [Hanxia HX TYPE-C 16PIN drawing](https://atta.szlcsc.com/upload/public/pdf/source/20220920/0EF8F885FCCEA71F60E9E85152155021.pdf).

The local BQ24074 footprint follows TI's RGT0016B land pattern with a 1.6 mm
exposed pad. The TPS63030 uses the DSK0010A land pattern. Both footprints
use windowed paste on the exposed pad.
[RGT0016B package drawing](https://www.ti.com/lit/ds/symlink/tusb1106.pdf#page=26) · [TPS63030 package drawing](https://www.ti.com/lit/ds/symlink/tps63030.pdf)

The shielded 1.5 µH inductor uses the TDK VLS3015ET footprint. The battery
and external thermistor footprints are wire landing pads. J5 pad 1 marks
the positive red lead of the selected pigtail.
[TDK VLS3015ET-1R5N](https://product.tdk.com/en/search/inductor/inductor/smd/info?part_no=VLS3015ET-1R5N) · [Adafruit 3814 pigtail](https://www.adafruit.com/product/3814)

The 156120VS75300 uses Würth's reverse-use land pattern. The two 1.0 × 1.6 mm
copper lands have a 2.6 mm inner gap surrounding the 2.1 mm unplated round
hole. Pad 1 is the cathode. The emitter faces the hole from the underside.
[Würth WL-SMRW drawing, page 1](https://www.we-online.com/components/products/datasheet/156120VS75300.pdf)
