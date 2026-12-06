# Assembly guide

Proposed trial sequence for the compact device.
Click an illustration for the full-size CAD view. Part numbers match the
[exploded view](../developer-docs/docs/device.md).

!!! danger "Build the first one without a battery"
    Do the first assembly with a dummy battery and no power, to check fits and
    the order of the steps. Connect a real battery only after the board has
    passed its bench checks, and always connect it last.

## Before you start

### Tools

| Tool | Used for |
| --- | --- |
| Two-jaw driver for the 24 AF thin nut | Tightening the rear nut (step 1) |
| Screwdrivers for M1.4 and M2 screws | Board, guide and cover screws |
| Soldering iron, fine tip | Receptacle tails on the contact carrier, wire splices |
| Magnetic cable (ATTEND US-4P4P-2148002) | Checking the receptacle orientation, charging and USB |
| Adhesive for the receptacle flange and potting for its back (not yet chosen) | Step 6 |
| JST SH crimp tool | Motor and tip-sensor plugs |
| Multimeter | Checking every plug before it is connected |
| Ø5.4 mm reamer | Only if a button plunger binds in its bore |
| Thread locker, Loctite 243 (candidate) | Rear nut |
| Potting compound | Tip sensor (not yet chosen) |
| Silicone, primer and the skin mould | Step 9 (not yet chosen) |
| ESD mat and wrist strap | Handling the board |

### Prepare the parts

- **Metal parts:** check both threads with gauges and remove burrs. Keep the
  O-ring groove, the two closure faces and the Ø19.5 mm bond land clean.
- **Printed parts:** remove powder from the tray, cover, plungers, cradle and
  guide. Check that each plunger slides freely in its cover bore.
- **Board:** check the fab fitted every SMT part, including the four spring
  contacts CT1 to CT4 under the receptacle area. Keep their tops clean. Leave
  JP1 open for now (charging disabled).
- **Receptacle on its carrier:** set the ATTEND 303C-C4115-30-04 receptacle
  onto the contact carrier. It only seats one way: its locating peg must hang
  past the carrier's end next to the "1" mark. Solder the four tails from the
  carrier's back, quickly, one at a time (the magnets lose strength above about
  80 °C; never put this assembly through reflow). Keep solder off the four gold
  pads. Then snap the cable onto the receptacle and check with the meter that
  the cable's VBUS reaches the carrier pad at the "1" end and GND the pad at the
  other end.
- **Pigtails:** crimp the motor pigtail (2 × 28 AWG) and the tip-sensor pigtail
  (2 × 32 AWG) into JST SHR-02V-S housings and splice them to the parts' leads.
  Recipes are in `cables/`.

## Device assembly

### Step 1: Fit the flange tray and the rear nut

[![Fit the flange tray and the rear nut — CAD illustration](assets/assembly/step01-tray-nut.jpg)](assets/assembly/step01-tray-nut.jpg)

**You need:** metal body (1), flange tray (2), thin nut (3), Loctite 243,
two-jaw driver.

1. Slide the tray onto the body's rear stub, with its open cavity facing away
   from the body. Turn it until the two collar flats drop into the keyed socket.
2. Screw the thin nut onto the stub and trial the two-jaw driver on the flats.
   The nut clamps the tray’s root wall against the steel shoulder.

!!! note "Trial note"
    Check driver access with the flange empty, then check that the module and
    leads can still feed through. If they must go in first, check driver clearance
    with the leads in place. Qualify the torque and candidate Loctite 243 process
    before final fastening.

### Step 2: Build the nose cap

[![Build the nose cap — CAD illustration](assets/assembly/step02-cap.jpg)](assets/assembly/step02-cap.jpg)

**You need:** nose cap (4), motor (5), tip sensor with its pigtail, potting
compound.

1. Check the actual motor fit in the Ø11.1 mm pocket. Seat it on the metal
   floor, which stops it axially.
2. Pot the tip thermistor into the small offset hole beside the pocket. Keep
   its leads beside the motor, not across the motor's end.
3. Let the potting cure. Check the sensor with the multimeter: about 10 kΩ at
   room temperature.

### Step 3: Build the battery module

[![Build the battery module — CAD illustration](assets/assembly/step03-battery-module.jpg)](assets/assembly/step03-battery-module.jpg)

**You need:** dummy battery (6), cradle (7), two soft pads, wire guide (8), four
M1.4 × 5 screws (9).

1. Put the two soft pads in the cradle and drop the battery in from the top,
   with its leads at the neck end.
2. Optional: loop soft bands through the slots to hold the battery down.
3. Screw the wire guide on top with the four screws.
4. Run the battery's three leads under the guide, toward the neck.

### Step 4: Put the module in the body and fit the O-ring

[![Put the module in the body and fit the O-ring — CAD illustration](assets/assembly/step04-module-into-body.jpg)](assets/assembly/step04-module-into-body.jpg)

**You need:** the body from step 1, the module from step 3, the O-ring (10).

1. Feed the battery leads down the neck bore so they come out in the flange.
2. Slide the module into the body through the nose, neck end first, until it
   seats in the narrowing bore.
3. Lay the motor and sensor wires from the cap in the guide's trough and feed
   their ends down the neck. Leave them loose.
4. Seat the O-ring dry in the groove on the body's front face.

### Step 5: Close the nose

[![Close the nose — CAD illustration](assets/assembly/step05-close-cap.jpg)](assets/assembly/step05-close-cap.jpg)

**You need:** the cap from step 2.

1. In the inert trial, turn the cap slowly with the wire ends free in the
   flange. Watch the motor and sensor leads at the guide as the cap rotates.
2. Stop if leads pull tight, bind or pinch. Find a routing order that lets the
   shoulders close while keeping slack at both ends.
3. Check for full shoulder contact and inspect the leads before plugging them
   into the board.

The sampled CAD sweep covered rigid parts. It excluded the flexible leads
and cap thermistor. Record the sequence that works with the actual harness.

### Step 6: Build the cover and the board

[![Build the cover and the board — CAD illustration](assets/assembly/step06-cover-pcb.jpg)](assets/assembly/step06-cover-pcb.jpg)

**You need:** rear cover (12), two button plungers (11), the board (13), two
M1.4 × 4 screws (14).

1. With the cover outer face up, push the receptacle with its carrier through
   the window from the outside, pin 1 toward the cover's screw corner, until
   its face flange sits on the raised land. Bond the flange to the land and pot
   the back of the receptacle and carrier (materials not yet chosen).
2. Turn the cover over. Drop a plunger into each bore from the inside, flange
   down into its counterbore.
3. Lower the board onto the cover's two bosses, back side up (ESP32 module
   and plugs facing you). The four spring contacts land on the carrier's gold
   pads and the switches sit on the plungers.
4. Fit the two M1.4 × 4 screws through the board into the bosses.
5. Press each plunger from outside: you should feel a click from each switch.
   With the meter, check each receptacle pad against its net on the board.

### Step 7: Connect the plugs

[![Connect the plugs — CAD illustration](assets/assembly/step07-connect.jpg)](assets/assembly/step07-connect.jpg)

**You need:** the body assembly and the cover assembly, side by side.

1. Dress the leads from the cap without pulling them tight. Plug the motor
   into J3 and the tip sensor into J5.
2. Use a dummy J2 plug for the unpowered trial. The factory battery pinout is
   **1 P+, 2 protected P−, 3 NTC**. Check it before any later live connection.
3. Keep JP1 open for initial bring-up. Use a current-limited supply and pack
   simulator at the open flange. J4 is bench access and carries no power.

### Step 8: Close the flange

[![Close the flange — CAD illustration](assets/assembly/step08-close-flange.jpg)](assets/assembly/step08-close-flange.jpg)

**You need:** two M2 × 6 screws (15).

1. Fold the wires into the rounded trough along the tray's long side.
2. Lower the cover onto the tray. Check that no wire is caught at the edge.
3. Trial the two M2 × 6 screws and check engagement. They close the flange halves.
4. Press both buttons and check that the receptacle face is clean and stands
   1.3 mm above the cover face, where the skin will finish.

### Step 9: Cast the skin

[![Cast the skin — CAD illustration](assets/assembly/step09-skin.jpg)](assets/assembly/step09-skin.jpg)

**You need:** silicone, primer, the skin mould (its dock face closes on the
receptacle face).

1. Finish open-flange electrical checks on the separate bench build before
   committing to casting. Check the tip sensor and USB, then verify charge
   permission and TS behavior with a simulator. The shared pack NTC requires
   new firmware before its reading can be used.
2. On an inert assembly, trial neck bond preparation and the mould shut-off on
   the receptacle face. Prime the receptacle's flange edge, keep primer clear
   of the button bores and inspect for silicone on the pads.
3. Close both halves, then trial one continuous casting over the flange and
   neck root. After demolding, inspect flash, button movement and the bond.

!!! note "Not yet developed"
    The silicone grade, primer and mould for this device are not chosen. Develop the casting on an inert assembly first. Opening a finished
    device later means cutting the skin off and casting a new one.

### Inspect the trial build

Check both buttons through the skin, then inspect the neck bond and seals.
Use the bench service cable or the magnetic cable (ATTEND US-4P4P-2148002) for
enumeration, firmware updates and recovery. Check that the cable snaps on
only one way and that the device enumerates. Use the [firmware and calibration instructions](../developer-docs/docs/firmware.md)
on the powered bench build.
