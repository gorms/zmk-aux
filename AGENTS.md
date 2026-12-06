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

The primary KiCad project is:

- Project directory: `hardware/keyboard75`
- Schematic: `hardware/keyboard75/keyboard75.kicad_sch`
- PCB: `hardware/keyboard75/keyboard75.kicad_pcb`

This is one integrated two-layer board: 84-key 75% US ANSI matrix, NORA-B106,
USB/power and stereo line output. Child sheets are `matrix.kicad_sch`,
`audio.kicad_sch`, `compute.kicad_sch` and `power.kicad_sch`. The obsolete separate-board projects
were removed at the user's request; recover them from Git history if needed.

The PCB is a 316.8 × 126.3 mm rectangle. The underside NORA-B106 has its
antenna flush with the straight top edge and a two-layer copper keepout. USB-C faces
the top edge at x=82.2 mm and AUX faces left at y=77.5 mm. The audio DAC
sits underneath the spacebar region. Three reverse-mount B.Cu status LEDs shine upward through the right border and use
P1.00/P1.01/P1.04, active low. The battery power path is on the underside.

See `hardware/keyboard75/README.md` for status and checks. Routing is in progress.
Socket, stabilizer and jack footprints are placed. Verify assembled case, plate,
socket, battery and antenna clearances before fabrication.
Use `hardware/keyboard75/scripts/verify.py` to check exported schematic nets,
PCB pad nets, UUID links and key positions. Native KiCad files are authoritative.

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
