# Seals

The device has to keep water and body fluids out of the battery and the
electronics, and it has to be easy to clean. The design uses two barriers:

- **Steel and one O-ring** for the bulb. The only joint in the metal shell is
  where the nose cap meets the body. An O-ring forms the proposed face seal.
- **One continuous silicone skin** for everything else. It is cast over the
  closed flange and bonded to the steel neck, so the plastic flange, its screws
  and the neck-to-flange joint all sit inside it.

[![Section through the device showing the seals](assets/seals/seal-map.png)](assets/seals/seal-map.png)

*Section through the axis. Numbers match the list below.*

| # | Seal | How it works | Status |
| --- | --- | --- | --- |
| 1 | Nose O-ring | 32 × 1 mm O-ring in a face groove, squeezed 22 % when the cap's shoulder meets the body | Designed; ring grade and leak test open |
| 2 | Skin-to-neck bond | Silicone bonds to the Ø19.5 mm land and the Ø15 mm neck, covering the joint between the steel and the flange | Designed; primer and bond process open |
| 3 | Continuous skin | Cast in one shot over the closed flange; no parting line through the shell | Designed; casting tool not yet made |
| 4 | Button domes | The plungers stay under 0.9 mm of silicone; nothing of the button opens to the outside | Designed |
| 5 | Blind sensor hole | The tip sensor sits in a hole drilled from inside the cap, so there is no hole through the metal | Designed |
| 6 | Charging receptacle | The receptacle's face is flush with the skin; its flange is bonded to a land on the cover and the skin is cast around it | Designed; bond, mould shut-off and the receptacle's own pin seal need trials |

## 1. Nose O-ring

[![Nose joint section](assets/seals/seal-nose.png)](assets/seals/seal-nose.png)

The O-ring sits in a face groove cut into the front of the body: ID 31.6 mm,
OD 34.8 mm, 0.78 mm deep. The ring is 32 mm ID × 1 mm section. When the cap is
screwed in, its flat shoulder lands on the body's front face and squeezes the
ring to 0.78 mm, a nominal 22 % axial squeeze. The contacting steel faces set the gap at full
closure. Check ring and groove tolerances and verify leakage on the build.

The candidate ring is OneMonroe 32 X 1 S-70 (silicone, 70 Shore A). Fit the ring
dry and keep the groove and both faces free of burrs and polishing compound.

## 2 and 3. The skin

[![Root of the skin at the neck](assets/seals/seal-root.png)](assets/seals/seal-root.png)

The skin wraps the whole flange: 1.3 mm over the dock face, 1.6 mm over the ends
and 4 mm on the long sides, where it ramps into the neck. Under it are the
tray-to-cover joint, the cover screws, the nut and the flange's keyed joint to
the body. Water has to get past the silicone-to-steel bond on the neck, or around
the charging receptacle (seal 6), to reach any of them.

The bond runs from the Ø19.5 mm land behind the Ø21 mm ring up the neck to the
top of the ramp. That steel must be clean and unpolished. On the flange the
skin wraps all the way round; it only bonds to the PA12 where a primer is
applied.

The skin is cast after both flange halves are screwed shut. It is not a
separate boot. Opening the flange for service means cutting the skin off and
casting a new one.

## 4. Buttons

[![Button section](assets/seals/seal-buttons.png)](assets/seals/seal-buttons.png)

Each button is a rigid plunger that slides in a bore in the cover. Its head
stands 0.4 mm above the cover, under 0.9 mm of skin and a 0.5 mm dome. The
skin is the membrane: you press through it. During casting the silicone can
wick into the 0.2 mm radial gap around the head. The trial keeps primer clear
within 2 mm of the bores. Check plunger return and sealing after casting.

## 5. Tip sensor

The tip temperature sensor is a glass-bead thermistor potted into a Ø2.5 mm
hole drilled from inside the nose cap, beside the motor pocket with a 1 mm wall
between them. The hole stops inside the dome and never reaches the outer
surface, so the cap's steel is unbroken.

## 6. Charging receptacle

[![Dock face with the charging receptacle](assets/device/device-dockface.jpg)](assets/device/device-dockface.jpg)

The device charges and updates through an off-the-shelf magnetic receptacle,
ATTEND 303C-C4115-30-04. Its face, four gold pads between two magnets, is flush
with the silicone dock face. It goes into a window in the rear cover from the
outside, and its 1.0 mm face flange is bonded onto a 0.3 mm land raised on the
cover's outer face. The skin is then cast around the flange and the land, with
the mould closing on the receptacle face so no silicone covers the pads.

There are three paths to close:

- **Around the receptacle:** the bond between the flange and the land, and the
  silicone cast against the flange's edge. Prime the HTN housing and test
  silicone adhesion on it.
- **Through the receptacle:** ATTEND does not rate this part as sealed. Its
  machine pins pass through the housing and its magnets are glued in. Pot the
  back of the receptacle and the carrier before the board goes on.
- **Mould flash:** the face has to sit within about 0.05 mm of the mould
  surface, or silicone flashes over the pads. Qualify the shut-off on an inert
  flange first.

The receptacle's magnets are nickel-plated NdFeB and its faces are exposed on
the dock face. Review nickel release for skin contact before release; ask
ATTEND for a coated or covered-magnet variant if needed.

The numbers are in `mech/magnetic-interface.json` and the fit checks in
`mech/device-fit.json`.
