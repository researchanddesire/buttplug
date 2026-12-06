# Project status

The next build is an **unpowered compact device trial**. An earlier inert
appearance mockup printed. The compact PCB and complete device assembly still
need physical commissioning.

**Direction (Nov 30, cable chosen Dec 6):** the device charges and updates over
an off-the-shelf 4-wire MagSafe-style magnetic cable, ATTEND US-4P4P-2148002
(USB-A, Digi-Key stock), at about 2,000 devices a year. Its matched receptacle,
ATTEND 303C-C4115-30-04, is set flush with the silicone; magnets of opposite
pole key it so the cable only attaches the right way round. One shine-through
RGB LED shows status. The dock is deferred.

## Device

| Area | Where it is | What is next |
| --- | --- | --- |
| Mechanical CAD | Saved assembly and nominal hard-part checks | Trial cap threading, lead routing and rear-nut access with inert parts |
| Metal parts | [Drawings](drawings.md) ready; alloy and tolerances not agreed | Machinist review and quote |
| Board | 52 × 20 mm. Dec 6: CT1–CT4 are SMT spring contacts for the receptacle carrier; U6 at the board edge with its antenna inside the keepout; DRC and parity clean apart from five library-footprint warnings (C93, C94, U93, R92, R93) | Generate fabrication outputs into `mfg/` |
| Contact carrier | `boards/compass-contact-carrier/`, 11.95 × 4.4 mm, DRC clean, keyed so the receptacle fits one way | Order with the board; buy receptacles and cables (Digi-Key) |
| Battery | Spec and RFQ written (BC-PACK-EVT1-002) | Find a supplier and get samples |
| Seals | O-ring, skin bond, button domes and the flush receptacle designed | Trial the receptacle bond, potting and mould shut-off; develop the casting |
| Assembly | [Illustrated trial sequence](assembly-guide.md) | Verify the access and assembly dependencies on the first inert build |
| Firmware | `evt1-one-board` profile written; not yet run on hardware | Read the battery thermistor the new way |

### Open questions

- **Antenna.** U6 uses the refreshed library footprint and sits at X 85.0,
  flush with the board's left edge, with its antenna inside the 74–79.4 ×
  93.4–106.6 mm keepout; DRC finds no copper, vias or pour in it. Check the
  radio range on hardware.
- **Charging receptacle.** Flush in the skin and bonded to the cover; the
  mould shut-off, the receptacle's own pin seal and silicone adhesion to its
  housing need trials ([seal 6](seals.md#6-charging-receptacle)). Its magnets
  are exposed nickel-plated NdFeB: review nickel release for skin contact.
- **Cable plug.** The catalog cable ends in USB-A. For USB-C-only computers use
  an adapter, or ask ATTEND for the same head on a USB-C plug with a 5.1 kΩ Rd
  and no PD trigger.
- **Compass offset.** The receptacle's two magnets put a fixed field of about
  113 µT (dipole estimate, about twice Earth's) on the magnetometer. Calibration
  removes it, but it drifts about 2.7 µT over 20 K, roughly 3° of heading unless
  compensated with temperature. Measure it on the finished device.
- **Figures.** The dock-face, cover, PCB, seal and assembly images still show
  the old contact targets; regenerate them with `tools/figures/` from the
  current CAD.
- **Reversed cable.** The cable only stays on the right way round because its
  magnets repel when reversed; nothing mechanical stops a head held on
  backwards, which would put cable VBUS on the device's GND pad. Bench-test a
  forced reversed touch with a current-limited supply before release.
- **Battery connector rating.** JST SH contacts are rated 1 A; the battery spec
  asks for 1.5 A continuous. Measure the real current first.
- **Wire bends.** The CAD routes bend the motor and sensor wires at 1.5 mm
  radius; the harness spec asks for at least 4 mm and 2 mm.
- **Assembly order.** Trial the rear nut while the flange is empty, then check
  that the module and leads can feed through and the cap can turn. See
  [steps 1 and 5](assembly-guide.md#device-assembly).
- **Battery temperature firmware.** The firmware still reads the battery
  thermistor as the earlier pulsed divider; the new board shares it with the
  charger's TS pin and needs a different conversion.

## Charging dock

Deferred since Nov 30. Its boards, CAD and firmware were removed from the
working tree on Dec 6 and are in Git history (before that cleanup commit).

## After the first build

- Calibrate the tip and battery temperatures and the compass on the finished
  device.
- Measure how the motor, the steel and the dock magnets affect the compass.
- Run an endurance test of the motor and the buttons.
- Test sealing, cleaning and the materials for body contact.

Record physical results in the Compass review document in the R+D project
Drive folder, with the Git commit and the CAD or board revision used.
