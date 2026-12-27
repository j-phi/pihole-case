# Guide posts for the slide-lock cover

Status: approved by the user on 2026-12-26. Not print-tested.

## Problem
The cover is difficult to put down in the correct position. It must land 3.1 to 3.8 mm behind its locked position. This window is 0.7 mm long. If the cover is too far forward, it stops on top of the hooks, about 8 mm too high. No part guides it from front to rear.

## Goals
- The user can find the position by feel: rest the cover against the posts, lower it, then pull it forward.
- The guide starts at least 30 mm before the cover touches the base.
- The latch test has the same guides, so the user can try them first.

## Limits
- The lock passed its print test. Do not change the click, the wedge faces, the hook grip or the slide distance.
- Change only the base. A shell or test clip that is already printed must fit.
- The posts must print without supports. They must not touch the boards, sleds, cables, plugs or cable exit.

## Approaches
1. **Tall guide hooks (selected).** The first and last hook on each side become posts. The front face of each cover ledge slides down the rear face of the post.
2. **Sloped edges only.** Simple to print, but it helps only in the last millimeters.
3. **Alignment marks.** Almost no work, but the cover hides them when you look down.

## Design
- **Posts:** 40 mm high, 4.8 mm wide. The rear face is in line with the rear face of the hook. The top 6 mm slopes forward 3.2 mm, so the post catches a cover that is too far forward. The outer top edge slopes in, to catch a wall.
- **Strength:** the post is 5.65 mm deep at the hook and becomes thinner to the top. The full depth is at the plate end, where the layers have the most load.
- **Hook slope:** the front top edge of each hook slopes 1 mm. The cover can be 0.2 mm too far back. Then a rail of the cover touches the second hook, and this slope moves the cover into position. The wedge rails do not change.
- **Latch test:** the rear hook on each side becomes a post. It is 36 mm high, because the clip has 42 mm walls. The front hook stays short, because a tall one would stop the clip from the rear also.
- **Screw lock and first base version:** no change.

## Checks
`check_variants.py` tests each slide-lock combination:
- The posts stop the cover at 3.0 mm or more behind the locked position, from 30 mm up until the hooks take over.
- A cover that rests against the posts goes down to the base with no contact.
- A cover that is fully back touches the slope of the hook, not its flat top.

`check_cables.py` tests the posts against all cables and plugs.

## Addition: landing line (approved 2026-12-27)
The posts do not show the user where to put the cover. Three options were tested in the model:
1. **Rear guides:** they fit, but they decrease the play by only 0.2 mm. The front sled posts already stop a cover that is too far back.
2. **Ridge with slots:** the ledges are inside the cover, so the user cannot see which slot they go into. A solid ridge 36 mm high also covers about half of the side intake vents.
3. **Line at the front edge (selected).** The user can see it when the cover comes down.

- The line is 0.8 mm wide. Its rear edge is where the front of the cover lands at 3.1 mm. The full line shows when the position is correct.
- The text is shorter (SLIDE TO LOCK), so the line has space at each front corner.
- `check_variants.py` tests the position of the line and its distance to the text.
