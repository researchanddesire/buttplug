# Compass contact carrier

An 11.95 × 4.4 × 0.8 mm two-layer board (ENIG) that carries the device's magnetic
charging receptacle, ATTEND 303C-C4115-30-04, behind the rear cover. The receptacle's
face sits flush with the silicone dock face; the four spring contacts CT1 to CT4 on the
main board press on the gold pads on this board's back when the main board is screwed
to the cover. It mates the off-the-shelf cable ATTEND US-4P4P-2148002 (USB-A, 760 mm).

| Pad (back, +X order) | Net | Spring on the main board | Receptacle pin |
| --- | --- | --- | --- |
| 1st | GND | CT1 | 4 |
| 2nd | D− (`USB_DM_CONTACT`) | CT2 | 2 (crosses over through the via) |
| 3rd | D+ (`USB_DP_CONTACT`) | CT3 | 3 |
| 4th, next to the "1" mark | VBUS (`DOCK_5V`) | CT4 | 1 |

- **Hand solder only.** The receptacle's N48 magnets must never go through reflow; solder
  the four tails from the back, briefly, and keep solder off the gold pads.
- **Keyed.** The receptacle's locating peg hangs past the carrier's end beside the "1"
  mark. Turned 180°, the peg lands on the board and the receptacle cannot seat.
- **Geometry.** Positions, heights and the spring working height (0.95 mm nominal; the
  springs are rated 0.7 to 1.5 mm) are in [`mech/magnetic-interface.json`](../../mech/magnetic-interface.json).
  The receptacle's 3D model is ATTEND's own, re-oriented into the footprint frame
  (`3dmodels/ATTEND_303C-C4115-30-04_on_carrier.step`); the original is in
  [`mech/vendor/attend/`](../../mech/vendor/attend/README.md).
- Ordered bare (`compass-contact-carrier.fab.json`); the receptacle is bought separately
  (Digi-Key 4827-303C-C4115-30-04-ND, 12-week lead time).
