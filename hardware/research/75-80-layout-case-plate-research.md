# 75% and 80% layout, plate and case research

Research date: 2026-09-06. This note covers the current integrated board in
`../keyboard75`, whose mechanical design is still provisional. Prices and stock
statuses are observations from the linked product pages and can change.

## Finding

The best fit for this project remains the compact 84-key ANSI 75% layout already
used by the board. It keeps the board close to the key field, has a large supply
of compatible keycap sets and cases, and leaves room for a deliberately designed
three-LED window along the right edge. The existing envelope of 316.8 x 126.3 mm
is very close to the 315 x 126 mm envelope published for the KPrepublic XD84
flat case and the 317 x 129 mm size published for the YMDK 84-key kit.

Those dimensional similarities are useful for planning a case, but they do not
make the cases drop-in compatible. The 75% family has no universal PCB mounting
pattern. The case, PCB, plate, port cutouts, mounting holes and internal height
must be checked as one mechanical system.

For the first prototype, make a custom switch plate and a custom non-metal case.
Use the existing key coordinates as the plate master, and choose the case
mounting scheme around the real PCB after the USB-C and audio-jack footprints
are selected. A laser-cut 1.5 or 1.6 mm FR4 plate is the preferred plate. A
clear acrylic plate or sandwich case is a good low-cost fit-check alternative.
For the radio antenna, FR4, acrylic and a 3D-printed plastic case are safer
starting points than a continuous aluminium plate or case.

## Project geometry

The current design is a compact 84-key, six-row ANSI layout:

- 19.05 mm (0.75 in) switch pitch.
- 16u x 6u nominal key-field envelope, 304.8 x 114.3 mm.
- 6.25u spacebar, 1.75u right Shift, 2.25u left Shift and ANSI 2.25u Enter.
- The project PCB is 316.8 x 126.3 mm, including a nominal 6 mm border.
- Three top-facing 0603 status LEDs are currently at the right edge at
  x=313.8 mm and y=58, 65 and 72 mm. The case or plate needs three visible
  openings or a light pipe in this region.

This is a compact 75% layout rather than an exploded 75% layout. The project
has no inter-cluster gaps, rotary knob or display area, which is why the board
can stay close to the key field. The local source of truth is
`../keyboard75/layout.json` and the generated board is
`../keyboard75/keyboard75.kicad_pcb`.

## Layout choices

| Layout | Typical key count and geometry | Three-LED opportunity | Effect on this project |
| --- | --- | --- | --- |
| Compact 75%, 84-key ANSI | Six rows; tightly packed 16u-wide key field; usually 1.75u right Shift and 6.25u spacebar | A slim right border, a top-right strip, or a small area beside the navigation column can hold three indicators. Commercial 75% examples demonstrate this arrangement. | Best match. Retains the current 316.8 x 126.3 mm target and the existing keycap plan. |
| Compact 75%, 81–82 keys | Similar main key field but omits or rearranges some navigation/function keys; exact widths and bottom rows vary | Often leaves a small top-right control or indicator area, but it is layout-specific. | Possible, but it would require changing the current matrix and keycap set without providing a useful advantage for this audio board. |
| Exploded 75%, about 83–84 keys | Same broad function, alpha and arrow groups with visible gaps between groups; outer width is larger than the compact form | The extra bezel or gap can accommodate three LEDs, but a case must expose them intentionally. | Usable only if the wider outline is accepted. It would lose the current compact-envelope advantage. |
| Standard 80% / TKL, 87 keys | Full TKL navigation arrangement; standard 2.25u left Shift, 6.25u spacebar and full-size bottom-row modifiers; normally much wider than a compact 75% | The traditional top-right area above or beside the navigation cluster is a natural three-indicator location. Ducky continues to list 80% TKL models, and three-light TKL implementations are common. | Mechanically feasible but substantially larger. It would require a new layout, matrix, plate, PCB outline and case, with no benefit to the current 84-key design. |

The terms “75%” and “80%” describe families rather than one standard mounting
specification. Current layout references describe compact 75% boards as commonly
84 keys, while TKL/80% is commonly 87 keys. The exact right Shift, bottom row,
navigation arrangement and case dimensions still need to be taken from the
chosen product or plate file.

The three-LED requirement is therefore compatible with both families, but it is
not a reason to change from 84-key 75% to TKL. The LEOBOG Hi75 is a current
81-key 75% example with three indicator lights below the top-right knob and to
the left of its navigation keys. That is a useful visual precedent for the
current right-side indicators. Ducky's download catalogue separately confirms
current 80% TKL product variants, and ASUS describes the upper-right/right-side
location as the normal area for keyboard indicators.

## Off-the-shelf 75% cases and plates

| Candidate | Evidence observed | Compatibility assessment |
| --- | --- | --- |
| KPrepublic XD84 flat aluminium case | Product page lists XD84 support, a price of $47.90, and 315 x 126 x 23 mm including feet (about 13 mm without feet). | Closest published outside dimensions to the project. It is designed around XD84 mounting and openings, so the current custom PCB, top-edge USB-C, left-side AUX and right-edge LEDs cannot be assumed to fit. Aluminium also deserves RF caution around the underside NORA antenna. Treat it as a dimensional reference unless its internal drawing is obtained and checked. |
| KPrepublic XD84 plastic case | The XD84 collection lists a plastic case at $18.90/$23.90 but marks it sold out in the observed page. | Attractive for RF and price, but availability is uncertain and the mounting/port pattern is still XD84-specific. Do not order for this PCB without a fit check. |
| YMDK YMD-75% 84 acrylic kit | The product page lists ANSI/ISO support, a 317 x 129 x 14 mm size, and case/plate/PCB options. The observed kit page is sold out. | Very close to the project envelope and a useful case-style reference. The product is designed around the YMD75 PCB and plate. The separate YMDK PC-plate page explicitly says that the correct case size still needs to be selected, so it is not a universal plate. |
| YMDK 84-key walnut case | The product page lists support for YMD75 V2/V3/V4 and KBD75 V1/V2, about 323 x 123 x 20–30 mm, and $67.90; it was marked sold out when checked. | The larger width and custom port openings make it unsuitable as a direct fit for the current board. It is useful as evidence that 84-key 75% case products are tied to named PCB families. |
| CannonKeys Stacked75 | The current page lists a seven-layer acrylic case, 1.6 mm FR4 plate, M2 standoffs and an $80 price, with 80–83 switches depending on layout. The page's stock controls are inconsistent, so availability should be confirmed at purchase. | Good reference for an open, RF-friendly sandwich construction. The page does not establish compatibility with this custom 84-key PCB, and it includes a different PCB. Use the construction idea, not the mounting geometry. |
| KBDfans Tofu84 files | KBDfans maintains a downloadable Tofu84 plate file and a plate-file document. | Useful reference geometry if the file is later approved for download and inspected. A plate file is not evidence that the current PCB mounting holes or connector cutouts match the Tofu case. |
| Generic 80%/TKL cases | Current vendors continue to sell TKL products and plates, including Tofu TKL and Ducky 80% TKL models. | These are for the 87-key TKL family and are too wide for the current 84-key board. The project would need to be redesigned around a named TKL case and plate. |

The dimensions suggest that an XD84/YMDK-style case could be adapted, but the
custom board has six mounting holes, a top-edge USB-C, a left-edge AUX jack,
underside electronics and a bottom-edge radio antenna. A stock enclosure would
therefore need at least a new internal support scheme, new connector cutouts,
three LED windows and an antenna-safe material/opening. A stock aluminium case
is the least forgiving option.

## Plate options

### Custom FR4 plate

This is the recommended alignment part. It can be generated from the same
switch-centre data as the PCB, with the 14 mm MX switch openings, stabilizer
openings, case mounting features and three LED windows defined together. A
plate drawing should include:

1. The 84 switch cutouts from `layout.json`, not from a visually scaled image.
2. Confirmed Cherry/MX stabilizer holes for the 6.25u spacebar and the large
   keys. The current PCB stabilizer markers are guides, not drill data.
3. A separate set of plate-to-case mounting holes or tabs. Do not copy the
   PCB holes until the case mounting strategy is chosen.
4. Clearance around the top USB-C and left AUX opening. The plate should not
   be used to hold a connector unless the connector's actual body and solder
   tails have been checked.
5. Three light openings or a light-pipe feature aligned to D85–D87. Keep the
   openings away from switch and stabilizer bodies.
6. No conductive metal close to the underside antenna region. FR4 itself is
   preferable to aluminium for the first RF prototype.

JLCPCB publishes FR4 capability well beyond the board's 316.8 x 126.3 mm
size. Its current capability pages list 1.6 mm FR4 and maximum dimensions far
larger than this board, but an FR4 plate with many internal switch cutouts is a
special mechanical use of the PCB process. Ask JLCPCB to review the Gerbers or
quote the plate as a routed board before relying on the advertised standard
process. The plate should be fabricated without copper, solder mask and
silkscreen unless a specific finish is wanted.

The normal plate choice to investigate is 1.5 mm FR4; 1.6 mm is also plausible
and matches the board material thickness. The exact thickness affects switch
retention, plate flex and case stack height, so it must be checked against the
chosen MX hot-swap socket, switches and stabilizers.

### Plastic or acrylic plate

A clear 1.5–3 mm acrylic or polycarbonate plate is useful for the first physical
alignment test. It makes the keys and LED windows easy to inspect and is
electrically benign around the antenna. Acrylic is more brittle than FR4 and
needs generous edge radii, screw clearances and support around the spacebar.
Polycarbonate is tougher but may be more difficult to source at a low price.

The Stacked75 product is evidence that a layered acrylic case with an FR4 plate
is a current listed keyboard construction. A custom version can use the same
concept while keeping the project geometry, port cutouts and antenna clearance
under our control.

### Purchased 84-key plate

YMDK sells an 84-key PC plate described as supporting KBD75 V1/V2 and YMD75
V1–V4 PCBs, and a third-party seller advertises an 84-key FR4 plate compatible
with YMD84/KBD75 cases. These products can help validate the switch and
stabilizer geometry, but neither is a drop-in plate for the custom PCB without
checking its outline, mount holes, USB opening, AUX opening and LED area.

## Case approaches

### Recommended: custom printed plastic case

Design a shallow tray or gasket-style case around the final PCB and plate,
then export STEP and STL. JLC3DP explicitly offers custom 3D-printed keyboard
shells alongside JLCPCB, so it is a possible one-stop manufacturing route.
Keeping the authoritative model in FreeCAD or OpenSCAD and submitting neutral
STEP/STL files retains the option to print locally or use another service.

The case model needs a removable underside or service opening for the compute
and DAC components, a top-edge USB-C opening, a lower-left AUX opening, three
LED windows, and an RF-safe region beneath the spacebar. A plastic case also
avoids placing a large conductor around the NORA module. The actual antenna
clearance from the u-blox integration manual still applies; plastic does not
remove the need to check the plate, stabilizer wire, screws and any metal
weights.

### Low-cost fit prototype: acrylic sandwich

Use a custom FR4 or acrylic switch plate, acrylic spacers, and a clear acrylic
bottom. This is inexpensive, easy to inspect and provides an early test of key
alignment, stabilizer travel, connector access, component height and LED
visibility. It is a better first case than committing to an expensive machined
aluminium enclosure while the underside layout is still provisional.

### Custom aluminium case

This gives the best stiffness and finish but should be a later option. The
bottom case would need a defined RF keepout or non-metal window around the NORA
antenna, along with insulation from the underside components. The case drawing
must be made from the final PCB and plate, not from nominal “75%” dimensions.

## Custom-print cost estimate

An exact JLC3DP price requires an STL, STP, STEP, OBJ or 3MF upload. The quote
page calculates both the part price and shipping from the uploaded geometry;
JLC3DP publishes only a $0.30 starting price, which is not a useful estimate
for a 317 mm keyboard enclosure. The service also states that gross or volume
weight can affect the final shipping charge.

For budgeting this project, use the following planning ranges for one complete
case made as a top and bottom shell. These are estimates, not a JLC3DP quote;
they include a conservative allowance for a large one-off print but exclude
the PCB, plate, fasteners, foam, tax and any local import charges.

| Print approach | Parts estimate | Shipping/handling allowance | Planning total |
| --- | ---: | ---: | ---: |
| FDM or basic resin fit-check part(s) | US$20–50 | US$15–35 | US$35–85 |
| Functional nylon PA12/PA11 shell, top and bottom | US$45–100 | US$20–50 | US$65–150 |
| Higher-finish SLA resin shell, top and bottom | US$60–130 | US$20–50 | US$80–180 |

At the 2026-09-04 indicative rate of US$1 = AU$1.3881, the functional nylon
range is approximately AU$90–210 delivered before tax and import charges. A
reasonable working budget is **AU$120–200** for a functional nylon case from
JLC3DP, with the understanding that the quote can move outside that range if
the case is thick, heavily finished, split into more parts or charged by volume
weight. A community report of roughly US$20–30 per printed case part provides
an anecdotal lower-cost reference, but it is not a controlled quote for this
board.

The custom print is therefore likely to cost more than the listed US$47.90
XD84 aluminium case before shipping, but that stock case is tied to the XD84
PCB and does not provide this project's USB-C, AUX, underside-component, LED
or antenna clearances. A custom print can still be the lower-risk option for
the first integrated prototype.

The most economical sequence is to print a simple fit-check shell or side
walls first, then order the final nylon top and bottom after the plate and
component-height checks pass. JLC3DP says that hollowing parts, choosing the
process/material carefully, cutting large parts into sections and combining
small parts can reduce cost; those choices need to preserve screw bosses,
connector openings and case stiffness.

## Cheaper case options

The lowest-cost case that still suits the current board is a simple sandwich:
a custom switch plate, nylon or brass spacers, and a flat bottom panel. It
does not need a curved or hollow printed shell. This leaves the underside
compute and audio components accessible, makes the USB-C and AUX openings easy
to place, and keeps metal away from the NORA antenna. The plate and bottom can
also be replaced independently if the layout changes.

The following are planning allowances for one prototype. Local cutting prices
depend on the submitted drawing, holes, edge finishing, quantity and delivery;
they are not quotes for this board.

| Option | Planning cost | Suitability for this board |
| --- | ---: | --- |
| Flat plate + bottom panel + M2 spacers | **AU$35–80** | Cheapest practical custom enclosure. Use a 1.5–1.6 mm FR4 or 3 mm acrylic switch plate, a flat acrylic/FR4/PVC bottom, and six or more spacers. Add a separate small cover or leave service access around the underside electronics. |
| Layered acrylic sandwich | **AU$60–120** | Two or three laser-cut acrylic layers give a more finished case while retaining RF-safe plastic and visible LEDs. The upper layer needs a custom 84-key switch plate and the bottom needs USB, AUX, reset and antenna clearances. |
| Local FDM print | **AU$20–70** where a printer or maker service is available | Lowest-cost way to get side walls or a tray. PLA is good for fit checks; PETG or ASA is better for heat and durability. Expect visible layer lines and possible warping on a 317 mm part. |
| JLC3DP FDM print | **AU$60–130 delivered** as a planning allowance | Less expensive than outsourced nylon in many cases, and JLC3DP lists ABS, ASA, PLA, PA12-CF and TPU FDM materials. The actual quote still requires the final model upload. |
| JLC3DP nylon shell | **AU$90–210 delivered** from the estimate above | Better final-case durability and complex geometry, but it is no longer the cheap option. Keep it for the final revision after the plate and port checks pass. |
| Restocked generic XD84 plastic case | **About US$19–24 plus shipping** based on the observed listing | Lowest purchase price, but the observed listing was sold out and the mounting holes and connector openings are XD84-specific. It would require an adapter plate or a PCB redesign and is therefore not the lowest-risk route. |

There are inexpensive local material routes in Australia. Custom KBD lists
custom acrylic laser cutting from AU$14 and operates from an Australian
warehouse. CDC Laser in Perth sells sheet acrylic and accepts custom profile
cutting quotes. Cutout Plastics lists 3 mm acrylic cut-to-size examples from
about AU$10.39 for 300 x 300 mm and AU$18.48 for 400 x 400 mm before any
project-specific cutting, shipping or finishing. Associated Plastics lists 3
mm acrylic at AU$75/m², with drilling and complex cutting priced separately.
These figures make a local acrylic sandwich worth quoting before ordering a
large printed shell.

For this design, the practical cost order is:

1. **Cheapest:** a flat acrylic or FR4 bottom, a custom plate, and spacers.
2. **Best first enclosure:** a layered acrylic sandwich with a removable
   bottom layer.
3. **Best low-cost printed enclosure:** a locally printed FDM tray or split
   shell.
4. **Best final enclosure:** a split nylon shell, only after the mechanical
   interfaces are frozen.

Avoid buying a generic aluminium 75% case just because its outside dimensions
look close. A conductive enclosure can complicate the NORA antenna, and the
current board has a top USB-C, lower-left AUX jack, underside electronics and
right-edge LEDs that do not follow a universal 75% mounting standard. An
off-the-shelf plastic case is safer electrically, but still needs its PCB,
plate, hole pattern and port openings checked together.

The recommended next step is to make a custom two-panel prototype: the exact
switch plate plus a plain 3 mm acrylic bottom, joined by M2 spacers. Add only
the three LED openings and the connector cutouts needed for the current
revision. This gives a usable case at low cost and produces the dimensions
needed for a later printed tray.

### AliExpress listings checked

AliExpress product pages were not consistently readable by the research tool,
so the prices below were checked through indexed AliExpress price-history
pages. The direct item links are included for manual review. AliExpress may
show a different variant, currency, shipping price or availability after
login.

| Listing | Observed listing price | Assessment |
| --- | ---: | --- |
| [YMDK 84 acrylic kit, item 32949723394](https://www.aliexpress.com/item/32949723394.html) | **US$49.50–104.64** | A real 84-key acrylic case/plate listing from YMDK, but the price range covers product variants and may include PCB or complete-kit options. It is built around the YMD75/84 ecosystem, so it needs the case mounting drawing and a port-height check before being considered. |
| [KPrepublic XD84 plastic case, item 32820056805](https://www.aliexpress.com/item/32820056805.html) | **US$21.83** in the indexed listing | The most attractive purchased-case price found. It is explicitly for the XD84/EEPW84 PCB and plate; its mounting points, USB opening and internal height are not known to match this project. The listing was old and availability needs checking on AliExpress. |
| [KPrepublic XD84 stainless case, item 32821807795](https://www.aliexpress.com/item/32821807795.html) | **US$47.14** in the indexed listing | Cheaper than a custom nylon print but a poor fit for this radio board: it is conductive, tied to XD84 geometry, and would need an antenna keepout or non-metal window. |
| [84-key PC plate for KBD75/YMD75, item 1005002822615066](https://www.aliexpress.com/item/1005002822615066.html) | **US$15.58** observed | Not a case, but potentially useful for a cheap switch-alignment prototype. It is specified for KBD75/YMD75 revisions, so the switch centres, stabilizers, border, LED openings and connector clearances must be checked against `layout.json` before ordering. |
| [Geekria 84-key hard case, item 1005006273867158](https://www.aliexpress.com/item/1005006273867158.html) | **US$36.70** observed | A travel/storage case rather than a keyboard enclosure. It cannot replace the custom tray, although it could protect the finished keyboard during transport. |
| [Akko ACR75 acrylic kit, item 1005009256564356](https://www.aliexpress.com/item/1005009256564356.html) | **US$73.45** observed | An 81-key complete kit with an acrylic-stacked case, not a case-only part and not compatible with the current 84-key custom PCB without a redesign. |

The AliExpress result worth investigating first is the **YMDK 84 acrylic
case**, but only if the seller confirms that a case-only or case-and-plate
variant is available and supplies the mounting-hole and connector geometry. The
XD84 plastic case is cheaper, but an adapter plate would probably remove much
of its price advantage and still would not solve the underside audio and
compute clearance.

## Free, reviewable design workflow

The least vendor-dependent workflow is:

1. Keep `layout.json`, `matrix.csv`, the KiCad PCB and a case/plate parameter
   file in Git as the authoritative inputs.
2. Generate the plate as DXF/SVG from the exact switch centres. The open-source
   ai03 Plate Generator is client-side, exports DXF/SVG, and exposes cutout,
   fillet and kerf settings. It is useful for checking switch geometry, but its
   AGPL project should be treated as a tool, not as a substitute for our
   committed plate source.
3. Generate the case from explicit parameters in FreeCAD or OpenSCAD. FreeCAD
   is open-source parametric CAD with no vendor lock-in; OpenSCAD is free,
   script-based CAD that keeps dimensions in a text file. Export STEP/STL for
   manufacturing and a simple preview for review.
4. Make a 1:1 paper or low-cost plate test before committing to a case. Check
   keycap collision, stabilizer wire position, underside component height,
   connector insertion, LED visibility and the antenna region.
5. Only after those checks should mounting holes, case bosses, gasket tabs,
   port cutouts and final PCB outline be frozen.

KLE is useful for inspecting and exchanging layout data, but it does not define
case mounting or electrical placement. It recommends downloading layout JSON
for local backup, which is consistent with keeping the project reviewable in
Git. The current project already keeps the layout locally rather than relying
on an online editor.

## Sources

### Layout and indicator precedents

- [75% keyboard layout guide](https://www.keyboardsimulators.com/layouts/75-percent) — compact 75% and exploded-layout geometry discussion.
- [TKL/80% layout overview](https://www.keyboardsimulators.com/layouts/tkl) — 87-key ANSI TKL reference at 19.05 mm pitch.
- [LEOBOG Hi75 product page](https://leobogtech.com/products/epomaker-leobog-hi75?variant=50607050096958) — current 81-key 75% product example.
- [LEOBOG Hi75 review](https://aphnetworks.com/reviews/leobog-hi75/2) — observed three indicators below the knob and beside the navigation keys; dimensions and port location.
- [Ducky downloads](https://ducky.global/pages/downloads) — current One 2 and One 3 80% TKL product variants and manuals.
- [ASUS indicator LED guide](https://www.asus.com/us/support/faq/1054285/) — conventional right-side and upper-right indicator placement.

### Cases and plates

- [KPrepublic XD84 collection](https://kprepublic.com/collections/xd84) — current XD84 case and plate listings and observed stock labels.
- [KPrepublic XD84 aluminium flat case](https://kprepublic.com/products/anodized-aluminium-flat-case-with-metal-feet-for-custom-mechanical-keyboard-black-siver-grey-colorway-for-xd84-75) — $47.90 listing, XD84 support and 315 x 126 x 23 mm dimensions including feet.
- [YMDK 84 acrylic kit on AliExpress](https://www.pricearchive.org/aliexpress.com/item/32949723394) — indexed listing with YMD75/84 identification and observed US$49.50–104.64 variant range.
- [KPrepublic XD84 plastic case on AliExpress](https://alitools.io/fr/showcase/xd84-eepw84-boitier-en-plastique-noir-blanc-etui-pour-xd84-70-eepw84-pcb-et-plaque-32820056805) — indexed listing identifying the XD84/EEPW84 PCB and plate and observing US$21.83.
- [KPrepublic XD84 stainless case on AliExpress](https://alitools.io/es/showcase/funda-curvada-de-acero-inoxidable-para-xd84-eepw84-75-carcasa-cerrada-con-teclado-personalizado-parte-superior-e-minuscula-32821807795) — indexed listing with observed US$47.14 price.
- [84-key PC plate on AliExpress](https://www.pricearchive.org/aliexpress.com/item/1005002822615066) — KBD75/YMD75 compatibility and observed US$15.58 price.
- [Geekria 84-key hard case on AliExpress](https://www.pricearchive.org/aliexpress.com/item/1005006273867158) — observed 84-key travel-case listing at about US$36.70.
- [Akko ACR75 kit on AliExpress](https://www.pricearchive.org/aliexpress.com/item/1005009256564356) — observed 81-key acrylic kit listing at US$73.45.
- [YMDK 84-key acrylic kit](https://ymdkey.com/products/ymdk-84-kit-cnc-acrylic-case-anodized-plate-underglow-rgb-fully-programmable-pcb-stabilizers-for-75-84-keyboard-ansi-iso-layout) — 317 x 129 x 14 mm published size, case/plate options and observed stock state.
- [YMDK 84-key PC plate](https://ymdkey.com/products/ymdk-ymd75-kbd75-v1-v2-pc-plate-for-kbd75-v1-v2-ymd75-75-84-keyboard-ansi-iso-layout) — named PCB compatibility and warning to select the correct case size.
- [YMDK 84-key wood case](https://ymdkey.com/products/ymd75-75-84-walnut-wood-wooden-case-compatible-with-ymd75-v2-v3-pcb-kbd75-type-c-pcb) — named PCB compatibility, size and observed stock state.
- [CannonKeys Stacked75](https://cannonkeys.com/products/stacked75-keyboard-kit) — seven-layer acrylic case and 1.6 mm FR4 plate reference.
- [KBDfans plate downloads](https://kbdfans.com/pages/plate-files-document) — downloadable Tofu84 and other named plate files.
- [84-key FR4 plate listing](https://jakespecial.com/en/product/fr4-75-keyboard-plate-for-84-key-layout/) — third-party 84-key FR4 plate and compatibility claims.

### Fabrication and CAD

- [JLCPCB capabilities](https://jlcpcb.com/capabilities/Capabilities%2C/) — FR4 thickness, board dimensions and tolerance information.
- [JLCPCB board dimensions](https://jlcpcb.com/help/article/pcb-dimensions) — current 2-layer and 4-layer FR4 size limits and irregular-board review note.
- [JLC3DP custom keyboard printing](https://jlc3dp.com/features/custom-3d-printed-keyboard) — custom printed keyboard shell service.
- [JLC3DP instant quote](https://jlc3dp.com/3d-printing-quote?from=cld) — supported upload formats, minimum wall guidance and geometry-dependent quote/shipping fields.
- [JLC3DP general service page](https://jlc3dp.com/?from=jlc3dpofficial) — $0.30 starting price, materials/processes, no minimum order and cost-reduction guidance.
- [Community JLC3DP case report](https://www.reddit.com/r/MechanicalKeyboards/comments/1i2j5u7/having_fun_with_designing_cases_for_my_keyboard/) — anecdotal report of approximately US$20–30 per printed case part.
- [USD/AUD 2026 rate history](https://www.exchangerates.org.uk/USD-AUD-spot-exchange-rates-history-2026.html) — indicative rate used for the rough AUD conversion.
- [Custom KBD acrylic components](https://customkbd.com/collections/acrylic-components) — Australian custom acrylic laser cutting listed from AU$14.
- [CDC Laser Perth](https://cdclaser.com.au/) — local acrylic material and custom profile cutting service.
- [Cutout Plastics 3 mm acrylic](https://www.cutoutplastics.com.au/store/Acrylic-cut-to-size-3mm-thick-p371963538) — local cut-to-size acrylic examples and observed prices.
- [Associated Plastics custom acrylic](https://associatedplastics.com.au/products/custom-cut-to-size-acrylic-sheets) — 3 mm acrylic per-square-metre pricing and separate drilling/cutting charges.
- [ai03 Plate Generator](https://github.com/ai03-2725/yet-another-keyboard-builder) — open-source, client-side DXF/SVG plate generation.
- [Keyboard Layout Editor source](https://github.com/ijprest/keyboard-layout-editor) — local layout JSON workflow.
- [FreeCAD](https://www.freecad.org/index.php?lang=eng_EN) — open-source parametric CAD.
- [OpenSCAD](https://openscad.org/about.html?r=prd-pds) — free script-based solid CAD.
- [u-blox NORA-B1 integration manual](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf) — antenna placement, ground and enclosure integration constraints.

No product files, CAD assets, plugins or manufacturing tools were downloaded
or installed during this research. The URLs are recorded for review before any
future download, consistent with the project instructions.

## Next mechanical checks

- Select the actual MX hot-swap socket and both large-key stabilizer variants.
- Produce a 1:1 switch/stabilizer plate preview and test it physically.
- Obtain or create a real AUX jack footprint with its body, solder tails and
  panel cutout; the current J4 is still a placeholder.
- Correct the USB-C footprint clearance issue and confirm the connector body
  against the top-edge case opening.
- Measure the underside height envelope for U4, U5, the DAC passives, reset
  switch and debug points.
- Decide whether the three indicators are exposed through round holes, a slot,
  or a light pipe, then reserve that geometry in the plate and case.
- Create a custom case mounting pattern and verify it against the six PCB holes.
- Review the radio antenna against the final plate, stabilizer hardware, screws,
  case material and any metal weights before fabrication.
