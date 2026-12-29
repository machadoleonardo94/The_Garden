# AGENTS.md

Rules for KiCad projects: parts, schematic and PCB.

## Parts

- Symbols, footprints and 3D models come from the KiCad libraries. Never draw a symbol or footprint by hand.
- Only when KiCad has no footprint that fits the part (a land pattern from another maker does not fit), import it from JLC/EasyEDA: `uvx easyeda2kicad --full --lcsc_id=<C...> --output <absolute path>/lib/jlc --project-relative`.
- Check a KiCad footprint against the design rules before using it: some variants grow the corner pads (`LayoutBorder`), and fine-pitch LGA footprints can leave less copper gap than the fab allows.
- Every part has an `LCSC` field and a local datasheet, `${KIPRJMOD}/../datasheet/<MPN>_datasheet.pdf`. A series datasheet is copied once per MPN.
- Check that JLC can assemble the LCSC part (it is in their catalogue, with stock). A part only LCSC lists may not be available.
- Ports of the same kind use the same connector family. Check the contact rating against the current the port carries.
- Ports of one family also share the entry direction (top or side). Check it on the datasheet drawing and the 3D model: LCSC descriptions can be wrong.
- Cost: with JLCPCB Standard PCBA every unique LCSC number is a feeder-loading fee, and one SMD part on the bottom pays for a second setup and stencil.
  Before adding a value or a package, reuse one already in the BOM. If the project has a cost skill, run it for the estimate.
- Solder jumpers keep the solder-jumper symbol on an 0805 footprint (`Resistor_SMD:R_0805_2012Metric`). They have no `LCSC` field and are bridged by hand.
- Close KiCad before editing any project file. KiCad writes its in-memory copy over the files on save and on close.
  Check for `~*.lck` in the project directory right before every write, and stop if the `.kicad_pcb` or `.kicad_sch` lock is there. Never chain the write after the check with `;`.
  Only the project manager open (only the `.kicad_pro` lock) is safe for the board, schematic and rule files.
  Git commits can still be built from saved file states with `git hash-object` and `git update-index`, without writing the working tree.

# Schematic

## Capacitors sit on the pin they decouple

- Every decoupling cap is wired to its IC pin. Never give a cap its own power label floating somewhere else in the block.
- The net label stays on the IC pin, and the wire continues from the pin to the cap.
- Draw caps vertical, supply on top (pin 1), GND at the bottom. No horizontal caps.
- GND is a `power:GND` symbol 1.27 mm under the cap, on a short wire. Do not use a `GND` net label for cap returns.

## GND on passives

Every capacitor and resistor pin that goes to ground uses the `power:GND` symbol, 1.27 mm from the pin on a short wire, arrow pointing away from the part. Never a `GND` net label.
Pull-downs (USB CC resistors, feedback dividers) follow the same rule as decoupling caps.
`GND` labels are only for IC and connector pins in dense rows, where a symbol would not fit.

## Routing by side of the IC

The wire leaves the pin straight out, then turns 90° once toward the cap. The cap hangs off the end of the run.

**Left and right pins**: horizontal run at the pin's height, then a 1.27 mm drop into the cap below it.
On one side the runs nest: the pin higher up gets the cap farther out, so no run ever passes over a cap.

```
pin A  ───────────────┐          pin D  ─────────────────┐
pin B  ──────────┐    │          pin E  ──────────┐      │
pin C  ─────┐    │    │                           ┃      ┃
            ┃    ┃    ┃                          GND    GND
           GND  GND  GND
```

Caps decoupling neighbouring pins share a row: same Y for the whole group.

**Top pins**: run up from the pin, then sideways out past the corner of the IC. Each pin turns at its own height, 2.54 mm apart. The pin closest to the corner takes the lowest run and the nearest cap. All caps hang down in one row at the same Y, 12.7 mm apart.

**Bottom pins**: cap straight under the pin, no bend. All bottom caps in one row at the same Y.

## Filters and series parts

An R+C filter is one vertical column on the run: supply label on top, R, junction on the run, C, GND.

## Fields

- Reference and value stacked beside the cap body, 1.27 mm above and below its center, about 2.54 mm off to the side.
- Put them on the side away from the runs and the next cap. Never on the body, a wire or another label.

## The rest of the block

- Mark every unused IC pin with a no-connect flag.
- Group the block's PWR_FLAGs in one corner of the block, each with its net label.
  Every net that feeds a power input pin needs one, including nets that gain a `power_in` pin later.
- Connectors use the KiCad symbols with a mounting pin (`Connector_Generic_MountingPin:Conn_01xNN_MountingPin`, `Connector:Micro_SD_Card`). The `MP` or `SH` pin goes to GND. Do not add numbered pins for the tabs.
- A connector, switch or LED takes the name of what it does (USB, CAN, SERIAL, BOOT), not `Jn`, `SWn` or `Dn`.
  A rename also renames the `unconnected-(REF-…)` nets on the board and the references in the `.kicad_dru`, or parity and the rules break.
- The `Footprint` field of every symbol matches the footprint on the board, or the parity check fails.
- Labels, fields and pins stay inside their block rectangle. A label that crosses the edge means the part moves up, together with its wires and labels.
- If the block gets crowded, move the neighbouring blocks away instead of cramming.
- The block is a dashed rectangle with a bold title in its top-left corner.
- Block rectangles never overlap or touch: keep at least 2.54 mm between any two blocks. A new block goes in free space; if there is none, move whole blocks (rectangle, title and contents together) to make room.

## Checks

Run these after every change. A layout change must not change the netlist.

- `check_schematic_legibility` must return 0 problems.
  It does not look at block rectangles, so also check that no two top-level `(rectangle ...)` come closer than 2.54 mm (skip the ones inside `lib_symbols`, those are symbol bodies).
- Export the netlist with `kicad-cli sch export netlist`, then compare the nets as sets of `(ref, pin)` with the version from before the change.
  Nodes are multi-line, so match `\(node\s+\(ref "…"\)\s+\(pin "…"\)`.
- Run `kicad-cli sch erc` and make sure no new violation types show up.
  Run it from the project directory: a copy elsewhere misses the project libraries and reports `lib_symbol_issues`.
  JLC symbols mark their pins `unspecified`, so a KiCad symbol with an input pin on the same net reports `pin_not_driven`. Exclude it in eeschema with a comment.

# PCB

## Stackup and zones

- Outer layers carry a GND pour over the whole board.
- Power goes on an inner plane layer, split into zones by net. A signal inner layer gets a GND fill around its tracks, so the inner layers stay balanced.
- A via that feeds a plane must land inside the zone of its own net. A drop in another net's zone connects to nothing.
- Never put a via in the gap between two plane zones or on a zone border: keep its edge 0.2 mm or more inside one zone.
- Zone outlines follow the same geometry as tracks: edges at 0°, 45° or 90°, and one gap between neighbouring zones.
  A step between two zones runs at 45°, both outlines offset half the gap from one centre line. A square step opens the gap at its corner.

## Routing

- Route by hand, track by track. Never use an autorouter.
- Every segment runs at 0°, 45° or 90°. When two points are off the 45° grid, join them with a straight run plus a 45° run.
- Every corner is cut at 45°, 0.5 mm back along each leg. No 90° turn anywhere, not even on a via or a junction:
  a branch joins another track at 45°, and a track that only touches a pad on its way enters or leaves it on a 45° diagonal.
  The one exception is a chain turning at the centre of a pad of its net: each leg lines up pad centres, and the corner sits inside the copper.
  A 90° turn or a branch there is fine.
- Use the fewest bends: a track takes the path with the least total turning. No jog that a straight run or one 45° bend can replace.
- Two 45° bends with a short run between them become one diagonal.
- A pad centre off the 45° grid (QFN, LGA and TSSOP pads at odd pitches) is not a point to aim at: start or end the track on the grid inside the pad. The few µm to the centre make a jog.
- A track over a via runs through its centre: it ends at the centre or passes straight across it.
  On a run with a cut corner, the via sits on the straight part, at least its radius plus half the track width from where the cut starts.
- A track that passes a pad of its own net runs through that pad. Do not branch a separate stub to it.
  Through means the centre line crosses the pad, through its centre where the path allows. A track that cuts across a corner, or only touches the pad with its edge, leaves the pad hanging off the side of the path.
  A run that skims along a pad's edge while the pad gets its own short stub off it is the same fault: move the run onto the pad's centre line and drop the stub.
- A track that ends at a pad ends inside it, near its centre. A track that stops on the pad's edge only overlaps it by half its width.
  Inside is not enough on a long pad: a track that drops onto its side near one end leaves the centre fed through the pad copper.
  Bring the track to the centre: run on along the pad's axis, or come in on a line through the centre.
  A branch to such a pad leaves from the pad's centre and takes the shortest line to its run (square to it, with the T cut into a Y).
- A decoupling cap sits on the path from where the supply comes in to the pin it decouples: via → cap pad → pin.
  When the three are not in a row, route through the centre of the cap pad anyway, even if it costs a few 45° bends.
- Pads of one net in a row share one straight track, at a coordinate that lies inside all of them, with their via on the same line
  (an inductor and its output cap, a cap → via → cap, a pin → its decoupling cap → via). Do not leave a pad from its corner on a diagonal.
  Neighbouring pins of one part on the same net count too: join them centre to centre, then feed the pair from one of them,
  not with a Y from a junction outside the pins.
- A pull-up or a load cap chains through the pad at the end of its line: the track runs on from that pad's centre into the cap or resistor pad.
  When the two pads share a row, the join is one straight track. Branch off the line before the pad only when the chain is blocked or longer,
  and then as close to the pad as clearance allows.
  A Y where both branches leave 45° off the incoming run is fine: the 90° between the two branches is not a turn.
- A T, a track that ends square on the middle of another track of its net, is a 90° corner too.
  When the branch can't come in on a 45° line, keep the route and cut both inside corners of the T:
  the branch stops one short leg (about 0.75 × the track width) before the run and splits into two 45° legs that land on the run on both sides.
  Split the run where each leg lands, or KiCad reports the leg end as dangling.
  Leave no stub of the old branch inside the triangle, and give both legs the same length.
- A via that feeds several nearby pads chains through them, pad to pad, instead of sending one track per pad out of the via: the total length is shorter.
- No acute turns (a diagonal doubling back): their cut can't be at 45°. Reshape the path into two 45° bends instead.
- No acute angle between two tracks of a net where they meet either: a branch 45° off a run leaves a narrow wedge,
  a notch the pour can't fill and a thin joint. Leave from a point where the arms end up 90° or more apart, or close the wedge
  with a short track from one arm to the other, so the corner is solid copper.
- The same holds for the whole path from source to end, through pads and vias: on one layer it never turns back more than 90° at a pad. Changing layer through a via is free to go any direction.
  A via that brings the net in from another layer is a source: its branches to two pins may leave at any angle.
  A via feeding a cap pad goes on the far side of the pad, straight out from it, not back toward the pin the track came from.
  A short jog between the pad and its via can hide inside the pad: the via itself must sit in line with the pad centre.
  If an inner-layer track takes the in-line spot, move that track (shift its bend) before accepting a jog.
- Lines of a bus bend concentric, so they stay evenly spaced through the bend: on a 90° bend the outer line takes a longer cut,
  0.5 mm + n × gap × (2 − √2) for n lines inside it (0.91 mm for the outer line of a pair 0.7 mm apart).
- Signals of one family or one connector (a serial pair, an I2C pair, an SD bus) walk together: side by side, jogging and turning at the same place, one following the other.
  Staggered jogs look messy and fence in a strip of GND between them that the pour drops.
  Keep one gap along the whole shared run, and fan out of a pin row at the pin pitch.
  A group that can't run side by side without fencing in a GND pocket no via can reach splits up there: the pocket rule wins.
- Lines that mirror each other in a fan or a bus take the same shape on both sides.
- A power path keeps one width from source to load, set by its narrowest forced point (a gap between pads, a connector's contact rating).
  A wider piece in the middle carries nothing extra. Neck down only on the last stretch into a pad narrower than the track.
- Size a power layer change to the net's current limit (a 0.6/0.3 mm via carries about 1.5 to 2 A), with vias in parallel when one isn't enough.
  Put them in a row on the track's centre line, so the track runs straight through them without jogs.
- Give power and high-voltage nets their own netclasses with a larger clearance than signals, and keep copper 0.2 mm or more from the board edge.
- Vias inside a QFN pin ring: measure from the pad's inner edge, not its centre, and keep 0.5 mm off a neighbouring drop. A footprint with longer pads pulls the inner edge in and pushes the vias into the pins.
- A GND pad hemmed in by other nets (LGA sensor pads between supply pads) gets a starved thermal: tie it with a short track to the nearest decoupling cap return, or give it a via clear of the neighbouring pads.
  When its thermal needs two spokes that meet at 90° on the pad, keep them: the DRC wins over the corner rule. Say so when listing the corners left.
- Vias are 0.45/0.2 mm or bigger: smaller ones cost a fab surcharge. Never put a via in an SMD pad, except the thermal vias of an exposed pad.
  Where a 0.45 mm via does not fit, feed the pad on the same layer from a neighbouring pad of its net.
- A through via must clear every layer: check the parts on the other side and the inner-layer tracks under it, with their netclass clearance.
- Before moving a via, check its new spot on every layer. The tracks that run between a cap and its IC often fill the obvious place.

## Keeping the pour whole

- If moving tracks keeps a pour from being cut, or widens a narrow neck in it, without adding bends, move them.
  Push a group of tracks as far as its clearances allow toward the side where the pour has room, so the pour between the tracks and the parts stays wide and connected.
- Keep a via off a narrow neck of a GND pour, such as the strip between a via and parallel tracks: the pour pinches there or splits.
  When the via can't move far enough, move the small part that blocks it.
- A track cuts every pour layer it runs on, and the pour closes round again at its end. A via that ends a track on a poured layer
  needs room on the far side for that: when it sits close to another net's copper (a power track, another via), the pour on the two sides
  of the track only meets far away. Slide the via back along the track it continues on, away from that copper, so the pour wraps round it.
  Keep it in line with the pad or track it feeds: no jog for the move.
- KiCad deletes a pour island that touches no ground, without a warning, so a pocket fenced in by tracks just stays empty.
  After every reroute, refill a copy with island removal off and give every GND pocket where a via fits a via to the other GND layers, whatever its size.
  A small pocket at the corner of an IC is still ground next to its pins: fill it.
  If no via fits, move the tracks around it. Only a sliver between two close tracks may stay empty.
  A track that passes another net's via closer than the pour can follow (two clearances and its minimum width) fences the pocket off:
  shift its bend so it clears the via by that much, and the main pour flows in.

## Connectors on the board edge

- The nearest pad of an edge connector, signal pad or mounting tab, sits 1.5 mm from the board edge.
- Connectors of the same family next to each other keep 1.5 mm between their courtyards.
- Line them up: signal pins of one column on the same X, tabs facing the board edge on both sides of the board. Connectors stacked along one edge share X, rotation and pin 1 side.
- An array connector sits centred on its edge, with the part that drives it centred above it.
- Small parts that sit in a connector's column move out of it. Do not squeeze a part between two connectors.
- No courtyard overlaps between connectors and other parts. Keep parts out of the screw head area around the mounting holes.
- If a connector can't fit, ask before moving a large block or taking a part off centre.

## Swapping a footprint

- Place the new footprint so its pads land on the old ones: pick the rotation that matches pad numbers, then line up the pad centroids. Check the worst pad offset.
- The new pads keep their nets by number, and mounting or shield pads (`MP`, `SH`) take GND.
- KiCad courtyards follow IPC and are larger than the EasyEDA ones: expect the neighbouring passives to move by up to 0.6 mm, then reroute what touched them.
- The footprint keeps the part's fields (`LCSC`, `MPN`, `Datasheet`), and they match the schematic.
- A bigger package grows from the old centre and can run into its neighbours or its own via. Move the part so pin 1 stays on the track that feeds it, then rerun the checks.

## Design rules

- A comment in the `.kicad_dru` sits on its own line. kicad-cli silently ignores a file with a comment after a rule.
- An exception is a rule with a narrow condition, a reason in a comment above it and, to silence a check, `(severity ignore)`.
- Silk against the board edge is driven by `silk_clearance` with `B.Layer == 'Edge.Cuts'`, not by `edge_clearance`.

## Silkscreen

- Connector names show on the silk beside their connector, centred on it, 1.15 mm tall. Where a name does not fit, narrow the font (0.85 mm wide still passes the rules) before hiding it.
- A name that needs markup (a superscript, as in `I^{2}C`) is a board text: a reference can't hold markup, so that reference stays hidden.
- Hide a name where the connector explains itself. On a multi-row header, one letter beside a row can mark the row that matters.
- Silk on the board edge is fine for edge connectors.
- Keep the library silkscreen as it comes. After moving or swapping a part, place its reference again where it touches no pad or other silk.

## Checks

Run these after every PCB change.

- `kicad-cli pcb drc --schematic-parity --severity-all --refill-zones`: 0 copper problems (clearance, shorts, hole clearance, dangling tracks or vias, copper to edge), 0 unconnected, 0 parity problems.
  Read the warnings too (courtyards, starved thermals, footprint library mismatches, silk) and fix them. List any left over and say why.
- No track segment off 45°, and no 90° or acute corner anywhere, pads, vias and junctions included.
  Check for Ts too: a track end that lands on the middle of another track never shows up as a corner between two track ends.
- Every pad a track passes on its own net is crossed by the track's centre line, not clipped at a corner, not skimmed along an edge and fed by a stub. Every track that ends at a pad ends inside it.
  A pad joined only by the edge of a track counts as connected for the DRC, so only a geometric check catches it: measure how far each passing track's centre line runs from the pad centre.
- For every track that stops in a pad, measure how far its line passes from the pad centre and how far its end stops from it.
  A line that misses the centre together with an end far from it is a track dropped onto the side of the pad: bring it to the centre.
- For every branch that leaves a run to feed a pad, compare its length with the distance from the nearest other pad of the net on that layer, pins of the same part included. When that pad is closer, chain from it, unless copper of another net blocks the way.
  When the chain needs its via moved and the new spot makes other bends or skims a pad, keep the branch and say why.
- Measure every via that a straight run passes through against the bends on both sides: radius plus half the track width or more to where each corner cut starts.
- No via in or on the edge of the gap between plane zones, and no track that crosses a via off its centre.
- Compare the bends per net (count and total turning) with the version before: a change must not add bends it does not need.
- List the track pieces shorter than 0.4 mm between two bends. Only a single 45° offset from a pin to a via that can't sit in line with it may stay.
  A jog between a cap or resistor pad and its via is never forced until the in-line spot was checked on every layer and the inner tracks that block it were tried.
- No path turning back on one layer at a pad, and no line of a group changing its gap to its neighbour outside a bend.
- At every junction, sort the arms by angle: two arms less than 90° apart need a track closing the wedge between them.
- No new courtyard overlaps.
- No GND pocket left empty as a removed island where a via fits. Search each pocket for a legal via spot (clearances on every layer, outside plane gaps), not by its area.
- At every via that ends a track on a poured layer, cut the filled pour round the via: two pieces reaching its edge mean the pour does not wrap it.
  Name the copper that closes the gap, and move the via where it has room. Vias of a pair or bus that end side by side can't open: leave them.
- When a part is swapped, compare the netlist as described in the schematic checks: only the nets of that part may change.
