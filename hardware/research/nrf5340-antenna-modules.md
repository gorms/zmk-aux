# nRF5340 antenna module selection

Research date: 2026-09-05 (Australia/Perth).

## Recommendation

**Provisional first choice: u-blox NORA-B106-00B, JLCPCB C5438434.**
It meets the nRF5340 and integrated-antenna requirements and has the strongest
availability evidence among the four fully checked module listings. JLCPCB's
public page data currently marks it `InStock` and reports
`overseasStockCount: 36`. The 1–9 quantity tier is **US$14.7574 each**;
10–29 is **US$14.3643 each**, before assembly and other order costs.
[JLCPCB listing](https://jlcpcb.com/partdetail/U_BLOXAG-NORA_B10600B/C5438434)

**Procurement qualification:** this is stock advertised through JLCPCB, not
confirmation of units physically ready at its assembly factory. The count is
explicitly in an *overseas* field. If “in stock on JLC” means immediate factory
stock without procurement delay, that requirement remains unverified. Check
the signed-in part-order/PCBA flow for available quantity and delivery time
before freezing the module footprint. No parts have been ordered or reserved.

The module is a promising compute-board choice, but its host-ground guidance
needs to fit the intended board dimensions. Do that mechanical check before
committing to a very narrow controller board.

## Candidates and availability

The stock entries below came from direct public JLCPCB page fetches on the
research date, rather than search-result snippets. The JSON-LD availability
and embedded `overseasStockCount` fields are preserved in
[the stock evidence file](jlcpcb-module-stock-2026-09-05.json), together with
URLs, retrieval times, price tiers, and source HTML hashes. That file stores
selected product fields, not the full website response.

| Module | Antenna and approximate size | JLCPCB code | Availability evidence | Assembly listing |
| --- | --- | --- | --- | --- |
| **u-blox NORA-B106-00B** | PCB; 10.4 × 14.3 × 1.7 mm | **C5438434** | `InStock`; overseas count **36** | Extended, **Standard only**, X-ray required |
| Raytac MDBT53-1M | Chip; 9.3 × 14.3 mm | C5355663 | `OutOfStock`; overseas count 0 | Extended, Standard only, X-ray required |
| Fanstel BT40 | PCB; 14 × 16 mm | C7092386 | `OutOfStock`; overseas count 0 | Extended, Economic and Standard, X-ray required |
| Insight SiP ISP2053-AX-RS | Integrated; 8 × 8 × 1 mm | C6061891 | `OutOfStock`; overseas count 0 | Extended, Economic and Standard, X-ray required |

Stock and assembly sources:

- [NORA-B106-00B](https://jlcpcb.com/partdetail/U_BLOXAG-NORA_B10600B/C5438434)
- [MDBT53-1M](https://jlcpcb.com/partdetail/RAYTAC-MDBT531M/C5355663)
- [BT40](https://jlcpcb.com/partdetail/Fanstel-BT40/C7092386)
- [ISP2053-AX-RS](https://jlcpcb.com/partdetail/InsightSiP-ISP2053_AXRS/C6061891)

Technical sources:

- [u-blox NORA-B1 product page](https://www.u-blox.com/en/product/nora-b1-series-open-cpu)
  identifies the B106 as the open-CPU nRF5340 version with a PCB antenna.
- [Raytac's module-family introduction](https://raytaccorp.blogspot.com/2022/05/nordic-nrf5340-module-mdbt53-and.html)
  distinguishes MDBT53-1M's chip antenna from MDBT53-P1M's PCB antenna and
  MDBT53-U1M's external antenna connector. The full-size series exposes 48 GPIO;
  the smaller MDBT53V family exposes 25. Use the manufacturer's datasheet for
  design details; this older blog contains an erroneous M4F CPU description.
- [Fanstel BT40 family](https://www.fanstel.com/bt40f-nrf5340)
  distinguishes BT40's PCB antenna from BT40E's external antenna connection.
- [Insight SiP ISP2053 datasheet, distributor-hosted manufacturer PDF](https://datasheet.lcsc.com/datasheet/pdf/a25e8fca5a2630f1b4e4038651ac6019.pdf?productCode=C6061891)
  documents integrated RF matching, antenna, both crystals, and USB/I²S/PDM.
  This retrieved copy is revision R4, January 2022; obtain the latest before
  using its footprint or pinout.

## NORA-B106 fit for this keyboard

The family supports USB, I²S, PDM, and custom firmware; u-blox explicitly lists
LE Audio. This provides the necessary hardware interfaces for the proposed
keyboard/audio design, without establishing that the combined firmware is
already implemented. [Manufacturer overview](https://www.u-blox.com/en/product/nora-b1-series-open-cpu)

From the [NORA-B1 datasheet, UBX-20027119 R13](https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf):

- USB is a **12 Mbit/s full-speed device** interface. It exposes USB_DP,
  USB_DM, and VBUS; VBUS is required for USB operation. It is not a USB host
  for attaching a USB headset directly.
- The 32 MHz crystal is integrated. A precision 32.768 kHz crystal is
  **external**; the internal low-frequency RC alternative is ±250 ppm.
  Reserve P0.00/XL1 and P0.01/XL2 provisionally for a crystal until the audio
  firmware's clock requirements are checked.
- B106 has the internal PCB antenna. B100/B101 are different antenna
  options, not automatic substitutions. The B106 ANT pin is disconnected
  internally.

## Antenna and compute-board implications

An integrated antenna removes the custom RF matching/antenna design task,
but still requires the specified host PCB environment.

The [integration manual, UBX-20027617 R10](https://content.u-blox.com/sites/default/files/NORA-B1_SIM_UBX-20027617.pdf),
§6.3.3, pp. 37–38, recommends centering the module on a PCB edge, preferably
the longest edge; extending ground at least 10 mm on the other three sides;
and following the exact antenna keepout on every layer. Connect the six
additional antenna-area ground pads. Keep large/metal parts at least 10 mm
from the antenna. Figures 10–11 govern the geometry: do not replace them
with a generic rectangular “no copper under module” rule.

**Design inference:** a tiny plug-in board may not accommodate the recommended
ground extension. Place the compute board where the shield, switch plate,
battery, connectors, and case respect the antenna space too. Do not assume
the shield's ground plane automatically substitutes for the module's host
ground. We should decide the board outline and antenna position together.

The same manual (§6.5–6.6) requires accessible SWD for initial programming
of the blank module and specifies 90 Ω differential routing for USB. Plan
SWDIO, SWDCLK, voltage reference, ground, and preferably reset access.

## Audio and firmware implications

Nordic supplies nRF5340 LE Audio examples including a USB dongle, headset,
and broadcast receiver; its stack uses a network-core controller, LE Audio
profiles, and LC3. This is a useful starting point for the audio path.
[Nordic LE Audio software](https://www.nordicsemi.com/Products/Wireless/Bluetooth-LE-Audio/Development-Software)

Engineering items to resolve before drawing the complete schematic:

1. Define audio direction: microphone capture, speaker/headphone playback,
   or both; specify channels and sample rates.
2. Decide whether audio crosses only USB/Bluetooth or also local I²S/PDM
   hardware. Local analog audio needs the appropriate codec/amplifier or
   microphone path; the radio module alone does not define it.
3. Validate simultaneous keyboard HID and audio operation in the project's
   actual firmware, including USB descriptors, radio scheduling, and memory.
   A module's LE Audio capability is not proof of a working ZMK integration.
4. Choose a supported module supply configuration, clock source, and GPIO
   budget before fixing the compute-board/shield connector.

## Selection and schematic next steps

1. Confirm C5438434's delivery path and quantity in JLCPCB; its listing requires
   Standard PCBA. Recheck prices and stock at ordering time.
2. Check that the compute-board outline can satisfy NORA-B106's ground and
   antenna geometry. If not, reconsider the module/form factor before routing.
3. Create or import a native KiCad symbol and footprint for the **exact B106**
   variant. Verify every module pad, including its antenna-area ground pads,
   against the current manufacturer drawing. The previously installed JLC
   library is not evidence that this module's CAD model is available or correct.
4. Build separate schematic sheets for the module/debug/clock, USB/power,
   audio interface, and shield connector. No schematic or pin assignment has
   been changed as part of this research.

Do not substitute a bare nRF5340 IC merely because it is in stock: it loses
the integrated antenna/RF design benefit. Also avoid treating generic
“JLCPCB Assembly” catalogue entries or evaluation boards as purchasable
production modules. For example, [generic mdbt53 C9900285023](https://jlcpcb.com/partdetail/JLCPCBAssembly-mdbt53/C9900285023)
does not establish stock of the exact Raytac MDBT53-1M antenna variant.
