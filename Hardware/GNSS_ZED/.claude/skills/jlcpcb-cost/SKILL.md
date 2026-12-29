---
name: jlcpcb-cost
description: Estimate and reduce the JLCPCB assembly and fab cost of the navigator-usb board. Use before ordering, when adding or changing a part, value, package or via, when choosing the board quantity, and when asked how to make the board cheaper.
---

# JLCPCB cost for navigator-usb

The board is ordered from JLCPCB as Standard PCBA. Economic PCBA is not an option: the LSM6DSV, BMM350, IIS2MDC and MMC5983MA are Standard-only parts.

## Estimate

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
  .claude/skills/jlcpcb-cost/jlc_cost.py navigator-usb/navigator-usb.kicad_pcb 5 10
```

It prints the BOM lines, SMD joints, X-ray parts, assembled sides, hand-soldered parts, and the assembly fees for each board count.
It reads the board, so run the DRC parity check first to be sure the board fields match the schematic.
Parts, PCB fab and shipping come only from the live quote (https://cart.jlcpcb.com/quote). Import into Brazil multiplies the landed cost by about 1.93 to 2.0.

Fees, tiers and the sources behind them are in [reference.md](reference.md), sections 3 and 6.4.
That file was written for an earlier draft (RP2354B QFN-80, two CAN buses, a radio module), so its section 0 does not describe this board. The fee tables, the checklist in section 4 and the passive lists in section 7 still apply.

## What drives the price

| Fee | Rule | Cost |
|---|---|---|
| Feeder loading | every unique LCSC number, Basic or Extended | $1.53 per line |
| Setup and stencil | one SMD part on the bottom doubles both | $33.77 per order for the second side |
| X-ray | every QFN, DFN, LGA, WLCSP or BGA, per board | $1.64 (1–10), $0.82 (11–50), $0.49 (51–200) per placement |
| THT | only when JLC solders it | $3.58 per order + $0.0164 per joint |
| Fab | holes under 0.3 mm with a via under 0.45 mm, via-in-pad (POFV) | surcharge, about $20 for POFV |

Setup, stencil and loading are paid once per order, so the cost per board almost halves from 5 to 10 boards.

## Rules

- Before adding a value, look for one already in the BOM: `kicad-cli sch export bom --group-by 'Value,Footprint,LCSC'`. A new line costs $1.53 per order.
- One value, one part: every 1uF is 0603 C15849 and every 10uF is 0603 C96446. Do not add the same value in a second package.
- Pick ratios from values already on the board. The TLV62569 divider is 10k/2.2k (3.33 V) and the USB series resistors share R1's 33 Ω.
- Keep a value the datasheet sets: crystal load caps, the BMM350 CRST cap, the IIS2MDC C1 cap, L1, R1, R2/R3, R12.
- Prefer SOIC, SOT or TSSOP over QFN, DFN or LGA when choosing a new part: a hidden-joint part costs X-ray on every board.
- Parts soldered by hand (PWM, SERVO_V and SERVO_GND headers, H, JP, TP) have no `LCSC` field. JLC leaves them out, and they do not count as an assembled side.
- Vias are 0.45/0.2 mm or bigger. No via in an SMD pad except the thermal vias in U1's exposed pad, and never order POFV.
  Where a 0.45 mm via does not fit, feed the pad on the same layer from a neighbouring pad of the net (U3 pin 12 takes +3V3 from pin 8).
- The board is 32×55 mm, under JLC's 70×70 mm Standard minimum, so the quote adds rails or a panel. Check the fee on the quote.

## Open options

Measured on 2026-12-05 (40 lines, 411 joints, 10 X-ray parts, both sides, 10 boards: $185.27 in assembly fees).

| Option | Saves per order | Cost of doing it |
|---|---|---|
| PWM_PWR and RGB2 to BM04B (PWM_PWR pins in parallel, 2 A instead of 1 A) | $3.06 | 2 footprints, new cables |
| Drop a redundant sensor (2 IMUs, 3 magnetometers) | $1.53 + X-ray + part, each | product decision |
| One-sided assembly | $33.77 | 37 parts move to the top: the board grows by 25–35% and most of it is rerouted |
| One-sided without the SD card (SD and R14–R18 go) | about $35 | 31 parts move, top courtyards at 62%: may fit in 32×55 mm. Log to a W25Q128JV in SOIC-8 instead |

Run the estimate again after any change and update this table.
