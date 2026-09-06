# Keyboard hardware

Open [keyboard75/keyboard75.kicad_pro](keyboard75/keyboard75.kicad_pro) in KiCad 10.
The [integrated four-layer keyboard](keyboard75/README.md) combines the nRF5340
module, 84-key US ANSI matrix, USB/power and stereo AUX line output on one PCB.

- `keyboard75/`: primary native KiCad project, local libraries and layout data.
- `keyboard75/review/`: schematic PDF, PCB preview, BOM, ERC/DRC and net checks.
- `keyboard75/scripts/`: verification and fresh PCB placement generation.
- `libraries/`: shared third-party libraries and their source/license records.
- `research/`: architecture, component, cost and workflow research.

The separate compute/shield projects were deleted at the user's request and
remain available in Git history. No archive copies are kept here.

The integrated schematic passes ERC. The PCB is a placement draft with 85
footprint placeholders and unfinished routing; it is not ready for fabrication.

Module selection research: [nRF5340 modules with integrated antennas](research/nrf5340-antenna-modules.md)
(includes JLCPCB stock evidence checked on 2026-09-05).

Workflow and audio-part research: [EDA workflow and audio architecture](research/eda-and-audio-architecture.md).

## JLCPCB library

The project includes a local snapshot of the community-maintained
[CDFER JLCPCB library](https://github.com/CDFER/JLCPCB-Kicad-Library), focused
on basic and preferred assembly components. This is not the full JLCPCB
catalogue. Source revision and license are in `libraries/JLCPCB/`.

The active project's symbol table registers its local `Compute` and `Shield`
symbols; its footprint table registers `Compute` and `PCM_JLCPCB`.
The shared snapshot also includes other symbols for future component selection.

The library is shared under `hardware/libraries/`. Future projects directly
under `hardware/` can use the same relative shared-library paths. Their local
symbol/footprint entries need their own project files. Keep shared libraries
alongside the project when moving or sharing it.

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
