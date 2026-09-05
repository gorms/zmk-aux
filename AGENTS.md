# Agent instructions

## KiCad and Konnect

This workspace has a verified Konnect MCP connection to KiCad 10.

- MCP server: `konnect`
- Konnect version verified: `0.11.0`
- Transport: `stdio`
- KiCad IPC address: `ipc:///tmp/kicad/api.sock`
- Konnect configuration:
  `/home/gorm/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/settings.json`
- Konnect executable:
  `/home/gorm/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect`

Codex registers the server with:

```sh
codex mcp add konnect -- \
  /home/gorm/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect \
  --client codex \
  --config /home/gorm/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/settings.json
```

The active KiCad project is:

- Project directory: `hardware/zmk-aux`
- Schematic: `hardware/zmk-aux/zmk-aux.kicad_sch`
- PCB: `hardware/zmk-aux/zmk-aux.kicad_pcb`

The matching keyboard shield is a separate project:
`hardware/shield75/shield75.kicad_pro`, with root schematic
`shield75.kicad_sch` and child sheets `matrix.kicad_sch` and `audio.kicad_sch`.
It is an 84-key 75% US ANSI schematic/layout draft; see
`hardware/shield75/README.md` for interface mapping and remaining PCB work.

PCB placement drafts are staged separately in `hardware/shield75/pcb-review`
and `hardware/zmk-aux/pcb-review` to avoid replacing boards open in KiCad.
Both are unrouted. See `hardware/research/pcb-floorplan.md` for dimensions,
pending footprints, checks and source approvals. The shield targets two layers;
the compute board is 36 × 40 mm, four layers, in the shield's top-right bay.

The connection was verified by reaching the running KiCad UI over IPC,
identifying the open PCB, reading the schematic, and running ERC.

Konnect edits schematics directly through the saved `.kicad_sch` file.
Before an agent changes the schematic, save and close KiCad's Schematic
Editor. Reopen it after each reviewable batch. The PCB Editor may remain open.
Use small batches, render or export a schematic preview for review, and run ERC
after each batch.

If IPC is unavailable, check that KiCad's API is enabled, the PCB Editor is
running, and `/tmp/kicad/api.sock` exists. Schematic file editing does not
depend on IPC.

Do not download or install PCB tooling until the user has verified the exact
source URL.
