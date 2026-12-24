# Pi-hole Case

A fanless, 3D-printable case for two Raspberry Pi 4 Model B boards. All ports stay usable at the same time.

**[Open the interactive viewer](https://j-phi.github.io/pihole-case/)**

![The closed case on a desk next to a monitor](docs/img/hero.jpg)

> **Status: not printed yet.** The model passes its fit, cable and clearance checks in software. Print the test part first.

## Features
- Two Pi 4 boards stand on edge. Each board is on its own sled, so you can remove one while the other runs.
- Vents at the bottom and top move air without a fan.
- Nothing touches the heat sinks. The model reserves 8 mm for them and at least 14 mm to the next part.
- The front button can be a working power button or a look-only cap. The same shell fits both.
- Two heights: 125 mm (default) and 117 mm.
- You can hold the boards with screws, push rivets or a printed snap cap. There is no glue and there are no inserts.

## Screenshots

| Wiring | Exploded |
|---|---|
| ![See-through case with cables connected](docs/img/wiring.jpg) | <img src="docs/img/explode.jpg" alt="Exploded view of the shell, boards, sleds and base" width="330"> |

| Bottom ports | Button wiring |
|---|---|
| ![USB-C, HDMI and audio cables below the board](docs/img/bottom-ports.jpg) | ![Button switch and its four wires to the GPIO headers](docs/img/button-wiring.jpg) |

## Use the viewer
![The viewer and its controls](docs/img/viewer.jpg)

- Drag to rotate. Scroll to zoom.
- **Explode** opens the case. Click it again to close the case.
- **Board mount** changes how the boards are held. The model takes the sleds out and puts the new ones in.
- **Wiring** connects the cables. Use the checkboxes to select cables.
- **Height** changes between 125 mm and 117 mm.
- **Filament** changes the material and color of each part.
- **Render quality** and **Setting** change the detail and the room.
- With the USB-C power connected in **Wiring**, click the front button to turn the Pis on and off.

To use the viewer offline, download [`docs/index.html`](docs/index.html) and open it in a browser.

## What you need
- PCTG filament, about 230 g or less
- M2.5 x 8 mm machine screws with a flat underside, head diameter 5 mm maximum: 10 for the screw mount, 2 for the other mounts
- For the rivet mount only: 8 Essentra SR-2655 nylon snap rivets (hole 2.7 to 2.8 mm, grip 3.4 to 4.3 mm)
- 2 Raspberry Pi 4 Model B boards with heat sinks 8 mm high or less
- For the working button only: 1 C&K 8225SHZBE switch and 4 female jumper leads, about 150 mm long

## Select a board mount
![The same board held by four screws, push rivets and a snap cap](docs/img/mounts.jpg)

| Mount | For each board | Advantages | Disadvantages |
|---|---|---|---|
| **Four screws** | 4 screws | Strongest. Comes apart cleanly. | More screws to buy. |
| **Push rivets** | 4 rivets | Fast. No tools to install. | A small amount of play. The rivets wear. |
| **Snap cap** | 1 printed cap | No hardware. Fast board changes. | If an arm breaks, you must print the sled again. |

The rivet and snap mounts are not tested in print. The three sleds fit the same base and shell, so you can change the mount later.

The snap sled has two pins that only locate the board. Lips on the two edges opposite the ports take the force when you push a plug in. Two hooks hold the lower edge. When you pull a rear plug out, the pins and the friction of the cap take the force.

## Print
1. Print [`fit-and-port-test.stl`](print/test-print/fit-and-port-test.stl). Do the [test print checks](BUILD.md#test-print).
2. Select a height. Do not mix shells and bases from different heights.

| Height | Files | Bottom cable bends |
|---|---|---|
| 125 mm | [`print/style-A/`](print/style-A) | 16 to 17 mm radius |
| 117 mm | [`print/style-A-117mm/`](print/style-A-117mm) | 8 to 9.5 mm radius, for thin cables only |

3. Print these parts in PCTG:

| Part | Quantity |
|---|---|
| `shell.stl` | 1 |
| `base.stl` | 1 |
| One sled type from [`print/shared/`](print/shared): `sled-screws-2x.stl`, `sled-rivets-2x.stl` or `sled-snap-2x.stl` | 2 |
| For the snap sled only: `cap-for-snap-sled-2x.stl` | 2 |
| `accent-button-look-only.stl` or `accent-button-cap.stl` | 1 |

Start with a 0.4 mm nozzle, 0.2 mm layers, 4 walls and 25 % gyroid infill. Print the snap caps at 100 % infill. You do not need supports. The files are already in print orientation.

## Assemble
1. Attach each board to its sled:
   - **Screws:** install four screws. Stop when the head touches the board.
   - **Rivets:** put four rivets through the board and the sled. Push the center pins in.
   - **Snap cap:** put the lower edge of the board under the two hooks. Lower the board onto the two pins. Push the cap down until the two arms click. To release it, bend the arms outward and lift the cap.
2. Lower the sleds into the grooves in the base.
3. Connect the USB-C, HDMI and audio cables. Route them out of the rear.
4. For the look-only button, push it into the front hole. For the working button, install the switch and [connect the four leads](BUILD.md#front-button-in-two-phases).
5. Lower the shell. Install the two side screws.
6. Connect the USB and Ethernet cables.

To get to a microSD card, remove the shell. The card is at the open front.

## Temperature estimate
These values are calculated, not measured. They are for the 125 mm case.

| Power per Pi | Room at 25 °C | Room at 30 °C |
|---|---|---|
| 3 W | 58 °C | 63 °C |
| 4 W | 66 °C | 71 °C |
| 6 W | 82 °C | 87 °C |

A Pi 4 slows down at about 80 °C. The estimate reaches that point at about 5.7 W per Pi in a 25 °C room. See [the method](BUILD.md#temperature-estimate).

## Change the design
You need Python 3.12 and Node.js.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
npm ci --prefix web
```

Edit the parameters at the top of `case.py`. Then run these commands from the project folder:

```bash
.venv/bin/python case.py          # makes the STL and GLB files
.venv/bin/python check.py --all   # checks for collisions
.venv/bin/python check_cables.py  # checks cable routes and bend radii
.venv/bin/python check_snap.py    # checks that the board and cap go into the snap sled
.venv/bin/python thermal.py       # calculates temperatures
.venv/bin/python web/pack.py      # builds the viewer
```

GitHub Pages serves the `docs/` folder on `main`. A push updates the site.

## Files
| Path | Contents |
|---|---|
| `BUILD.md` | Dimensions, assumptions, wiring and print data |
| `case.py` | Parametric model |
| `print/`, `models/` | STL files and GLB models |
| `web/` | Viewer source |
| `docs/` | Built viewer and screenshots |

Styles B and C in `print/` and `models/` are earlier designs, kept for reference.

This project is not affiliated with Raspberry Pi or Pi-hole.
