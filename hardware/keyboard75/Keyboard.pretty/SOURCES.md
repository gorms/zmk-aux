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
