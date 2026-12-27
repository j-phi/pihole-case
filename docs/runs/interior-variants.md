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

## Phases
1. [x] Model takes height, rear and lock (`interior.py`), names, mark, bundle exit
2. [x] `check_interiors.py`: every variant. Commit, push
3. [x] Page loads the correct shapes in every mode (Sonnet agent: `web/`). Commit, push
4. [ ] Plates and times (Sonnet agent: `plate_times.py`). Commit, push
5. [x] Cable tie option in every configuration. Commit, push
6. [ ] Remaining artifacts: corner of the support foot, stripes in the shading. Commit, push
7. [ ] Slider directly below Explode, 0 to 100 %. Commit, push
