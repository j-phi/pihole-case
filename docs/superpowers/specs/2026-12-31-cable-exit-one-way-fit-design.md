# Cable exit that fits one way only

Status: approved 31 December 2026

## Why
A test user put the cable exit in upside down and backwards. The base accepts the exit in all four orientations. In two of the three wrong orientations, the cover also closes.

## Goals
- A person without instructions installs the exit correctly.
- A wrong orientation is obvious before the cover goes on.
- The base shows where the exit goes before the person picks it up.

## Not in this change
- The cover, the lock and the four corner posts do not change.
- The cable channels do not change size or position.

## Approaches
| Approach | For | Against |
|---|---|---|
| Labels only | Smallest change | People read labels after the error |
| Shape only | Prevents the error | Does not explain the error |
| **Shape, floor recesses and a small label (selected)** | Prevents the error, and shows the correct position first | Changes the base and the exit |

## Design
1. **Shoulders.** The outside face of the exit gets a shoulder at each end, on the top 10 mm. The thin wall behind each groove is 10 mm lower, and the shoulder rests on it. The inside face stays flat for the print bed.
2. **Floor recesses** (idea from the user). The floor gets a 0.8 mm deep recess for each divider and each end of the exit. The dividers are 0.8 mm longer. The gap is 0.25 mm on each side. The recesses show that the dividers point down. They also hold the ends of the thin dividers.
3. **Label.** TOP is on the top edge of the exit, in the lettering of PRIMARY and SECONDARY. The closed cover hides it.

The recesses alone are not sufficient. Their pattern is the same from both sides, and a wrong exit stands only 0.6 mm too high.

## Check on the Aqueduct model (125 mm, full bay, Everything exit)
| Orientation | Height above the correct position |
|---|---|
| Correct | 0 mm. No contact with the cover |
| Backwards | 10 mm |
| Upside down | 15 mm |
| Upside down and backwards | 25 mm |

Limit: the cover can still close over an exit that is backwards. The person must see that the exit stands 10 mm too high.

## Scope
- All bases with a cable bay in the four new interiors, both heights, both locks.
- All exits for these interiors. The One bundle exit gets feet only where it touches the floor.
- Original: the same solution. Its posts are lower, so a wrong position is 8.5 mm or more too high.
- New exits do not fit bases from before this change.

## Pass test
- Each exit in each base: correct orientation has no contact. Each wrong orientation stops 8 mm or more too high.
- All existing model, cable and cable tie checks pass. All changed plates slice without a warning.
- The corner lock test has the new exit and base (decision of the user: no separate test). Give it to a person without instructions. The exit must go in correctly the first time.

## Left to the builder
Edge rounding, the shape of the shoulder in each style, and the exact position of the label.
