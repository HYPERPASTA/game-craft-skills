---
name: game-balance
description: Tunes game numbers - damage, health, costs, XP curves, drop rates, economy sources and sinks, difficulty. Use when a game is too easy, too hard, grindy, or an economy inflates.
---

# Balance

Numbers live in one data table or file, never spread through code. First job if they are not: move them. Then tune there.

Tables without mental arithmetic: `python "${CLAUDE_SKILL_DIR}/scripts/balance.py" --help` (`curve`, `ttk`, `drop`). Use it instead of calculating in your head.

## Method

1. **Pick the anchor.** One number everything else is measured in: seconds of play. Time to kill, time to earn, time to finish a level.
2. **Set targets in seconds first**, then derive health, damage and prices from them.
3. **Change by a factor of 2**, not 10%, until the direction is clearly wrong; then halve the step. Players cannot feel 10%.
4. **One knob per test.** Write down the expected effect before testing.
5. **Simulate what can be simulated** (economy, fights, drop luck) with 1,000 runs in a script. Playtest what cannot (feel, clarity).

## Curves

| Shape | Formula | Use | Danger |
|---|---|---|---|
| Linear | `a + b*n` | early levels, prices of basics | late game trivial |
| Polynomial | `a * n^p`, p 1.5 to 2.5 | XP per level, RPG stats | slow middle |
| Exponential | `a * r^n`, r 1.07 to 1.15 | idle games, upgrade costs | walls: check time per level |
| S-curve | logistic | skill effects with a cap | flat ends feel dead |

Income must grow more slowly than cost, so that time per step rises gently: 10 to 20% longer per step is a good start. If time per step ever falls, players skip content; if it doubles, they leave.

## Economy

List every **source** and every **sink** per resource. Sinks must be slightly larger than sources over a session. A resource with no sink inflates; one with no source is a wall. Match their growth: a source without a cap needs an exponential or competitive sink. One currency per decision the player makes; more than three currencies hides bad balance.

## Fights

- Time to kill decides the genre feel: under 0.5 s is twitch, 1 to 3 s is tactical, above 5 s feels like a sponge unless the enemy has phases.
- Balance options against each other by *situations* and not by raw DPS: each option should be best somewhere. If one is never chosen, raise it by 2 times, not by 5%.
- Enemies teach: the first of a kind appears alone, then with others, then in a hard place.

## Chance

- Show players odds that match their intuition: true randomness feels unfair. Use a shuffled bag, or a pity counter that raises the chance after each miss.
- A 2% drop needs 35 tries for a 50% chance and 228 for 99%: check the worst case in play time, not the average.
- Never let chance decide a loss the player could not have prevented.

## Difficulty

Target about 2 to 4 retries on a hard part, 0 to 1 on a normal part. Give help quietly after repeated failure (more health drops, a hint), and name difficulty settings by what they change. Report every change as a table: knob, old, new, measured effect.
