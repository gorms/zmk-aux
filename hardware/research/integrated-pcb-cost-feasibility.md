# Combining compute and keyboard PCBs

Research date: 2026-09-05. Decision on 2026-09-06: proceed with the integrated
four-layer architecture in `../keyboard75/keyboard75.kicad_pro`. The superseded
separate-board files were removed at the user's request and remain in Git history.

## Recommendation and feasibility

An integrated four-layer PCB is the preferred first-prototype architecture
if replaceable/reusable compute modules are not a requirement. An integrated
two-layer PCB is plausible, but not yet demonstrated by routing. The keyboard
matrix itself is not the main obstacle; the dense module footprint, USB return
path and ground continuity around the electronics are.

Combining boards removes two male headers, two female sockets and their 128
through-hole solder joints, the small PCB, and daughterboard mounting hardware.
It also removes the header discontinuity from USB and the board-to-board I2S
connections. SWD test access must remain. Repairing/replacing the processor
would then involve the full keyboard PCB, and electronics-only revisions would
require another large-board order.

Only 27 GPIO are used by this shield: 22 for the matrix and five for audio.
The current separate compute board exposes 46 GPIO. Integration therefore
avoids routing unused GPIO to headers. Pad choices can be reconsidered to ease
escape, with corresponding schematic and firmware changes; GPIO capabilities
and reserved functions must still be respected.

### Two layers

The PCM5102A is not inherently a four-layer part: TI's layout guidance uses
signal routing on top and ground on the bottom, with close decoupling and
separation between digital clocks and analog outputs. This supports a local
two-layer audio section, not an assurance that a complete keyboard will meet
its noise specifications. [TI datasheet, section 12](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf)

For the radio module, preserve ground below its body, apply the antenna
exclusion on every copper layer, and provide surrounding ground. The vendor
prefers an edge location away from corners and nearby metal. Its USB guidance
specifies 90-ohm differential routing. These constraints remain on either
architecture. [NORA integration manual, sections 6.3.3, 6.6.2 and 6.8](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf)

USB is full-speed, 12 Mbit/s, rather than 480 Mbit/s. That helps practical
layout feasibility, but does not remove impedance and return-path requirements.
[NORA datasheet, section 2.5.7](https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf)

A credible two-layer attempt would reserve the reverse copper under the
electronics primarily for ground, keep module/USB/DAC close, route matrix
crossings away from this region, and use ground stitching outside antenna
exclusions. The present module footprint has many 0.6 mm pads on a 1.1 mm grid:
a 0.15 mm track plus two 0.15 mm clearances fits the nominal 0.5 mm channel.
That arithmetic is only a local escape check, not proof that every used signal
and ground pad can be routed. Via placement and the irregular pad array need
an actual fan-out study. Avoid adding expensive fabrication options just to
force two layers.

JLCPCB's standard controlled-impedance service starts at four layers. Standard
1 oz two-layer fabrication supports 0.10 mm track/space, so 0.15 mm local
escape geometry is within the published copper limit. Manufacturing limits
alone do not establish electrical performance.
[JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

### Four layers

Use an uninterrupted inner ground reference under the electronics (except
antenna exclusions), outer layers for components and much of the matrix,
and the other inner layer for power and supplementary routing. If critical
signals/components are placed on the bottom, provide a suitable adjacent
reference there too. Select the actual JLC stack-up before sizing USB tracks.
Four layers substantially ease the conflict between signal escape and ground
continuity. They do not automatically solve antenna or audio placement.

For agent-assisted work, four layers should reduce routing retries and manual
review effort. This is an engineering judgment, not a measured token/hour
estimate. A routed two-layer experiment is useful if minimum recurring PCB
cost matters more than initial layout effort.

## Size and mechanical implications

The current shield's bounding box is 316.8 × 170.3 mm (539.51 cm²), while its
L-shaped material area is 427.40 cm². The daughterboard is 36 × 40 mm
(14.40 cm²). Use the full bounding dimensions when requesting a quote; do not
assume the missing corner receives a proportional discount.

Integration releases the connector and stacking space, so the 44 mm-tall bay
may be reduced. It does not prove that the bay can disappear: the module,
antenna clearance, USB, jack and hot-swap mechanics still require room. A
316.8 × 126.3 mm rectangle is an optimistic comparison case, not a validated
layout. Its bounding area is 25.8% smaller; the price reduction need not equal
that percentage. Keep the electronics toward the top right but inset the
antenna from the extreme corner and away from metal plate/case parts.

## Cost scope

Compare five bare boards per design, standard FR-4, green mask, 1.6 mm,
1 oz outer copper, ordinary through vias, no rush service. Four layers
normally use 0.5 oz inner copper. Shipping to Australia, tax, components,
assembly, stencils, and optional finish/advanced-process charges are separate.
Prices must distinguish an actual calculator quote from a planning allowance.
The NORA module, DAC and nearly all other component costs are shared by both
architectures; they are not savings from integration.

### Preliminary bare-board budgets (USD)

**These are broad planning allowances, not JLCPCB calculator quotes.** A
research sub-agent could read calculator options but could not obtain a live
total. Confidence is low, especially for two-layer pricing. Assume lead-free
HASL for comparison; if assembly review calls for ENIG, obtain another quote.

| Architecture / dimensions | Five boards or complete board sets | Per keyboard allocation at quantity five |
| --- | ---: | ---: |
| Integrated 2-layer, current 316.8 × 170.3 mm envelope | $30–60 | $6–12 |
| Integrated 4-layer, same envelope | $50–100 | $10–20 |
| Separate 2-layer shield plus 36 × 40 mm 4-layer compute | $37–80 | $7.40–16 |
| Integrated 2-layer, optimistic 316.8 × 126.3 mm rectangle | $25–55 | $5–11 |
| Integrated 4-layer, optimistic smaller rectangle | $45–90 | $9–18 |

The separate design allowance adds $7–20 for five small compute PCBs to the
large two-layer allowance. Per-keyboard numbers allocate the five-piece order
across five keyboards; they are not a price for ordering just one PCB.
The ranges overlap and cannot establish the cheapest assembled architecture.

The four-layer estimate has a historical area-rate anchor: JLCPCB published
$70.60/m² on March 6, 2024, with a 1 m² example totaling $106.30 after other
charges. Five current bounding boxes total 0.269755 m², giving $19.04 at that
historical area rate alone. The smaller rectangle gives $14.12. Neither is
a complete or current fabrication price; the table adds a broad budgeting
allowance for other charges and uncertainty. No applicable published
two-layer tariff was obtained, so that range is judgment rather than a
rate-derived result. [Historical official rate](https://jlcpcb.com/news/discount-on-quality-4-layer-pcbs)

JLCPCB's August 2026 notice concerns removal of volume surcharges, particularly
above 50 m²; it does not give a five-board tariff. It explicitly directs users
to the live calculator for final pricing. Do not infer that this prototype
qualifies for a new discount from that notice.
[Current pricing notice](https://jlcpcb.com/news/jlcpcb-fr4-pcb-price-adjustment-august2026)

No coupons are deducted. The advertised prototype coupon has a 100 × 100 mm
size limit, which both keyboard envelopes exceed; the compute PCB fits that
dimensional limit but price and account eligibility are unverified.
[Coupon conditions](https://jlcpcb.com/events/free-pcb-prototype)

### Assembly and connectors

The published August 20, 2026 assembly schedule lists Economic setup $8.18
plus stencil $1.53, or Standard single-side setup $25.56 plus stencil $8.21.
Combining two separately assembled designs into one could therefore avoid
$9.71 or $33.77 per batch in those two line items, **only if assembly service
and side-count remain comparable**. These are not complete assembly prices.
Parts, feeders, handling, fixtures, X-ray and other applicable fees remain.
[Official assembly fees](https://jlcpcb.com/help/article/pcb-assembly-price)

Do not assume Economic eligibility or one-sided assembly: the module reflow
requirements and the placement of hot-swap sockets versus electronics must
be checked. Moving a design from one-sided to two-sided assembly can erase
setup savings. If only the compute PCB is machine assembled and the shield
is hand assembled, there is no second assembly setup to eliminate.

Connector suppliers are not selected, so connector dollar savings are not
priced. The known reduction is four 32-contact connector bodies per keyboard,
128 connector solder joints, and daughterboard mounting hardware. A complete
BOM/assembly comparison should add their actual prices and assembly method.

For a first batch, the recommendation is integrated four-layer on engineering
grounds, not a proven lowest total price. If electronics replaceability or
repeated module experiments are priorities, the separate design retains a
strong advantage. Obtain matched live quotes at the final outline before
locking cost-sensitive choices.
