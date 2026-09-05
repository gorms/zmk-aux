# Keyboard hardware

Open `zmk-aux/zmk-aux.kicad_pro` in KiCad 10. The planned hardware is an
nRF53 compute board plus a keyboard shield, with USB audio and Bluetooth LE
audio support. The project now contains the compute-board schematic draft;
the matching shield schematic is in `shield75/shield75.kicad_pro`.
PCB layout remains to be designed for both boards.

The [75% US ANSI shield](shield75/README.md) contains an 84-key matrix,
USB/power circuitry and stereo AUX output. Its physical key layout and
review artifacts are included alongside the three-sheet schematic.

Compute schematic details, interface assumptions, and validation:
[compute board](compute/README.md). Reopen the Schematic Editor to load the
new design and project-local Compute library. Review artifacts are under
`zmk-aux/review/`.

Module selection research: [nRF5340 modules with integrated antennas](research/nrf5340-antenna-modules.md)
(includes JLCPCB stock evidence checked on 2026-09-05).

Workflow and audio-part research: [EDA workflow and audio architecture](research/eda-and-audio-architecture.md).

## JLCPCB library

The project includes a local snapshot of the community-maintained
[CDFER JLCPCB library](https://github.com/CDFER/JLCPCB-Kicad-Library), focused
on basic and preferred assembly components. This is not the full JLCPCB
catalogue. Source revision and license are in `libraries/JLCPCB/`.

Close and reopen the project if it was open during setup. In the schematic
editor, press **A** and search `JLCPCB`. Under **Preferences → Manage Symbol
Libraries → Project Specific Libraries**, the `JLCPCB-*` libraries should
appear. The footprint table registers `PCM_JLCPCB`, matching the symbols'
existing footprint assignments. All 3D model paths resolve to local files.

The library is shared under `hardware/libraries/`. Future projects directly
under `hardware/` can copy the two library tables from `zmk-aux/` unchanged.
Keep the libraries alongside the projects when moving or sharing them.

Stock and pricing fields are snapshots; confirm selected parts and assembly
availability with JLCPCB when preparing the order. Specific nRF53, audio,
and keyboard parts may need additional symbols and footprints.

## Validation and upstream limitations

Validated using KiCad CLI 10.0.6: all 20 symbol libraries parse, symbols from
all 18 nonempty libraries render, and all 118 footprints render. Every
referenced 3D model exists. The Transformers and Variable-Resistors libraries
are empty upstream.

Three upstream footprint assignments reference files absent from the library:
`PCM_JLCPCB:D_DO-214AA(SMB)`, `PCM_JLCPCB:D_P600`, and
`PCM_JLCPCB:Q_SOT-89-3L`. Before using a symbol with one of these assignments,
add or assign a footprint verified against that component's datasheet.
