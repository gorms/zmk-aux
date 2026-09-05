# Compute PCB placement review

Open `zmk-aux.kicad_pro` in KiCad, or view [placement.svg](placement.svg).
This is a 36 × 40 mm four-layer unrouted placement draft. Its schematic is a
snapshot of the parent project's authoritative schematic, with matching UUIDs.
Continue schematic edits in the parent project and refresh this snapshot when
needed. The local Compute library includes the revised PCB graphics.

Placement DRC reports zero violations, but 102 unconnected items remain.
This is not for fabrication. See [PCB research and outstanding work](../../research/pcb-floorplan.md).
