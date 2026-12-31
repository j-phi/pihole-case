# Run: all settings for the four new interiors

Goal: Soft, Aqueduct, Bridge and Brutalist work with every setting. The page loads the correct model in every mode.

## Decisions
- 48 bases: 4 styles x 2 heights x 3 rears (open, short, full) x 2 locks. The board mount and the front button do not change the base.
- Slide lock: 6 new covers (2 heights x 3 rears), the same for all styles. The cover drops 3.5 mm in front and you push it back.
- Screw lock: the original screw covers. The base has guide posts at the front, a lip, and screw bosses. It has no hooks.
- Open rear with the slide lock: the wall behind the towers is on the base. On the cover it would hit the rear tower on the way down.
- The page has Aqueduct (default settings) inside. It loads other shapes from `docs/shapes/` when you select them.
- "First version" of the base stays for Original only.

- Names on the supports (front of the front ones, back of the rear ones) and a stacked mark on the floor of the cable bay. New interiors only.
- Third cable exit "bundle": one arch, a different one for each style. New interiors only: in Original the strap post is in the way.
- The open rear has a floor channel and one guide for each board, so that a cable tie can hold the cables.
- User (27 Dec): commit and push to main when each phase is done. Use parallel agents, Sonnet for execution.
- User (27 Dec): the mark in the cable bay has no word CASE. "TAU" uses the lettering of PRIMARY and SECONDARY. The mark stays centred. The underside keeps "TAU CASE".
- User (27 Dec): all curves in the lettering and in the mark must be smooth. `engrave.py` uses the true curves, with an error of 0.003 mm or less. This changes every part with lettering, also in Original: slice all plates again.

## Phases
1. [x] Model takes height, rear and lock (`interior.py`), names, mark, bundle exit
2. [x] `check_interiors.py`: every variant. Commit, push
3. [x] Page loads the correct shapes in every mode (Sonnet agent: `web/`). Commit, push
4. [x] Plates and times (Sonnet agent: `plate_times.py`). Commit, push
5. [x] Cable tie option in every configuration. Commit, push
6. [x] Remaining artifacts: support foot, stripes, Brutalist shadow lines (now one outline round tower and support), front lip, foot of the side hook. New mark and smooth lettering. Commit, push
7. [x] Slider directly below Explode, 0 to 100 %. Commit, push

## State (27 Dec 2026)
All phases are complete. All 48 models, 112 cable checks and 291 plates are good.
The corner lock passed its print test on 31 December 2026 (plate 1 in the viewer). Open: the two hooks on the long sides, the snap mount, the front button, the cable bay and the full case are not print-tested.

## Fix (30 Dec 2026): the cable exits started in the air
Bambu Studio showed "floating cantilever" for the exit in the corner lock test. The thin bars between the channels did not touch the print bed, and the bundle exits had a thin rim in the air.
Now the inside face (on the bed) is flat, its mouths are smaller, and the line round the bundle arch is on the outside only. `plate_times.py` shows all Bambu Studio warnings.
The Original exits and the clip of the latch test had the same type of fault, and are correct now. All 291 plates slice without a warning. The corner lock test is plate 1 in the viewer.

## Change (31 Dec 2026): the cable exit fits one way only
A test user put the exit in upside down and backwards. Design: `docs/superpowers/specs/2026-12-31-cable-exit-one-way-fit-design.md`.
The exit has two shoulders, longer dividers and the word TOP. The bases with a cable bay have lower walls behind the grooves and recesses in the floor. This is in all five interiors and in the corner lock test. The covers did not change.
A wrong position stops 9.8, 15 or 25 mm too high in the new interiors, and 8.5 mm or more in Original. Open: test in print, with a person who has no instructions.

All 225 changed plates are sliced again without a warning. The bases with a cable bay print about 3 to 5 min longer.

## Change (31 Dec 2026): Aqueduct corner posts are buttresses
The user asked for corner posts that match the sled supports. They replace the plain posts in Aqueduct only.
- The inner edge has the curve of the front sled support. At the rear it is turned round. All four posts are 42.8 mm high, level with the bar between the second and the third row of windows.
- Each post has one window. The rear window is beside the pocket for the hook. The rear foot stays clear of the tie channel.
- The outer faces, the lead-in at the top and the hook pockets did not change. The shells did not change. The shell has its final play from 30 mm above the base (before: 24 mm).
- The corner lock test has a cover of 46 mm, because the posts are higher than the first cover (42 mm).
- Page: in Explode, the sleds go up 60 mm before they move sideways, and the cable exit leaves its grooves before it moves to the rear. The Shell buttons work in Explode, and Explode always starts with On.
Open: the new posts are not tested in print.

## Print files made by the page (31 Dec 2026)
- User: build it, and remove the files in `print/plates` when every option matches.
- [x] `web/plates.js`, `web/make-plates.mjs`, part choices and downloads in Print plates
- [x] Compared with all 179 old files: same settings and parts, positions within 0.006 mm, volumes within 0.02 %
- [x] Browser files are byte-identical to the files of `make-plates.mjs`
- [x] All 291 plates sliced again from the new files: no warnings
- [x] Independent review: 9 findings in the screen and the docs, all corrected. `print/plates` removed
