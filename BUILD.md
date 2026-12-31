# Build sheet

This file has the full dimensions, wiring and print data. For an overview, see [README.md](README.md).

Style A is the selected design. Styles B and C stay in `print/` and `models/` for reference. Nothing has been printed yet.

Style A has two heights. The sleds, caps and button are the same for both. The shell and base are different, so do not mix them.

| Height | STLs | Bottom cable bend radius |
|---|---|---|
| 125 mm (default) | `print/style-A/` | 17 mm for USB-C and HDMI, 16 mm for audio |
| 117 mm (compact) | `print/style-A-117mm/` | 9.5 mm for USB-C and HDMI, 8 mm for audio |

## Files
- `docs/index.html`: interactive model of style A, with a height switch. The Interior menu in the settings changes the interior. The page has the default design inside and loads the other shapes from `docs/shapes/`. `models/style-A.glb`: file for 3D Builds.
- `print/test-print/`: print this first. `print/style-*/` and `print/shared/`: STLs, already in print orientation.
- `interior.py`: parametric source of the interiors Soft, Aqueduct, Bridge and Brutalist. It uses `case.py`. `check_interiors.py`: checks of all 48 bases and all cable exits. `export_interiors.py`: writes the shapes for the page. See [Interiors](#interiors).
- `web/plates.js`: makes the print files from the shapes in the page. `web/make-plates.mjs`: does the same without a browser, and checks all plates. `plate_times.py`: slices the plates for the print times. See [Print files](#print-files).
- `case.py`: parametric source of the Original interior and all other parts. `check.py`: interference checks. `check_variants.py`: checks of each shell lock, rear, height and board mount. `check_cables.py`: cable routes and bend radii. `thermal.py`: temperature estimate. `thermal_cap.py`: snap cap temperatures. `thermal_map.py`: temperatures for the **Heat** view. `air_flow.py`: air paths for the **Heat** view.

## Dimensions (mm)
| Item | Value | Status |
|---|---|---|
| Board outline, corner radius | 85 x 56, R3 | Verified: official drawing |
| Mounting holes | 58 x 49 pattern, 3.5 from edges, dia 2.7, keep-out dia 6 | Verified |
| USB-C, HDMI0, HDMI1, audio centres along long edge | 11.2, 26.0, 39.5, 54.0 | Verified (sums of drawing values) |
| USB, USB, Ethernet centres along short edge | 9, 27, 45.75 | Verified |
| Connector heights | USB 16, Ethernet 13.5, audio 6, USB-C 3.2, HDMI 3 | Verified |
| Processor centre | 29.25, 32.5; height 2.4 | Verified |
| Connector overhang and body outlines | USB/Ethernet about 3, audio 2.5, USB-C 1.2, HDMI 1.4 | Scaled from the drawing, not dimensioned |
| RAM and other chip positions | See `case.py` | Scaled from the drawing |
| Board thickness | 1.4 | ASSUMED: measure |
| Solder tails under board | 3 maximum | ASSUMED: measure |
| microSD position and overhang | Short edge, 2.5 overhang | ASSUMED |
| Heat sink height | 8 above board surface (`SINK_H`) | ASSUMED: measure |
| Plug housings | HDMI 13 x 9, USB-C 12 x 7, audio dia 10 | ASSUMED: compare with your cables |

## Hardware (each case)
- M2.5 x 8 mm machine screws with a flat underside, head diameter 5 mm maximum. Two hold the shell, or four with the cable bay. The slide lock uses none. With the screw mount, four more hold each board.
- Rivet mount only: 8 x Essentra SR-2655 snap rivets. Datasheet values: hole 2.7 to 2.8 mm, grip 3.4 to 4.3 mm, head diameter 5 mm. The sled gives a 2.75 mm hole and a 3.9 mm grip.
- No inserts, magnets, or glue for the case. The printed holes are plain 2.1 mm pilot holes. The screws form the threads.
- Phase 2 only: 1 x C&K 8225SHZBE switch (DPDT, momentary) with its nut, 4 female jumper leads of about 150 mm.

## Material
- PCTG: shell, base, two sleds, snap caps, style A button, style B label plate.
- PLA: style B number discs, style C wood-look panel. These parts fit mechanically.

## Print settings (starting points)
- 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25 % gyroid infill. Dry the PCTG.
- No supports. The shell prints with its roof on the bed. Slot ends are short bridges.
- Use a 5 mm brim on the base.
- `print/shared/sled-*-2x.stl`: select one type and print two. `cap-for-snap-sled-2x.stl`: print two, 100 % infill.
- Style B label: import the three `label-*.stl` files together as one object with three parts. Only the first 0.6 mm uses three colors.

## Snap mount
- Two pins of 2.3 mm locate the board in its 2.7 mm holes at the upper edge.
- Lips with a 0.15 mm gap stop the board at the upper edge and the front edge. These edges are opposite the ports.
- Two fixed hooks hold the lower edge. They also take the force when you pull out a bottom plug.
- The cap rests on the board edge. Two arms hold the cap. Each arm bends 0.6 mm, which is a calculated strain of 1.6 %. The arms bend across the print layers, so they are the weakest part of the design. Print the sleds and caps early, and test them before you print the shell.
- The sled has no lip at the rear edge. A lip on the base stops the board there. See [Base strength and details](#base-strength-and-details).
- The display connector and PoE header positions come from a photo of the board. ASSUMED: compare them with your board.

## Slide lock
- Hooks on the base go over ledges on the shell. There are 4 on each side with the open rear, 6 with the short bay, and 7 with the full bay. The faces are at 45 degrees, so they print without supports.
- Put the shell down 3.5 mm (`SLIDE`) to the rear of its final position. The [landing line and guide posts](#landing-line-and-guide-posts) help you to find this position. Push the shell forward. Each hook has a stop at its front end.
- Two or more hidden wedge rails on each side pull the walls in. See [Wedge rails](#wedge-rails).
- One spring tongue on each side clicks over a ridge on the shell. To open the case, push the shell back until the tongues release it. Then lift it.
- The ridge has a long ramp to close and a steep ramp to open. Thus the case is easier to close than to open.
- In the locked position, each tongue stays bent by 0.15 mm. It pushes the shell forward against its stops, so the shell does not rattle.
- Each tongue is horizontal and starts at the second hook. It bends along the print layers, not across them. Calculated strain: about 0.9 %.
- A slot in the base plate goes around each tongue, so the tongue does not stick to the plate.
- Calculated force: about 15 N to close and 25 N to open. Friction can change these values by about a third.
- The new rails and click passed the latch test in print. Do the [latch test](#latch-test) on your printer first. To change the force, change `CLICK` in `case.py`. This is the distance that each tongue bends. Then print the shell and base again.
- Do not lift the case by the shell until you test the lock with your print.

### Landing line and guide posts
The shell must land 3.1 to 3.8 mm behind its locked position. If it is too far forward, it stops on top of the hooks.

A line on the base (`LAND`) goes from each front corner to the text SLIDE TO LOCK. It shows where the front of the shell must land.
1. Lower the shell until its front wall is in front of the two tall front posts. These posts hold the sleds.
2. Push the shell back until the inner side of the front wall touches these posts.
3. Lower the shell to the base. The posts stop a shell that is too far back.
4. Look at the front edge. The full line must show in front of the shell. If the shell covers the line, it is too far forward.
5. Pull the shell forward until it clicks. The locked shell hides the line.

The first and last hook on each side are guide posts, 40 mm high (`GUIDE_H`). They stop a shell that is too far forward. Their sloped tops catch a shell that is up to 3 mm too far forward.

The front top edge of the other hooks slopes also. It catches a shell that is 0.2 mm too far back. The shell did not change, so a shell that you printed before fits the new base. The line and the guide posts are not tested in print yet.

### Wedge rails
![Section through a wedge rail, and the rail from above in the lowered and locked positions](docs/img/wedge-rail.png)

The first latch test showed that the walls stood out from the base by about 1 mm. The 45 degree hooks push the walls out, and no part pulled them in.

Now each side has ribs on the base that go into grooves in the bottom edge of the wall. You cannot see them from the outside.
1. When you lower the shell, the chamfers catch a wall that is up to 2.7 mm too far out.
2. When you push the shell forward, the wedge faces pull the wall in. The wall can move out by 0.28 mm before the slide, and by 0.04 mm after it.

The rails also hold the wall when it goes over the click. The wall at the click is about 16 times stiffer than without the rails, so the tongue bends and not the wall.

If the rails are too tight on your printer, increase `SNUG` in `case.py`. If the walls are not flush, decrease it. These values are calculated from the model. Your print can be different by 0.1 to 0.2 mm.

## Base strength and details
The base prints flat, so the tall parts are weakest between layers at the plate. These parts have more material there:
- The towers for the sleds have wide feet with 45 degree sides.
- The strap post tapers from 5.2 mm at the plate to 2.8 mm at a height of 36 mm. Calculated for a sideways pull of 20 N, the first version had a stress of about 42 MPa at the plate. That is near the strength of PCTG between layers. The new foot has about three times the bending strength.

- Each rear tower has a lip behind the rear edge of the board, below the USB and Ethernet ports. When you pull out a rear plug, the board edge pushes against the lip. The force goes into the tower along the print layers. Without the lip, the two snap pins take the force across their layers.

The gap between the board and the lip is 0.2 mm. The gap of the snap pins is also 0.2 mm, so the pins can take a small part of the force first. The lip does not help with the bottom plugs. The hooks on the sled hold these.

ASSUMED: the board is 1.4 mm thick and has no solder joints within 1 mm of its rear edge. Compare this with your board.

The strength values are simple beam calculations. They are not tested in print.

| Detail | Dimensions |
|---|---|
| Sled funnels | 0.9 mm wider on each side, 3 mm deep |
| Lips behind the boards | 2.2 mm thick, 0.2 mm gap, 2 mm lead-in at the top, 45 degree start |
| Landing line | 0.8 mm wide, 0.5 mm deep, 2.3 to 3.1 mm behind the front edge |
| Names and SLIDE TO LOCK on the base | 0.5 mm deep, Gotham Medium, strokes 0.6 mm or more |
| Card icon on the microSD holder | 0.4 mm deep |
| Steps inside the shell | 0.4 mm deep, 3.3 mm capitals |
| Name on the underside | 0.4 mm deep (two layers) |
| Seats for rubber feet | 10.4 mm diameter, 0.8 mm deep |
| microSD holder | Two slots, 11.6 x 1.3 mm. ASSUMED: compare them with your cards |

Set `REFINE=False` in `case.py` to make the first version of the base.

## Cable bay
- `BAY_L` sets the added length: 52.8 mm for the short bay and 79.2 mm for the full bay. Outer length: 155 mm or 182 mm.
- The short bay has space for the bottom cables and slim Ethernet cables. ASSUMED: cable diameter 3.6 mm or less, and a plug that ends 24 mm behind the port. The Ethernet bends have a radius of 14 mm.
- The short bay has no space for USB plugs.
- The cable exit is a plate in two grooved posts on the base. It goes down over the cables, and the base closes the channels.
- The exit fits one way only. It has a shoulder at each end of the outside face. The wall behind each groove is lower there (`SHO`), and the shoulder rests on it. A wrong position is 8.5 mm or more too high. The checks measure this for each exit in each base.
- The dividers go into recesses in the floor, 0.8 mm deep (`FOOT`), with a gap of 0.25 mm. The recesses show the position. They do not stop a wrong position.
- An exit from this version does not fit a base from before 31 December 2026. The older exits fit the new bases, but without the shoulders and the longer dividers.
- Channel centres across the case: 14, 22, 30 mm for Pi 1 and 42, 50, 58 mm for Pi 2. Channel width: 6.2 mm. The Server exit is 1 cable high. The Everything exit is 3 cables high.
- Maximum cable diameter: about 6 mm for one cable in a channel. ASSUMED for three in a channel: Ethernet 5.4 mm, USB 3 4.6 mm, others 4 mm.
- A post behind the ports has two slots of 13 x 4 mm for hook-and-loop straps. Low teeth on the base keep the bottom cables in their lanes.
- Calculated bend radii at the rear of the full bay: 18 mm for USB and 15 mm or more for Ethernet. The bottom cables have the same bends as in the case with the open rear.
- The side vents continue along the bay. The temperature estimate does not change by more than 1 C.

## Front button in two phases
The shell is the same for both phases. You do not print it again.

**Phase 1: look only.** Print `accent-button-look-only.stl`. Push it into the front hole until it stops.
The ribs are 6.9 mm in a 6.6 mm hole. This fit is not tested. If it is too tight, sand the ribs. If it is loose, increase `LOOK_RIB`.

**Phase 2: working button.**
1. Remove the shell. Push the look-only button out from inside with a rod of 5 mm or less.
2. Solder one lead to each of terminals 1, 2, 4 and 5 of the switch.
3. Put the switch in the boss from inside. Turn it so that terminals 1, 2 and 3 are in a horizontal row below terminals 4, 5 and 6. Install the nut from the front.
4. Print `accent-button-cap.stl`. Push it onto the plunger.
5. Connect the leads:

| Pi | Header pin | Switch terminal |
|---|---|---|
| Pi 1 | 5 (GPIO3) | 2 |
| Pi 1 | 9 (GND) | 1 |
| Pi 2 | 5 (GPIO3) | 5 |
| Pi 2 | 9 (GND) | 4 |

6. Before you connect the Pis, do a continuity test. Terminals 1-2 and 4-5 must close only when you press. There must be no connection between the two pairs.
7. Add `dtoverlay=gpio-shutdown` to `/boot/firmware/config.txt` on each Pi.
8. Run `rpi-eeprom-config` on each Pi. Make sure that it shows `WAKE_ON_GPIO=1`.

One press shuts down both Pis. The next press starts them. The button does not cut the 5 V supply, so the red light stays on.
If one Pi is on and the other is off, a press changes both. GPIO3 is also the I2C clock, so I2C on pins 3 and 5 is not available.
ASSUMED: switch travel of about 2.3 mm. Measure it before you print the cap.

## Cables
- The USB-C, HDMI and audio ports point down. You can only get to them with the shell off.
- Their cables stay connected and leave through the rear openings below the USB ports.
- The 125 mm case has 17 mm bends for USB-C and HDMI, and 16 mm for audio.
- The 117 mm case has tight bends: 9.5 mm and 8 mm. Use thin, flexible cables with short plugs.
- USB and Ethernet connect from the rear with the shell on. With the cable bay, connect them with the shell off.

## Test print
1. Print `fit-and-port-test.stl`.
2. Put a board on the four standoffs.
3. Make sure that all four holes align with the holes in the board.
4. Install screws in the four holes. Make sure that they form a thread and do not strip.
5. Make sure that USB and Ethernet go through the rear gauge.
6. Make sure that each notch on the long edge aligns with a port centre.
7. Slide the short groove gauge on the plate edge. It must move freely.
8. Measure the heat sinks from the board surface. Set `SINK_H` if the height is more than 8 mm.

## Latch test
The latch test is on plate 1 of each Bambu Studio project. This test shows how the slide lock feels before you print the shell and base. The two parts are slices of the case, with the same hooks, wedge rails and tongues. The base has one guide post on each side, 36 mm high. The clip has 42 mm walls.

If you have the clip from an earlier test with wedge rails, print only the base (`latch-test-base.stl`). The locking parts of the clip did not change.

If you did the fit test before, print only the latch test. Open [`latch-test.3mf`](print/test-print/latch-test.3mf) in Bambu Studio, or print the two `latch-test-*.stl` files. Print time: about 2 h 8 min, 31 g. Use the same PCTG as for the case.

1. Put the base on a table with the hooks up.
2. Hold the clip with its walls down. Make sure that the two arrows point in the same direction.
3. Hold the clip against the rear faces of the two posts. Lower it until its walls touch the base. It must go down without a search for the position. The rails must guide the walls in.
4. Push the clip in the direction of the arrows until it clicks.
5. Look at the outer faces. The walls must be flush with the base.
6. Lift the clip. The hooks must hold it.
7. Push the clip back. It must release and come off.
8. Do steps 3 to 7 twenty times. The click must stay the same.

Print the shell and base only after this test is good. The first version of the shell does not fit the new base.

## Interiors
There are 48 bases: four styles, two heights, three rears (open, short bay, full bay) and two locks. The board mount and the front button do not change the base.

- **Slide lock:** the corner lock. It needs its own shell. There are six shells: two heights and three rears. All four styles use the same shells.
- **Screws:** the base has guide posts at the front, a lip and screw bosses. It uses the same shells as Original.
- **Open rear with the slide lock:** the parts of the rear wall between the ports are on the base. On the shell, they would hit the rear support when you lower the shell.
- **Corner posts of Aqueduct:** they have the curve and the window of the front sled supports. All four are 42.8 mm high. The faces that guide the shell are the same as in the other styles, so the shells also are the same.
- **Names:** PRIMARY and SECONDARY are on the front of the front supports and on the back of the rear supports. Depth: 0.5 mm.
- **Cable bay:** seven guides in one row. Each guide has an opening for a 2.5 mm cable tie. A channel in the floor lets the tie go below the cables. The open rear has one guide and one channel for each board.
- **One bundle:** the exit has one arch, 34 to 40 mm wide and 19 mm high. Each style has a different arch.

To make all files again after a change in `interior.py`:

```bash
.venv/bin/python check_interiors.py && .venv/bin/python design/mockups/corner_lock_test.py && .venv/bin/python export_interiors.py
```

```bash
.venv/bin/python web/pack.py && node web/make-plates.mjs check && node web/make-plates.mjs hosted
```

The downloads and the two Aqueduct files in `print/` are now correct. The print times are not: do the steps in [Print files](#print-files).

## Print files
The page makes each print file when the user downloads it. The repo has no file for each plate. The shapes come from `web/geom.json`, `web/styles.json` and `docs/shapes/`. The Bambu Studio settings come from the projects of `make_project.py`: `web/pack.py` copies them to `web/print.json`.

- **Check:** `node web/make-plates.mjs check` makes all 291 plates. It checks that each shape is closed, has the correct volume, is on the plate and does not touch another part.
- **Print times:** `plate_times.py` slices the same files that the page makes, and writes `web/times.json`. After a change of the shape, slice the plates that changed. For example, `plate_times.py aqueduct` slices all plates with the Aqueduct base. Then run `web/pack.py` again.
- **Open in Bambu:** Bambu Studio can only open a file that is on a server. The page shows this button only for the designs that have a file in `print/`. After a change of Aqueduct, run `node web/make-plates.mjs hosted` to make its two files again.

## Corner lock test
This test is for the slide lock of the interiors Soft, Aqueduct, Bridge and Brutalist. They use the corner lock. You lower the shell in front of its final position and push it to the rear. The locking parts are the same in all four interiors. The parts of the first [latch test](#latch-test) do not fit this test.

The test is a short case, 96 x 78 x 46 mm. It is made from the front end and the rear end of the Aqueduct interior. Download plate 1 from **Print bed** in the viewer, or print the three `corner-lock-test-*.stl` files without supports. Print time: about 5 h 14 min, 78 g. Use the same PCTG as for the case.

1. Put the base on a table. The end with the cable guides is the rear.
2. Lower the cable exit into the two grooves at the rear, with TOP up. The dividers must go into the recesses in the floor. For a user test, give the parts to a person without these instructions.
3. Hold the cover with its opening at the rear. Lower it about 3.5 mm in front of its final position. It must go down between the four posts without force.
4. Push the cover to the rear until it clicks.
5. Look at the outer faces. The walls must be flush with the base.
6. Lift the cover at the front, at the rear and at each corner. The four hooks must hold it.
7. Pull the cover forward. It must release and come off.
8. Do steps 3 to 7 twenty times. The click must stay the same.
9. Put a 2.5 mm cable tie through a guide, along the channel in the floor and up through a different guide. The tip must come up without a tool.
10. Put a stick-on foot, 10 mm wide and about 1 mm high, into each front seat. It must lie flat.

Result: the lock passed in print on 31 December 2026. After that test, the cable exit and its grooves changed, so that the exit fits one way only. The new exit is not tested in print. The corner posts also changed. They are now higher than the space in the first test cover (42 mm), so print the new cover too. The locking parts did not change. The full-size shells did not change.

This test does not include the two hooks on the long sides. It also does not show if the long side walls stay straight between the hooks.

## Assembly
1. Attach each board to its sled. See [the three mounts](README.md#assemble).
2. Lower each sled into its grooves.
3. Connect the bottom cables. Route them out the rear.
4. Phase 2 only: connect the four button leads.
5. Close and lock the shell. See [the two locks and the cable bay](README.md#assemble).
6. Open rear only: connect the rear cables.

To remove a board, remove the shell first. The cables can stay connected. In phase 2, lift the shell slowly and disconnect the button leads. Then disconnect that Pi and lift its sled. The other Pi can continue to run.
To get to a microSD card, remove the shell. The card is at the open front.

## Temperature estimate
Chip = room + air rise in case + R x P. R = 7.7 K/W at 6.4 W, scaled by P^-0.2.
R comes from the "Heatsink" row of Raspberry Pi's thermal white paper (70-75 C load), with a 23 C room and 6.4 W assumed.
Ranges are the 10th to 90th percentile of 4,000 cases that vary R (+/-12 %), vent flow, air mixing, and wall loss.
Values above 80 C show unthrottled demand. The real chip lowers its clock instead. See `thermal-results.txt`.

### Snap cap temperatures
`thermal_cap.py` calculates the heat flow in the board and in the cap. The hottest part of the cap touches the board edge, so the cap is as hot as that edge. The values are for the closed 125 mm case with both Pis at the same power.

| Power per Pi | Room at 25 C | Room at 30 C | Room at 35 C |
|---|---|---|---|
| 2.5 W (almost idle) | 44 C | 49 C | 54 C |
| 3 W | 47 C | 52 C | 57 C |
| 4 W | 53 C | 58 C | 63 C |
| 5 W | 59 C | 64 C | 68 C |
| Full load, chip at its 82 C limit | 64 C | 66 C | 68 C |

- The calculated range (10th to 90th percentile) is about 3 to 5 C up or down. It does not include errors in the model itself. See `thermal-cap-results.txt`.
- PLA softens at about 57 C (Bambu Lab data sheet: 57 C at 0.45 MPa, glass transition 60 C). It can bend slowly at lower temperatures.
- PLA caps are satisfactory for light use: 3 W or less in a room at 25 C. This gives a margin of about 10 C.
- PLA caps are not satisfactory for continuous full load or a hot room. Use PCTG for these conditions. A cap uses only about 2 g.
- The cap carries almost no load after it clicks. If it becomes soft, it can bend and release the board edge.
- This result is for the caps only. The sleds have springs that stay in the warm area, so print the sleds in PCTG.

The model is fitted to thermal images of a bare Pi 4 from Raspberry Pi ([Thermal testing Raspberry Pi 4](https://www.raspberrypi.com/news/thermal-testing-raspberry-pi-4/)). The temperatures are read from the colors of the images, at 14 areas of the board. The scale of the images starts at 35 C.

| Area, after 60 seconds of load | Image | Model |
|---|---|---|
| Processor | 68 C | 68 C |
| Power chip, near USB-C | 60 C | 59 C |
| Board to the left of the processor | 54 C | 54 C |
| Wireless module | 50 C | 50 C |
| Memory | 48 C | 48 C |
| Header, front and middle | 46 C | 48 C |
| USB chip | 44 C | 42 C |
| Header, rear | 40 C | 41 C |
| Camera connector | 39 C | 43 C |
| Board in front of the USB ports | 38 C | 39 C |

All areas agree to about 2 C, except the camera connector. This connector is a tall part, so it is cooler than the board below it. The caps are not measured in the case.

### Air paths
`air_flow.py` calculates the paths of the air for the **Heat** view. It uses the real parts: all holes, both boards, the sleds, the caps, the base and the cable exit. Warm air next to a surface rises, and the other air follows.
- In the default case, about 9 of 10 paths leave through the roof. The others leave through the upper side holes.
- More than 90 % of the paths go close to a board.
- This is a simple model without turbulence. It shows where the air goes, not its exact speed. See `air-flow-results.txt`.
