# GNSS_ZED pre-fabrication review (2026-12-28, round 3)

Hand assembly is planned for March. The schematic has the new power feed, and the board has layout B with the
power path routed, the thermal vias in and the silk labels on. **Do not order yet:** the items under "Still open"
need your answers, and the fabrication files have to be generated (none are kept here).

## Layout B, on the board

- 104.5 x 70 mm (widened 4.5 mm for the battery fuse). The charger sits below the modem; only the 5 V regulator stays under it.
- SD, USB, J7, their small parts, C12-C14, D7, H3 and H4 moved 12 mm down. SD, USB and J7 traces were lengthened to follow.
- CELLS1 stands between L3 and the SD socket.
- GNSS connects by cable to GNSS1. Mounting the module on the board (option C) is dropped.
  GNSS1: 1 +5V, 2 to module RX1, 3 from module TX1, 4 SDA, 5 SCL, 6 GND.

## GNSS I2C (2026-12-29, reported by the reviewer)

The change to the 6-pin header had left I2C bus 0 (IO18 SDA, IO17 SCL) connected to nothing.

- **The cable is no longer one to one.** Module J3 pins 4 and 5 are `NC`: take wires 4 and 5 to the `SDA` and `SCL`
  holes on the module's side header (names read from the listing photo). Wires 1, 2, 3 and 6 still go to J3.
- R29 (SDA) and R30 (SCL), 5.1k to 3.3 V, left of U2. To see whether the module has its own, measure `SDA` to
  `3V3` on the unpowered module: a few kohm means it does, and R29 and R30 can stay empty.
- The tracks are about 47 mm long with 4 vias each. 3 ground stitching vias were removed, and the U3 and `GNSS`
  silk text moved a little.
- Checked: the netlist differs only by the above; ERC has 2 fewer warnings; DRC has 0 unconnected, 0 parity
  differences, 0 copper errors and the same 22 silkscreen warnings. Not tested on hardware.

## Power switch and battery fuse (2026-12-29, reported by the reviewer)

**`PWR` header (PWR1), top left.** Jumper or switch fitted = on, open = off.

- R1 is now 100k (C2907217) from VCC to U1's enable pin, and PWR1 pulls that pin to GND.
- Off stops the 5 V rail and everything fed from it. The charger still runs.
- **Off is not a storage state:** the pack still drains about 3.5 mA (estimated: XL4001, D7 and the dividers),
  so 3000 mAh is flat in about 5 weeks. Pull the blade fuse, or unplug J5.

**Battery fuse, between J5 pin 2 and PS_ON. Fit F2 or F3, not both** (both fitted gives no real fuse rating).

| | Part | Note |
|---|---|---|
| F2 | 1812 polyfuse, 2 A 30 V, C2760293 | resets itself; holds about 1.45 A at 60 °C; out of stock in the sheet |
| F3 | your mini blade holder, C19727304 | 3 A blade suggested |

- F3's footprint is imported with `easyeda2kicad` into `lib/jlc.pretty` (new `fp-lib-table`). It matches the
  datasheet's 13.47 x 3.40 mm pin spacing. Test fit the holder on a 1:1 print before ordering.
- The fuse sits after J5: it does not protect the wire from the pack to the terminal.
- A polyfuse in series also lowers the voltage reaching the pack a little (estimated 0.04 to 0.12 V).
- F3 stands outside the modem; F2 is under it.

**Board changes**

- The left edge moved 4.5 mm out, with J1, J5, VDC1, H1 and H4. **Mounting holes are now 96.5 x 62 mm apart.**
- J1 and J5 `+` and `-` are now 1.15 mm text, to fit beside the holder.
- Net class `Power` also covers the new net `BAT+`.
- Checked: the netlist differs only by the above; ERC has no new warnings; DRC has 0 unconnected, 0 parity
  differences, 0 copper errors and 22 silkscreen warnings. Not tested on hardware.

## USB-C charger module, CHG1 (2026-12-29)

A second way to charge: an IP2326 2S/3S module ([listing](https://a.aliexpress.com/_bRKGEx9A),
[chip datasheet](https://done.land/assets/files/ip2326_datasheet.pdf)) hung under the board, parts facing down,
USB out of the top wall.

| Module pad | Goes to |
|---|---|
| `B+` (2 holes) | PS_ON, the board side of the fuse: pulling the blade also disconnects the module |
| `B-` (2 holes) | NCH0, J5 pin 1 (battery minus). **Not board ground** |
| `BM` | nothing (2S balancing would need a third wire from the pack; never for 3S) |
| input `+` and `-` | nothing |

**Using it**

- **Do not plug the module's USB and J4 into the same computer while DC power is in.** The module's USB shell is at
  battery minus and J4's is at ground: joining them bypasses the sense resistors and the XL4001 loses its current
  limit. A metal case touching both shells does the same.
- Charge with `PWR` off, or the module may not detect a full battery (ends at about 200 mA).
- Take the CELLS1 shunt off, or both chargers work in parallel (up to about 2.6 A).
- The module defaults to 2S. 3S needs a solder bridge on it; match the pack.
- It asks the USB supply for up to 7 V (2S) or 9 V (3S) by QC, else takes 5 V.
- Unplugged, the chip drains about 1.5 uA from the pack (datasheet; the module itself was not measured).

**Building it**

- **Measure the module before ordering.** The footprint (`lib/module.pretty`) is estimated from photos: 18 x 31.7 mm,
  battery holes 30.2 mm from the USB edge at -7.4, -2.54, 0, +2.54 and +7.4 mm.
- 2.5 mm header spacer between board and module, then about 12 mm standoffs under the board (estimated).
- The module's back has bare `B-` copper. Tape it: the spare holes of C2 (+5V, GND) and C7 (GND) are above it.
- Fit SMD capacitors at C2 and C7, so no leads poke into the module.
- Solder the battery pins before fitting the modem, which covers them.

Checked: the netlist differs only by CHG1 on NCH0 and PS_ON; ERC has no new warnings; DRC has 0 unconnected, 0 parity
differences, 0 copper errors and the same 22 silkscreen warnings. 7 ground stitching vias were removed and L1's
reference moved. Not tested on hardware.

Also considered for a 45 W USB-C PSU: a USB-C PD trigger set to 15 V, wired to J1. It uses the onboard charger and
powers the board. Enough for 2S; thin for 3S (estimated).

## Power routing

- DRC: 0 unconnected, 0 parity differences, 0 copper errors. 52 silkscreen warnings were left (22 after the labels).
- Power tracks are 1.0 mm on the front (D1 anode 1.8 mm), with 0.6/0.3 mm vias into the planes.
- VCC, PS_ON and +5V planes are reshaped around the new charger position; each is one piece.
  L1's output reaches the +5V plane through 4 vias beside it.
- Vias after routing (more were added later, see Thermal vias): D1 cathode 5, U5 VIN 6 (plus C20's lead), L3 output 4, D2 3 + 3, L1 output 4, sense resistors 6.
- Thin links (feedback, CELLS1, enables, voltage sense): Kelvin closed them all on a copy. Its copper had square
  corners and vias close to pads, so the final tracks were redrawn to the `AGENTS.md` rules.
- CELLS1 wires and C18's sense wire run on the bottom layer.
- 8 ground stitching vias were removed where the new copper passes.
- Kelvin's copper check: every power path drops 25 mV or less (1.2 to 2 A assumed, fuse and diodes taken as ideal),
  and the busiest via carries 0.72 A. Its temperature figure is meaningless here and was ignored.
- To try on the bench: 5 V ripple (C2 and C3 sit about 18 mm from L1, joined through the plane) and feedback noise
  (the CELLS1 wires are about 30 mm long).

## 0. Charge voltage: CELLS1 header

JP2 is replaced by a 3-pin 2.54 header. The shunt selects the pack; without it the charger is off.

| Shunt | Bottom resistors | Output |
|---|---|---|
| none | none | about 1.2 V: off |
| pins 1-2 | R27 1.5k + R28 100R | 8.08 V (2S, 4.04 V per cell) |
| pins 2-3 | R26 1k | 12.19 V (3S, 4.06 V per cell; 19 V input) |

- R24 is 8.87k (C5121548). Every divider resistor and the shunt are in your stock; the header is 3 pins cut from C2337.
- The position is a manual choice: a 2S pack on the 3S side overcharges. Silk `2S OFF 3S`.
- The XL4001 has no charge termination, and nothing on the board cuts off a flat battery:
  the pack needs its own protection and balancing board.

## Applied to the schematic

- D1 (SS34): F1 to VCC. D2 (SS34): PS_ON to VCC.
- Removed Q2, Q3, Q4, D43, R2, R3, R17. V_REG is gone: U1 VIN is on VCC.
- Input capacitors: C7 + C21 at U1, C20 + C22 at U5 (220 uF 35 V + 100 nF 50 V, C49678).
- L1, L3: 47 uH 3.5 A, C7529419, footprint `L_Sunlord_MWSA1005S` (body and pads fit the 11.6 x 10.1 mm part).
- D3, D5: SS34.
- U3 `C2913202`, TF1 `C7529392`.
- JP2 removed; CELLS1 and R28 added; R27 is now 1.5k (C4310); R24 8.87k.
- Net class `Power` also covers the new net `Net-(D1-A)`.

Checked: the netlist differs only by the above; ERC has no new types; DRC has 0 unconnected and
25 cosmetic violations as before.
`check_schematic_legibility` is not available here; the drawing was checked by eye.

## Your three supplies

| | 12.6 V 1 A charger | 13.8 V brick | 19 V brick |
|---|---|---|---|
| VCC after F1 and D1 (about) | 12 V | 13.3 V | 18.5 V |
| Highest XL4001 output | 10.5 V | 11.8 V | 17 V |
| 2S (8.08 V) | yes | yes | yes |
| 3S (12.19 V) | no | no | yes |
| Sense resistors to fit (R19-R21) | 1 (0.62 A) | 2 (1.24 A) | 2 (1.24 A) |

- All voltage ratings hold at 19 V. Reversed 19 V plus a 2S pack is 27.4 V on D1 (40 V part).
- **DC jack C720557 has a 2.0 mm pin:** use a 5.5 x 2.1 (5521) plug. A 5525 plug sits loose.
- With all three sense resistors (1.86 A) the input draws about 2 A at 12-14 V, over what F1 holds warm (1.45 A at 60 °C).
- The 1 A charger: modem bursts can exceed it; it should sag and let the battery help through D2.
  Some lithium chargers give no output until they see a battery. Try it on the bench.

## Battery mode on 2S

VCC is the battery minus about 0.45 V. U1 wants 7 V in, so below about 7 V of battery the 5 V rail
sags (roughly 4.5 V at 6.5 V). 3.3 V stays in regulation. Estimated, not simulated.

## Back-feed, from round 2

- U5: fixed to within a diode drop. In battery mode SW sits about 0.4 V above VIN, still nominally over
  the datasheet limit; D2 takes the current.
- U1 on USB only: +5V still reaches VCC's unpowered side. A small diode from +5V to VCC fixes it. Open.

## Thermal vias

- **Correction:** the last audit said U5 still had 6 vias under its centre pad. It had none. They were loose board
  vias and stayed behind when layout B moved the charger. D6, C12, R1 and R23 lost ground vias the same way.
- U5 (XL4001) centre pad: 12 vias of 0.3 mm. The datasheet says the pad is GND.
- D1: copper pour on both pads, 7 more VCC vias. D2: copper pour on both pads, 3 VCC and 4 PS_ON vias.
  These pads now connect solid to the copper, so they need more iron heat.
- D6, C12, R1, D3: 7 ground vias. R23 has no room for one and connects through the top ground pour.
- 71 stitching vias on the 2.5 mm grid around the charger and in the 12 mm strip.
- DRC: 0 unconnected, 0 parity differences, 0 copper errors, 52 silkscreen warnings.
- **Soldering U5:** the centre pad needs hot air or a hot plate. An iron cannot reach it.

Heat, estimated and not measured:

| Part | Loss | Estimate at 60 °C ambient | Limit |
|---|---|---|---|
| U5, two sense resistors (1.24 A) | about 1.2 W | about 110 °C junction, assuming 40 °C/W with the vias | 125 °C |
| D1 | 0.7 to 1 W | about 100 to 115 °C junction | check the SS34 sheet |

- The XL4001 sheet gives 60 °C/W in free air with no heatsink, which would put U5 near 130 °C. Measure it at full
  charge current before trusting the board at 60 °C. Do not fit the third sense resistor.
- U1 (XL1509, under the modem) and U2 (AP2112K) have no centre pad and were not calculated. Measure both on the bench.

## Labels

Only silkscreen changed. Each pin word was checked against its pin's net.

| Item | Silk |
|---|---|
| J1 | `+` and `-` beside the pins, `IN 12-19V` above F3 |
| VDC1 | `DC 12-19V`, `CTR+ 2.1mm` |
| J5 | `-` and `+` (**reverse of J1**), `BAT` |
| PWR1 | `PWR`, `CAP=ON` |
| F2, F3 | `FIT ONE` |
| J4, J6, TF1 | `USB`, `MODEM`, `SD` |
| J7 | `LED`, then `5V DIN G` over the screws |
| TOUCH1 | `TOUCH`, `3V3 SIG G` |
| GNSS1 | `GNSS`, then `5V TX RX SDA SCL G` beside the pins |
| PORT1 | list: `SERIAL`, `3V3 TX RX G` (TX = ESP32 transmits) |
| PORT2 | list: `I2C`, `5V SDA SCL G` |
| PORT3 | list: `IMU`, `5V INT SDA SCL G` |
| PORT4 | one line: `BARO 5V INT SDA SCL G`, pin 1 first |
| BT1, BT2 | `RESET`, `BOOT` |
| CELLS1 | `CELLS`, `2S` and `3S` beside the two shunt positions, `NO CAP=OFF` |
| D4, D7 | `STATUS`, `OUT` |

- The connectors' `Jn` names are hidden; the labels replace them. No reference was renamed.
- No room for these part names, so they are hidden on silk: R23, C22, U5, C14, D2, L3, R6, C17 and H1.
  They stay on the F.Fab layer.
- DRC: 0 unconnected, 0 parity differences, 0 copper errors. 22 silkscreen warnings are left: 21 are library
  outlines of edge parts at the board edge, 1 is U5's pin 1 dot touching D2's outline.

## Still open

- J5 has no reverse-polarity protection; J1 and J5 have opposite polarity.
- PORT1-4: part and footprint disagree (tabs ±4.5 vs ±4.125 mm). Which cables do you have?
- Modem: TX/RX direction, whether `PWR` must be pulsed, 5 V input and UART level.
- GNSS1 pin order came from the shop listing: compare with the module.
- PORT2-4 give 5 V with 3.3 V signals and no I2C pull-ups.
- The modem module covers the 5 V regulator and sits on one 7-pin row. Use a socket and add support.
- J6 has 0.8 mm holes; a 0.64 mm square pin (0.9 mm across the corners) will not go through. Check your header.
- CHG1: measure the module; its footprint is estimated.
- No surge protection on the input.
- No current or voltage sensing to the ESP32.
- D4 runs on 5 V with 3.3 V data (marginal).

## Stock for March

- Out of stock in the sheet: SS34 (now 5 per board), 2 A polyfuse (2 per board if F2 is fitted), AP2112K, USBLC6, 5.08 2-pin terminal.
- 47 uH C7529419: 10 pcs, enough for 5 boards.
- In stock: mini blade holder 10 pcs (AE-0202), 100k 0805 200 pcs (AE-0216).
- Not in the sheet: XL1509, ESP32-S3 module.

## Not checked

Thermals on hardware, the two-diode feed in simulation, real XL4001 back-feed behaviour,
the new footprint on the physical inductor.
