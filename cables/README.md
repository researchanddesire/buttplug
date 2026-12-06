# One-board device harnesses

WireViz sources for the compact 52 × 20 mm device board in
`boards/compass-one-board/`. The `.yml` files are the source; edit them by hand
and check every off-board pin against the board's schematic. They were first
generated from the netlist by `build_harnesses.py`, which was retired in the
Dec 6 cleanup (it is in Git history).

| Source | Interface | Conductors | Stock |
| --- | --- | --- | --- |
| `pack-one-board.yml` | Pack's factory JST SH 3P plug into the J2 SM03B header | 3 factory leads (red P+, black P−, white/yellow NTC) | none bought; nominal paths about 66 mm |
| `motor-one-board.yml` | J3 (SH2 side entry) to the NFP-E1015 motor | 2 × 28 AWG pigtails to the OEM leads | 120 mm blanks; nominal paths about 95 mm |
| `tip-one-board.yml` | J5 (SH2 side entry, like J3) to the TDK B57540G1103F000 bead | 2 × 32 AWG pigtails to the OEM leads | 160 mm blanks; nominal paths about 131 mm |
| `service-one-board.yml` | J4 (SH6 side entry) to the bench programming fixture | 6 × 28 AWG, bench only | 150 mm blanks; no installed route |

Nominal paths are centreline lengths from the mechanical internals model
(`one-board/mech/internals-fit.json`, bound by hash in `logical-source.json`).
Blanks are the path plus 20 mm, rounded up to 10 mm; they are starting stock,
not finished cut lengths. The service harness is a bench cable and is not part
of the product.

## Pack

The pack is a 3-wire protected 1S LiPo with its own NTC (502030 class,
chosen 2026-11-18), bought with its leads already crimped into a JST SH
1.0 mm 3-pin plug (SHR-03V-S). Since 2026-11-19 the board has a matching
JST SM03B-SRSS-TB side-entry header as J2 on B.Cu, beside J3 on the top
edge. It is assembled by the fab, so nobody solders the battery: plug it in
after the cap is threaded. Pin 1 is PACK_P (red), 2 GND (black) and 3
PACK_NTC (white or yellow). There is no polarity standard for 3-pin battery
plugs, so order that pinout and check it with a meter before the first mate.
The pack leads use the lower neck bore. The modeled route is about 66 mm.
The pack and factory plug are a human-owned BOM/RFQ line.
See [BC-PACK-EVT1-002](../boards/compass-one-board/PACK-RFQ.md) for the requested
length and ratings. Measure the battery current before ordering to reconcile
the 1 A SH rating with the 1.5 A continuous load request.

## Motor, tip and service

Use Accu-Glass 100690 stranded 28 AWG for the motor and service pigtails and
113094 stranded 32 AWG for the tip. Maximum insulated OD is 0.60 / 0.55 mm and
centreline bend radius at least 4 / 2 mm. Both are amber wire: number every
end and verify continuity rather than reading colour as function. SH sockets
are SHR-02V-S and SHR-06V-S (no B-suffix protrusions) with SSH-003T-P0.2-H
contacts and controlled JST-compatible tooling. Crimp the pigtail first, then
solder it to the OEM motor or thermistor lead with an individually insulated
lap; do not ordinary-crimp the thermistor's leads and do not pre-tin strands
before crimping. MOTOR_N is a bridge output, not system ground. The service
harness supplies no VBUS; the board is powered from its pack or the dock
contacts while flashing.

## Rendering

From the repository root, with WireViz 0.4.1 and Graphviz:

```sh
for f in cables/*-one-board.yml; do wireviz -f pst -o mfg/cables "$f"; done
```

That writes each harness's SVG, PNG and child BOM TSV to `mfg/cables/`. No
physical harness, crimp, current or fit result is claimed; the human-owned
`hardware/bom.csv` is unchanged.
