---
name: level-design
description: Designs, blocks out, generates or reviews game levels and worlds - layout, pacing, guidance, metrics, procedural generation. Use when building a level, map, dungeon or open area.
---

# Level design

Build in grey boxes first. Art on a layout that is not fun is wasted twice: once made, once thrown away.

## Metrics before layout

Write the numbers of this game's player into a table and build everything from multiples of them:

| Metric | Why |
|---|---|
| Height, width, eye height | doors, corridors, cover |
| Walk and run speed | distances are *seconds*, not metres |
| Jump height and length, standing and running | gaps: safe is 70%, hard is 90% |
| Step and slope limits | what counts as a wall |
| Weapon, sight and hearing ranges | room sizes, encounter spacing |

Corridors at least 1.5 times the player width (3 times when players pass each other), doors 1.2 times the height. Third-person cameras need about 2 times the space of first person.

## Teach in four beats

1. **Introduce** the idea where failing costs nothing.
2. **Develop** it with a small complication.
3. **Twist** it: combine with an older idea, or reverse it.
4. **Conclude** with a test that proves mastery, then move on.

One new idea per beat. A level that needs text to explain it needs another first beat.

## Guidance without markers

- **Landmark** visible from far away as the goal; show it again after every confusing part.
- **Light and contrast** pull the eye: the way on is brighter, warmer or moving.
- **Lines** (pipes, rails, cracks, flying birds) point along the path.
- **Openings frame the next goal** when the player comes through them.
- **Breadcrumbs** (pickups) only where the above fail.

Give a view of an area before the player enters it, so they can plan.

## Pacing

Draw intensity over time before building. Alternate: fight or challenge, then rest, then exploration or story. Peaks get higher towards the end; rest follows every peak. 30 to 90 seconds without a decision is a dead stretch: shorten it or put something in it.

Critical path first, and it must be clear. Optional areas branch off and come back (loops beat dead ends), with a reward that fits the detour. One-way drops and doors that open from the other side turn a long path into a short return.

## Levels as data, checked by code

Keep the layout in data (grid, graph or list of pieces). Then verify with a search that uses the real movement metrics, instead of judging by eye:

- every required place can be reached from the start, and the exit from every place the player can get into (no soft locks)
- keys come before their locks
- no gap is wider than the jump, no required route passes through an enemy's unavoidable hit

**Generated levels**: generate, validate, repair or throw away. Fix the seed and keep it in bug reports. Hand-made pieces arranged by rules give better results than pure noise. Guarantee the critical path first and decorate afterwards.

## Review

Play it start to end with a timer. Note where you looked at the wrong place, waited, or went back. Fix the top three and play again.
