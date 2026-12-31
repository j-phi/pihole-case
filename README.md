# Pi-hole Case

A fanless, 3D-printable case for two Raspberry Pi 4 Model B boards. All ports stay usable at the same time.

**[Open the interactive viewer](https://j-phi.github.io/pihole-case/)**

![The closed case on a desk next to a monitor](docs/img/hero.jpg)

> **Status: both slide locks are tested in print and work well.** The full case is not printed yet. It passes its fit, cable and clearance checks in software. Print the test part first.

## Features
- Two Pi 4 boards stand on edge. Each board is on its own sled, so you can remove one while the other runs.
- Vents at the bottom and top move air without a fan.
- Nothing touches the heat sinks. The model reserves 8 mm for them and at least 14 mm to the next part.
- The front button can be a working power button or a look-only cap. The same shell fits both.
- Two heights: 125 mm (default) and 117 mm.
- The viewer starts with the design that needs no screws: snap caps for the boards and a slide lock for the shell.
- You can also hold the boards with screws or push rivets. There is no glue and there are no inserts.
- Five interiors: Aqueduct (default), Soft, Bridge, Brutalist and Original. Each one works with every height, lock and rear.
- The shell slides and clicks. In Original you pull it forward to lock it. In the other interiors you push it back. You can also lock it with side screws.
- A cable bay at the rear hides all plugs and has one cable exit. It has two depths: 182 mm (default) and 155 mm total length. You can also use the 102 mm case with an open rear.
- The base shows you how to build the case. It names the two board positions, shows which way to slide the cover, and has funnels for the sleds. The inside of the shell tells you how to close the case.

## Screenshots

| Wiring | Exploded |
|---|---|
| ![See-through case with cables connected](docs/img/wiring.jpg) | <img src="docs/img/explode.jpg" alt="Exploded view of the shell, boards, sleds and base" width="330"> |

| Print bed |
|---|
| ![All parts of the case on the bed of a Bambu Lab P1S, with the parts list](docs/img/print-bed.jpg) |

| Heat estimate |
|---|
| ![The open case with each part colored by its estimated temperature, and a card with the temperatures and the PLA and PCTG limits](docs/img/heat.jpg) |

| Bottom ports | Button wiring |
|---|---|
| ![USB-C, HDMI and audio cables below the board](docs/img/bottom-ports.jpg) | ![Button switch and its four wires to the GPIO headers](docs/img/button-wiring.jpg) |

## Use the viewer
![The viewer and its controls](docs/img/viewer.jpg)

- Drag to rotate. Scroll to zoom.
- Click the case to lift the shell. Click the shell or the base to close it.
- With the case open or see-through, click a port to connect its cable. Click the port again to unplug the cable.
- Click the front button to press it.
- Point to a part or a port to see what a click does.
- Point to an info icon to read about a control.

**Mode buttons at the top of the panel**
- **Explode** opens the case. Click it again to close the case.
- **Wiring** connects the cables. Use the checkboxes to select cables. If you remove cables with **Shell** at **Clear**, the shell stays closed. With the USB-C power connected, click the front button to turn the Pis on and off.
- **Heat** colors each part by its estimated temperature. The lines show the path of the air: in through the lower holes, up over the boards, and out through the roof. The pulses move faster where the air is faster. Select **Idle**, **Typical** or **Full load** for the two Pis. Point to a part to read its temperature at that point. You can use **Heat** together with **Explode** and **Wiring**. Select **°C** or **°F** for the temperatures. **PLA and PCTG limits** shows the ideal temperature range of each plastic below the scale. **Heat** does not work in **Studio** quality, so the viewer changes to **High**.
- **Print bed** shows the parts on the bed of a Bambu Lab P1S. It has the print time, the filament weight, the files and the parts to buy for the options that you selected. **All** shows the full case on one plate. For each plate, **Download plate** gets the print-ready 3MF file, and **Open in Bambu** opens it in Bambu Studio on your computer. If Bambu Studio asks if you trust the site, select **Yes** to open the file.

**Panel controls**
- The button next to the gear icon hides the panel. The menu button at the top left shows it again.
- **View** moves the camera. **Markings** shows the empty base, and **Underside** shows the lettering below it. The model tints the text so that you can read it.
- **Explode** shows a slider directly below the buttons. Drag it from 0% to 100% to move the parts by hand.
- **Shell** has three buttons. **On** shows the shell, **Clear** makes it see-through, and **Off** removes it. The model unlocks the shell first, and then lifts it. In **Explode**, the buttons change only how the shell looks. **Explode** always starts with the shell **On**.
- **Theme** changes all colors. Point to a theme to see it on the model. Click it to keep it.
- The controls below **Theme** change the material and color of one part.
- **Quality** and **Setting** change the detail and the room.

**Case settings (the gear icon)**
- **Interior** changes the style of the base: **Aqueduct** (default), **Soft**, **Bridge**, **Brutalist** or **Original**. Each interior works with every other setting. The slide lock of the first four passed its print test. The test did not include the two hooks on the long sides.
- **Height** changes between 125 mm and 117 mm.
- **Shell lock** changes between the slide lock and screws.
- **Rear** changes between the cable bay (default) and the open rear.
- **Cable exit** changes the size of the opening. It also sets the usual bay depth: **Server set** sets short, and **Everything** sets full. **One bundle** is a single arch for all cables. It is not available with **Original**.
- **Cable ties** shows small cable ties on the cables.
- **Bay depth** changes between short and full. If you select a USB cable, the viewer changes to the full depth. If you select short, the viewer removes the USB cables.
- **Board mount** changes how the boards are held. The model takes the sleds out and puts the new ones in.
- **Front button** changes between the working button and the look-only button.
- **Base details** compares the refined base with the first version. It is available only with **Original**.

To use the viewer offline, download the [`docs`](docs) folder and open `index.html` in a browser. The page loads the shapes from `docs/shapes`.

## What you need
- PCTG filament: about 260 g for the open rear, 330 g for the short cable bay, or 360 g for the full cable bay, with the test prints
- M2.5 x 8 mm machine screws with a flat underside, head diameter 5 mm maximum. See [the screw quantities](#select-a-shell-lock)
- For the rivet mount only: 8 Essentra SR-2655 nylon snap rivets (hole 2.7 to 2.8 mm, grip 3.4 to 4.3 mm)
- 2 Raspberry Pi 4 Model B boards with heat sinks 8 mm high or less
- For the working button only: 1 C&K 8225SHZBE switch and 4 female jumper leads, about 150 mm long
- For the short cable bay only: 2 slim Ethernet cables, 3.6 mm thick or less, with short plugs
- For the cable bay only: 2 to 4 hook-and-loop cable straps, 12 mm wide or less
- Optional: 4 adhesive rubber feet, 10 mm diameter

## Select a board mount
![The same board held by four screws, push rivets and a snap cap](docs/img/mounts.jpg)

| Mount | For each board | Advantages | Disadvantages |
|---|---|---|---|
| **Four screws** | 4 screws | Strongest. Comes apart cleanly. | More screws to buy. |
| **Push rivets** | 4 rivets | Fast. No tools to install. | A small amount of play. The rivets wear. |
| **Snap cap** | 1 printed cap | No hardware. Fast board changes. | If an arm breaks, you must print the sled again. |

The rivet and snap mounts are not tested in print. The three sleds fit the same base and shell, so you can change the mount later.

The snap sled has two pins that only locate the board. Lips on the two edges opposite the ports take the force when you push a plug in. Two hooks hold the lower edge. When you pull a rear plug out, the pins and the friction of the cap take the force.

## Select a shell lock
![The slide lock: lower the shell to the line at the front edge, then push it forward](docs/img/slide-lock.jpg)

| Lock | Advantages | Disadvantages |
|---|---|---|
| **Screws** | Strongest. | You need a screwdriver to open the case. |
| **Slide lock** | No screws and no tools. Hidden rails pull the walls flush with the base. | It opens if you push the shell back firmly. The click points can wear. |

The [latch test](BUILD.md#latch-test) of this version was good in print. Your printer and filament can be different, so print the test before the shell and base.

| Screws to buy | Open rear | Cable bay |
|---|---|---|
| Screw mount, screw lock | 10 | 12 |
| Screw mount, slide lock | 8 | 8 |
| Rivets or snap cap, screw lock | 2 | 4 |
| Rivets or snap cap, slide lock | 0 | 0 |

## Base details
![The base with its markings, and the text on its underside](docs/img/base-details.jpg)

| Detail | Function |
|---|---|
| PRIMARY and SECONDARY | Show the position of each Pi. |
| Funnels at the top of the grooves | Guide the sleds into the base. |
| Recesses in the floor of the cable bay | Show where the cable exit goes, and that its dividers point down. |
| Shoulders and TOP on the cable exit | Let the exit go in one way only. An exit that is turned or upside down stops about 10 mm too high or more. |
| Lips behind the boards, below the USB and Ethernet ports | Hold the board when you pull out a rear plug. |
| Line at the front edge | Shows where the front of the shell must land. When the full line shows in front of the shell, the position is correct. Slide lock only. |
| SLIDE TO LOCK, at the front edge | Shows the direction that locks the shell. Its two arrows point to the front. Slide lock only. |
| Four posts at the sides | Stop a shell that is too far forward. Slide lock only. The posts are not tested in print yet. |
| Holder behind the front | Holds two spare microSD cards. A card icon is on both long walls. |
| Lettering on the underside | Gives the name of the case. |
| Four round seats on the underside | Hold 10 mm rubber feet. The feet also hold the case in place when you push the shell back. |

![The lips on the base, behind the rear edge of each board](docs/img/rear-lip.jpg)

Inside both side walls of the slide-lock shell, one line reads "Lower onto base and pull forward to lock". The shorter shells use two lines. You see it when you look into the shell from below.

An older shell still fits. Only the lettering is new.

## Select the rear
![The short bay with the Server exit and the full bay with the Everything exit](docs/img/cable-bay.jpg)

The cable bay is part of a longer shell and base. All plugs and bends are inside.

| Rear | Case length | Cables |
|---|---|---|
| **Short bay** | 155 mm | USB-C, HDMI, audio, and slim Ethernet cables with short plugs. No USB plugs. |
| **Full bay** (default) | 182 mm | All cables, also USB and standard Ethernet |
| **Open** | 102 mm | All cables. The rear plugs are outside. |

Before you print the short bay, measure your Ethernet cables. The cable must be 3.6 mm thick or less. The plug and its boot must end 24 mm or less behind the port. If you will use USB later, print the full bay.

Then select the cable exit. All exits fit both depths.

| Cable exit | Space |
|---|---|
| **Server set** | 6 cables: 2 power, 2 Ethernet and 2 spare |
| **Everything** (default) | 18 cables: all ports of both boards |
| **One bundle** | 18 cables in one bundle, through one arch. Hold the bundle with a cable tie. Not for Original. |

The exit is a separate plate. You can change it later and keep the shell and base. Each place is 6.2 mm wide, and the plugs do not need to go through it. The Everything exit has six slots, and each slot holds three cables.

With the cable bay, you must remove the shell to connect or disconnect a cable. The cable bay is not tested in print.

## Print
**Bambu Lab P1S:** open one of these projects in Bambu Studio:
- [`dual-pi4-case-125mm-full-bay.3mf`](print/style-A/dual-pi4-case-125mm-full-bay.3mf): full cable bay with the Everything exit (default)
- [`dual-pi4-case-125mm-cable-bay.3mf`](print/style-A/dual-pi4-case-125mm-cable-bay.3mf): short cable bay with the Server exit
- [`dual-pi4-case-125mm.3mf`](print/style-A/dual-pi4-case-125mm.3mf): open rear

Each project has the parts and settings for the 125 mm case with the look-only button. The shell and base use the slide lock, so the case needs no screws with the snap caps.

**Aqueduct, the default design:** [`pi-case-aqueduct-125mm-all-plates.3mf`](print/pi-case-aqueduct-125mm-all-plates.3mf) has the full case in one file: fit test, sleds with caps and look-only button, base with the Everything exit, and shell. Print the four plates in order. Delete the plates that you do not need.

**Aqueduct on one plate:** [`pi-case-aqueduct-125mm-one-plate.3mf`](print/pi-case-aqueduct-125mm-one-plate.3mf) has the same case on one plate, in one filament (19 h, 308 g). It includes the look-only button and the working button cap. Delete the one that you do not need. It does not include the fit test.

For all other options, use **Print bed** in the [viewer](https://j-phi.github.io/pihole-case/). Select your settings and clear the parts that you do not need. Then download one plate, plates 1 to 4 in one file, or all parts on one plate. The page makes the 3MF file in your browser, for all interiors, heights, locks, bays, mounts and buttons. The plate with all parts is for the snap mount only. The first three projects above have the Original interior.

The settings are for 3D-Fuel PCTG Pro on the textured PEI plate. If you use a different PCTG, select its filament preset.

| Plate | Full cable bay | Short cable bay | Open rear |
|---|---|---|---|
| 1. Test print and latch test | 3 h 10 min, 44 g | 3 h 10 min, 44 g | 3 h 10 min, 44 g |
| 2. Sleds and caps for the snap mount (default), and the look-only button | 1 h 42 min, 25 g | 1 h 42 min, 25 g | 1 h 42 min, 25 g |
| 3. Base with slide lock, and cable exit for the bay | 6 h 16 min, 87 g | 6 h 5 min, 83 g | 5 h 6 min, 64 g |
| 4. Shell with slide lock | 12 h 35 min, 196 g | 11 h 10 min, 174 g | 8 h 6 min, 119 g |

The Aqueduct interior, from **Print bed** in the viewer (the other new interiors are within 19 min and 5 g of these values for the full cable bay):

| Plate | Full cable bay | Short cable bay | Open rear |
|---|---|---|---|
| 1. Corner lock test (`pi-case-test-corner.3mf`) | 5 h 14 min, 78 g | 5 h 14 min, 78 g | 5 h 14 min, 78 g |
| 3. Base with slide lock, and cable exit for the bay | 6 h 20 min, 87 g | 6 h 7 min, 81 g | 5 h 25 min, 67 g |
| 4. Shell with push-back slide lock | 12 h 17 min, 197 g | 10 h 54 min, 175 g | 7 h 34 min, 116 g |

Print the plates in this order, one filament at a time:
1. Print plate 1. Do the [test print checks](BUILD.md#test-print) and the [latch test](BUILD.md#latch-test).
2. Print plate 2. The sleds use filament 1. The caps and the button use filament 2. For one color, select the same filament for both. Attach your boards to the sleds to check the fit.
3. Load the filament for the case. Print plate 3, then plate 4.

For the screw or rivet mount, plates 5 and 6 of each project have the sleds. The viewer also has a plate 2 for these mounts.

On plate 2, the printer completes the sleds before it starts the caps and the button. The two groups are more than 68 mm apart. This is the free space that the P1S print head needs next to a finished part. Do not move the groups closer.

### Print all parts on one plate
**Print bed** > **All** in the viewer has the full case with the snap caps on one plate, with both types of button.

| | Full cable bay | Short cable bay | Open rear |
|---|---|---|---|
| All parts, Original | 19 h 13 min, 308 g | 17 h 40 min, 283 g | 13 h 42 min, 208 g |

- Use this plate for one filament only. All parts grow at the same time, so the print head does not touch a finished part.
- If one part comes loose, it can spoil the full print. Print plate 1 first, and use plates 2 to 4 for your first case.
- With more than one color, the printer changes the filament in every layer that has both colors. Use plates 2 to 4.

**Other printers, the 117 mm case or the screw lock:** use the STL files.

1. Print [`fit-and-port-test.stl`](print/test-print/fit-and-port-test.stl). Do the [test print checks](BUILD.md#test-print). For the slide lock, also print the two `latch-test-*.stl` files and do the [latch test](BUILD.md#latch-test).
2. Select a height. Do not mix shells and bases from different heights.

| Height | Files | Bottom cable bends |
|---|---|---|
| 125 mm | [`print/style-A/`](print/style-A) | 16 to 17 mm radius |
| 117 mm | [`print/style-A-117mm/`](print/style-A-117mm) | 8 to 9.5 mm radius, for thin cables only |

3. Print these parts in PCTG:

| Part | Quantity |
|---|---|
| One shell and the base with the same ending. See [the variants](#select-the-shell-and-base-files) | 1 each |
| For the cable bay only: `cable-exit-server.stl` or `cable-exit-everything.stl` from [`print/shared/`](print/shared) | 1 |
| One sled type from [`print/shared/`](print/shared): `sled-screws-2x.stl`, `sled-rivets-2x.stl` or `sled-snap-2x.stl` | 2 |
| For the snap sled only: `cap-for-snap-sled-2x.stl` | 2 |
| `accent-button-look-only.stl` or `accent-button-cap.stl` | 1 |

### Select the shell and base files
| Rear | Screws | Slide lock |
|---|---|---|
| Open | `shell.stl`, `base.stl` | `shell-slide.stl`, `base-slide.stl` |
| Short bay | `shell-shortbay.stl`, `base-shortbay.stl` | `shell-shortbay-slide.stl`, `base-shortbay-slide.stl` |
| Full bay | `shell-bay.stl`, `base-bay.stl` | `shell-bay-slide.stl`, `base-bay-slide.stl` |

The 125 mm shell and base print in about 13 hours with the open rear, 17 hours with the short bay, and 19 hours with the full bay.

Start with a 0.4 mm nozzle, 0.2 mm layers, 4 walls and 25 % gyroid infill. Print the snap caps at 100 % infill. You do not need supports. The files are already in print orientation.

## Assemble
1. Attach each board to its sled:
   - **Screws:** install four screws. Stop when the head touches the board.
   - **Rivets:** put four rivets through the board and the sled. Push the center pins in.
   - **Snap cap:** put the lower edge of the board under the two hooks. Lower the board onto the two pins. Push the cap down until the two arms click. To release it, bend the arms outward and lift the cap.
2. Lower the sleds into the grooves in the base. Put Pi 1 at **PRIMARY** and Pi 2 at **SECONDARY**. The chips face the name.
3. Connect the USB-C, HDMI and audio cables. Route them out of the rear.
4. For the look-only button, push it into the front hole. For the working button, install the switch and [connect the four leads](BUILD.md#front-button-in-two-phases).
5. Close the case:
   - **Open rear:** close the shell first. Then connect the USB and Ethernet cables.
   - **Cable bay:** connect all cables first. Put each cable in its place at the rear. Original: attach the cables to the post with straps. Other interiors: put a 2.5 mm cable tie through the openings in the guides, below the cables. Hold the cable exit with TOP up and its shoulders to the outside. Push it down over the cables, into the two grooves, until the dividers are in the recesses in the floor. If it stands about 10 mm too high, it is the wrong way round. Then close the shell.
6. Lock the shell:
   - **Screws:** lower the shell. Install the side screws.
   - **Slide lock, all interiors except Original:** hold the shell about 3.5 mm in front of its final position. Lower it to the base. Then push it back until it clicks.
   - **Slide lock, Original:** lower the shell until its front wall is in front of the two tall front posts. Push the shell back until the inner side of the front wall touches these posts. Lower the shell to the base. Make sure that the full line shows in front of the shell. Then pull the shell forward until it clicks.

To get to a microSD card, remove the shell. The card is at the open front.

## Temperature estimate
These values are calculated, not measured. They are for the 125 mm case, with or without the cable bay.

| Power per Pi | Room at 25 °C | Room at 30 °C |
|---|---|---|
| 3 W | 58 °C | 63 °C |
| 4 W | 66 °C | 71 °C |
| 6 W | 82 °C | 87 °C |

A Pi 4 slows down at about 80 °C. The estimate reaches that point at about 5.7 W per Pi in a 25 °C room. See [the method](BUILD.md#temperature-estimate).

Print the snap caps in PCTG. In a 25 °C room, they reach about 47 °C at 3 W and about 64 °C at full load. PLA softens at about 57 °C. See [the snap cap temperatures](BUILD.md#snap-cap-temperatures).

## Change the design
You need Python 3.12 and Node.js.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
npm ci --prefix web
```

Edit the parameters at the top of `case.py`. Then run these commands from the project folder:

```bash
.venv/bin/python engrave.py       # only for new lettering: makes engrave.json (needs the Gotham font)
.venv/bin/python case.py          # makes the STL and GLB files
.venv/bin/python check.py --all   # checks for collisions
.venv/bin/python check_cables.py  # checks cable routes and bend radii
.venv/bin/python check_variants.py # checks each lock, rear, height and mount, and the closing motion
.venv/bin/python check_snap.py    # checks that the board and cap go into the snap sled
.venv/bin/python make_project.py  # makes the Bambu Studio projects (macOS, Bambu Studio)
.venv/bin/python thermal.py       # calculates temperatures
.venv/bin/python thermal_cap.py   # calculates the temperatures of the snap caps
.venv/bin/python thermal_map.py   # calculates the temperatures for the Heat view (after thermal_cap.py)
.venv/bin/python air_flow.py      # calculates the air paths for the Heat view (after thermal_map.py)
.venv/bin/python web/pack.py      # builds the viewer
node web/make-plates.mjs check    # checks the print file of each plate (about 20 s)
.venv/bin/python plate_times.py   # slices each plate and writes the print times (macOS, Bambu Studio). Then run web/pack.py again
```

To test the viewer motion, load `web/motion-test.js` in the page and run `motionTest()`. It switches between all modes and lists each shell move.

GitHub Pages serves the `docs/` folder on `main`. A push updates the site.

## Files
| Path | Contents |
|---|---|
| `BUILD.md` | Dimensions, assumptions, wiring and print data |
| `case.py` | Parametric model |
| `engrave.py`, `engrave.json` | Lettering and icons on the parts |
| `print/`, `models/` | STL files and GLB models |
| `web/` | Viewer source |
| `docs/` | Built viewer and screenshots |

Styles B and C in `print/` and `models/` are earlier designs, kept for reference.

This project is not affiliated with Raspberry Pi or Pi-hole.
