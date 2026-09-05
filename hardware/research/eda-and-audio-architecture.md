# EDA workflow and audio hardware research

Research date: 2026-09-05 (Australia/Perth).

This note extends [the nRF5340 module research](nrf5340-antenna-modules.md)
with a recommended agent workflow, audio component options, and JLCPCB
constraints. Availability and prices are snapshots. Recheck them in the JLCPCB
parts matching flow before ordering.

## Recommendation

Use native KiCad files as the authoritative design artifacts, with a small set
of text manifests and scripts around them. Use an MCP server as an optional
agent interface for inspection, placement, routing, and checks. Keep every
agent change on a branch or worktree and make a human review the schematic,
diff, rendered board, ERC/DRC report, and manufacturing exports before a JLCPCB
order.

Run a limited Atopile pilot for reusable electrical blocks such as the audio
sink and power tree. Expand it only if the generated KiCad output remains easy
to review and the exact production parts have been validated. Do not make both
Atopile and KiCad independent sources of truth: that creates ambiguous edits
and expensive reconciliation.

For the current firmware, the practical first hardware target is:

```text
nRF5340 module / compute board
  USB_DP/DM, SWD, GPIO, I2S BCLK/LRCK/DOUT/DIN, I2C, power
        │ 2 mm board-to-board interconnect
keyboard/audio shield
  USB-C + ESD + power management + I2S audio output stage + speaker/headphone connector
```

This matches the repository's current software direction: USB audio is a
48 kHz, 16-bit, stereo output path and Bluetooth LE Audio is a sink that sends
decoded PCM to one shared I2S sink ([`app/src/usb_audio.c`](../../app/src/usb_audio.c),
[`app/src/bt_audio.c`](../../app/src/bt_audio.c), and
[`app/include/zmk/aux_port.h`](../../app/include/zmk/aux_port.h)). A microphone
or local audio input should be treated as a later hardware and firmware
feature because it needs additional routing, buffering, and a capture path.

The existing module note's provisional compute choice remains sensible:
u-blox NORA-B106-00B, JLCPCB C5438434. The module includes the nRF5340 and a
PCB antenna, but the host-board ground extension and antenna keepout must drive
the mechanical outline. See [the module note](nrf5340-antenna-modules.md).

## Audio hardware options

The nRF5340 provides USB, I2S, and PDM peripherals, but it does not turn PCM
into a useful speaker or headphone signal by itself. The audio board needs a
DAC, headphone codec, or digital-input power amplifier.

| Use case | Candidate | Current catalogue evidence | Engineering assessment |
| --- | --- | --- | --- |
| One small speaker | Analog Devices/Maxim MAX98357AETE+T, JLCPCB C910544 | JLCPCB lists the exact MPN, TQFN-16-EP 3 x 3 mm, Economic and Standard PCBA. LCSC listed 16,040 in stock when checked. | Best first prototype for the current output-only firmware. It accepts standard I2S, needs BCLK/LRCLK/DIN but no MCLK, runs from 2.5–5.5 V, and is specified for 3.2 W into 4 ohms at 5 V. It is mono and class-D, so keep its output and supply-current loop away from RF, USB, and microphone traces. |
| Stereo line output or a separate headphone amplifier | TI PCM5102A, JLCPCB C9900003814 | JLCPCB lists a TSSOP-20 assembly entry, but as a JLCPCB Assembly part rather than a manufacturer-stocked listing. | Useful as a low-risk digital-to-line-level path, but it is not a headphone power amplifier. Add the output stage and connector, and confirm the exact sourced MPN before using the JLC entry. |
| Integrated stereo codec with input/output | TI TLV320AIC3104IRHBR, JLCPCB C181753 | JLCPCB lists the exact MPN, HVQFN-32-EP 5 x 5 mm, I2S/I2C, 8–96 kHz, Economic and Standard PCBA. | Flexible for microphone plus headphone/line output, but it has several supply domains and more analogue layout/configuration work. Use only after confirming a Zephyr driver and the required clocking. |
| Smaller integrated codec | Nuvoton NAU8810YG, JLCPCB C2613464 | JLCPCB lists QFN-20 4 x 4 mm, I2S, 8–48 kHz, Economic and Standard PCBA. | Attractive package and catalogue fit for a mono/stereo codec, but firmware support and analogue requirements need checking before it becomes the default. |
| Nordic reference-style mono headphone output | Cirrus Logic CS47L63-CWZR, JLCPCB C3588069 | JLCPCB listed WLCSP-61 2.7 x 4.1 mm, Standard only, X-ray required, and seven units in stock in the page snapshot. | Closest to the nRF5340 Audio DK architecture, but the WLCSP-61 footprint, fixture/X-ray process, and uncertain continuing stock make it a poor first AI-generated production footprint. |
| Digital microphone | TDK InvenSense ICS-43434, LCSC C5656610 | LCSC listed 3,971 units and a 3.5 x 2.65 x 0.98 mm LGA-6 package in the snapshot. The manufacturer currently marks the part production NRND/EOL on its product pages. | Technically convenient because it outputs 24-bit I2S directly, but its lifecycle status makes it unsuitable as the long-term default without a second-source decision. |
| Digital microphone alternative | Knowles SPH0645LM4H-B-8, LCSC C19190864 | LCSC listed it as out of stock in the snapshot. | Proven I2S microphone family, but it is currently a procurement risk for a JLC-assembled first build. |

The MAX98357A is the strongest first choice when the product needs one speaker:
the official Analog Devices page documents I2S input, no required MCLK, 8–96 kHz
operation, filterless class-D output, and 3.2 W into 4 ohms at 5 V. Its JLCPCB
entry is [C910544](https://jlcpcb.com/partdetail/MaximIntegrated-MAX98357AETET/C910544).

The part's 5 V rating does not mean that the keyboard should route USB VBUS
directly to every audio rail. Keep `USB_VBUS`, the regulated digital rail, and
any speaker boost rail distinct. If battery playback is required, calculate the
boost converter, peak current, EMI, and acoustic runtime before fixing the
amplifier. At 3.3 V the MAX98357A can still be useful, but its achievable
speaker power is lower than the 5 V headline figure.

For stereo headphones, PCM5102A plus a separate headphone driver is a clear
split between DAC and analogue power. For a combined input/output product, the
TLV320AIC3104 or NAU8810 reduce component count but make the analogue power,
clock, register configuration, and driver work more substantial. Nordic's
nRF5340 Audio DK is a useful firmware and hardware reference: it uses a
CS47L63, supports USB dongle and headset roles, and exposes I2S/PDM. The DK's
CS47L63 path is mono headphone output, so it should not be treated as a stereo
reference without checking the product requirements.

Sources: [nRF5340 Audio DK product brief](https://docs-be.nordicsemi.com/bundle/PB/raw/resource/enus/nRF5340_AUDIO_DK_PB_V1.0.pdf),
[Zephyr nRF5340 Audio DK board documentation](https://docs.zephyrproject.org/latest/boards/nordic/nrf5340_audio_dk/doc/index.html),
[MAX98357A product information](https://www.analog.com/en/products/max98357a.html),
[MAX98357A datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf),
[MAX98357A LCSC stock listing](https://www.lcsc.com/product-detail/Audio-Power-OpAmps_Analog-Devices-Inc-Maxim-Integrated-MAX98357AETE-T_C910544.html),
[PCM5102A datasheet](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf),
[ICS-43434 manufacturer information](https://www.invensense.tdk.com/en-us/products/microphone/ics-43434),
[TLV320AIC3104 JLCPCB listing](https://jlcpcb.com/partdetail/TexasInstruments-TLV320AIC3104IRHBR/C181753),
[NAU8810 JLCPCB listing](https://jlcpcb.com/partdetail/NuvotonTech-NAU8810YG/C2613464),
[CS47L63 JLCPCB listing](https://jlcpcb.com/partdetail/CirrusLogic-CS47L63CWZR/C3588069).

## Atopile assessment

Atopile is an MIT-licensed language, compiler, and toolchain for electronics.
Its `.ato` source describes modules, interfaces, units, tolerances, assertions,
and component constraints. It can produce KiCad layout data and manufacturing
outputs, and its stated workflow includes version control and local checks. The
project publishes a local CLI and editor extension, while its browser workspace
and package registry are separate services.

It is a good fit for:

- reusable power and audio blocks;
- explicit voltage, tolerance, and current constraints;
- a parameterised part-selection experiment;
- text diffs and CI checks around the electrical intent.

It is a weaker fit for the first complete keyboard board because the tool is
still documented as pre-release and under heavy development, the layout step
still relies on KiCad, and the exact NORA-B106, connector, and audio footprints
would need local validation. A package registry dependency also needs to be
vendored or pinned if the design is to remain reproducible without a service.

The agent-effort trade-off is significant. Editing a small `.ato` block is
usually cheaper and more legible than editing raw KiCad S-expressions. However,
the first custom package, compiler error, generated-layout mismatch, or
round-trip conversion can cost more time than a direct change to a small native
KiCad design. Generated `.kicad_pcb` files can also produce large diffs.
Correction: the documented build updates a native KiCad PCB; a conventional,
editable `.kicad_sch` export has not been verified. The previous wording implied
that both were established outputs, which was unsupported.

### Follow-up: Atopile as the electrical source of truth

Atopile deserves evaluation before selecting an MCP server for circuit capture.
The appropriate ownership model is `.ato` for components, connections, and
constraints, with KiCad for placement and routing. An agent can edit compact
electrical intent and read compiler feedback without issuing one MCP call per
wire or writing KiCad serialization itself. Expected savings are an engineering
assessment, not a measured token or time benchmark. MCP can still complement
this workflow for board inspection and layout.

For human review, retain the `.ato` sources, pinned dependencies, exact BOM,
connection reports, native board, and rendered board layers. If reviewing a
traditional schematic is essential, proving a usable schematic export or viewer
is an acceptance criterion. PCB export alone does not satisfy that requirement.
The MIT toolchain and native board provide an exit path, but reconstructing a
conventional schematic may still carry migration cost. Hosted workspace pricing
and fully offline dependency/part selection have not been established here.

Test a build → KiCad 10.0.6 edit/save → rebuild cycle before adoption, checking
that tracks, placement, net assignments and models survive. A reported failure
in Atopile 0.15.7 with KiCad 10 is now marked closed; that does not establish
which released version fixes it. A separate embedded-model issue is open.
Prefer the project's existing external STEP files for the pilot.
Sources: [KiCad 10 round-trip report #1822](https://github.com/atopile/atopile/issues/1822),
[embedded-model report #1833](https://github.com/atopile/atopile/issues/1833).

Recommended experiment: model only the MAX98357A sink, its decoupling, an
optional I2S series-resistor bank, and the shield connector in a disposable
Atopile project. Compare its symbol, footprint, net names, BOM, and output
against a hand-checked KiCad block. Stop the experiment if the output cannot be
reviewed and regenerated deterministically from a pinned local dependency set.

Sources: [Atopile repository and MIT licence](https://github.com/atopile/atopile),
[Atopile documentation](https://docs.atopile.io/),
[Atopile package registry](https://packages.atopile.io).

## KiCad and MCP assessment

KiCad is the best base for this project because it is free, open source,
portable, and the native schematic/board formats are stored in the repository.
The local machine already has KiCad CLI 10.0.6. The official CLI can export
Gerbers, drill files, position files, BOM-related data, PDFs, STEP, and other
review artifacts, and can be used from CI without handing the design to a
vendor service.

The official KiCad IPC API is useful but its current boundary matters. KiCad 9
and 10 IPC is primarily a connection to a running GUI instance and is focused
on the PCB editor; the official documentation says schematic-editor support is
future work. Headless API support is documented as added in KiCad 11. The
repository's current `generate.py` uses KiCad's older `pcbnew` Python binding,
which works with the installed KiCad 10.0.6 but is marked deprecated for modern
plugin development. This should be treated as a migration item rather than a
reason to make raw file editing the normal workflow.

Raw modification of a `.kicad_sch` is expensive for an agent because the file
contains UUIDs, embedded library data, graphical coordinates, symbol instances,
and connectivity details whose relationships are easy to break. A `.kicad_pcb`
is more approachable for controlled placement or routing edits, but RF
keepouts, analogue partitioning, high-current class-D paths, and the resulting
DRC still need engineering review. Deterministic generators are useful for
initial scaffolding and repeated structures; they should emit native files and
then hand off to KiCad for inspection and checks.

Several community MCP servers now expose KiCad operations. The broadest
candidate found in this review is
[kicad-mcp-pro](https://github.com/Valxyria/kicad-mcp-pro), which documents
project-scoped configuration, schematic and PCB tools, validation/export
profiles, placement helpers, and live IPC. It can run locally through `uvx`,
but it is a third-party tool and should be version-pinned, audited, and run with
the smallest useful profile. A more focused alternative is
[NiRuLabs/kicad-mcp-server](https://github.com/NiRuLabs/kicad-mcp-server), which
targets PCB routing and uses KiCad's IPC API. Neither should be treated as part
of the KiCad project or as a stable vendor-neutral standard.

The practical MCP policy for this project is:

1. Default to read, render, BOM, ERC/DRC, and export operations.
2. Give the agent a dedicated worktree for schematic or board mutations.
3. Commit one coherent phase at a time: symbols/footprints, schematic,
   placement, routing, then manufacturing outputs.
4. Have the human inspect the native KiCad files in the GUI and review the diff
   before accepting each phase.
5. Keep the MCP server configuration outside the design's authoritative files,
   and pin the server version or commit in the development instructions.

This provides agent assistance without making an MCP server, cloud workspace,
or proprietary EDA format part of the design's long-term identity.

Sources: [KiCad CLI documentation](https://docs.kicad.org/master/en/cli/cli.html),
[KiCad IPC API documentation](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/),
[KiCad 10 PCB scripting documentation](https://docs.kicad.org/10.0/ca/pcbnew/pcbnew.html),
[kicad-mcp-pro](https://github.com/Valxyria/kicad-mcp-pro),
[NiRuLabs KiCad MCP server](https://github.com/NiRuLabs/kicad-mcp-server).

## JLCPCB implications

JLCPCB's current assembly table makes the manufacturing choice relevant to the
design workflow:

- Economic PCBA supports single-sided placement, 0402 minimum packages, and
  standard stackups. It is inexpensive but constrains board-side placement.
- Standard PCBA supports single- and double-sided placement, 0201 minimum
  packages, custom stackups, and boards from 1 to 32 layers. NORA-B106 is
  currently listed as Standard only in the module research.
- JLCPCB's controlled-impedance guidance supports multilayer boards with ±10%
  impedance tolerance in its standard offering. Use the selected JLC stackup
  when calculating USB differential geometry; do not copy a generic 90-ohm
  width from another fab.
- JLCPCB requires BOM and CPL uploads. The BOM should carry designators,
  descriptions, package, and manufacturer part numbers. In the matching flow,
  only selected components are assembled; unmatched or unselected designators
  can be left unpopulated.
- A JLCPCB or “JLCPCB Assembly” catalogue entry is not automatically proof of
  a specific manufacturer's part in factory stock. Prefer an exact MPN and
  C-number, and record whether the evidence is factory stock, overseas stock,
  pre-order, global sourcing, or consignment.

For this design, use a 4-layer Standard PCBA baseline unless board size or cost
proves it unnecessary. It gives a continuous reference plane and cleaner
separation for the antenna, USB pair, I2S bus, and class-D power path. Place the
MAX98357A and speaker connector on the shield, keep the switching output loop
short, and provide an optional ferrite/series-resistor population strategy for
I2S and power-noise experiments. Keep the NORA antenna at the board edge with
the host-ground and metal clearances from the u-blox integration guide.

Sources: [JLCPCB PCB/PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities),
[JLCPCB impedance control](https://jlcpcb.com/impedance),
[JLCPCB BOM requirements](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly),
[JLCPCB component matching guidance](https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders),
[JLCPCB API platform](https://api.jlcpcb.com/).

## Human review checkpoints

Before the agent is allowed to route a board, review and approve:

1. Audio role: speaker, headphones, microphone, or a combination; channel
   count, sample rate, battery/USB power mode, and expected loudness.
2. Exact MPNs and JLCPCB status for the NORA module, audio IC, connector, and
   power parts.
3. NORA antenna placement, ground extension, shield/metal clearance, and SWD
   access.
4. Pin allocation, especially I2S, PDM, USB, LF crystal, reset, and debug.
5. Schematic ERC, PCB DRC, USB differential routing, I2S routing, power-tree
   current paths, and analogue/class-D placement.
6. JLCPCB BOM/CPL matching, assembly side, package process, X-ray/fixture
   requirements, and the final Gerber/position-file preview.

The next hardware action should be to qualify the MAX98357A path on a small
shield prototype, while leaving footprints and connector pins for a future
stereo codec or microphone. That keeps the first PCB aligned with the current
firmware and preserves an upgrade path without committing the project to a
hard-to-source WLCSP codec.
