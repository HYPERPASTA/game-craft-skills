---
name: game-concept
description: Turns a game idea into a one-page design with core loop, pillars, scope and the riskiest thing to prototype first. Use when starting a game, pitching one, or when scope grows.
---

# From idea to a buildable game

Output one page, not a design document. Ask at most three questions, and only ones whose answer changes what gets built first (platform, players, session length). Assume the rest and write the assumptions down.

## The page (`DESIGN.md` in the project)

1. **One sentence**: who the player is, what they do most, why it is hard. "You are X who does Y, but Z."
2. **Core loop**: the 10 to 60 seconds that repeat. Verb, challenge, reward, reason to repeat. If it is not fun with boxes and no art, more content will not fix it.
3. **Three pillars**, each with one thing it rules out. A pillar that rules nothing out is decoration. Example: "everything is done by hand" rules out menus that do the task.
4. **Feeling**: pick at most two: mastery, discovery, fellowship, expression, tension, story, calm, fantasy. Every feature must serve one of them.
5. **Hard rules from the user**: their words, as a list. Check every later change against it. These are never traded away for convenience.
6. **Scope table**: each content type, the count, the hours per item. Multiply. Then cut until it fits half the time available; the other half goes to finishing.
7. **Not in the game**: the cut list, so cut ideas stop coming back.

## Build order

1. **The riskiest assumption first**, as a throwaway prototype of one day or less. Usually: is the core verb fun, does the tech work (netcode, physics, generation), can the content be made fast enough.
2. **Vertical slice**: one of everything at final quality. Only now are the per-item hours known. Update the scope table.
3. **Content**, in the order the player meets it.
4. **Finish**: onboarding, settings, saves, performance, sound. Budget at least 30% of the whole.

## Scope signals

- A feature needs a second new system to work: it is two features.
- "And also" in a sentence about the core loop: split, pick one.
- Multiplayer, saves, procedural worlds, user content, mobile: each is a multiplier (about 1.5 to 3 times), not an addition. Name it when one appears.
- Inspiration from other games: take the *handling idea*, never names, art, text or levels.

## When the user adds an idea

Place it: which pillar and feeling does it serve, what does it cost, what gets cut for it. If it serves none, say so once, briefly, then do what they decide. Write the decision into the page.
