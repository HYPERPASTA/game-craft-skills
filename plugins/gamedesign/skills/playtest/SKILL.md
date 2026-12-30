---
name: playtest
description: Plans and runs playtests and automated game tests - bots, rule simulations, telemetry, test sessions with people, reading feedback. Use before calling a game feature done or fun.
---

# Playtesting

Two different questions with different tools. **Does it work?** Automate it. **Is it good?** Only people can answer. Never report the second from the first: say "it runs and the rules hold", not "it is fun".

## What to automate

| Layer | How | Catches |
|---|---|---|
| Rules | pure functions, no rendering; unit tests and 1,000 simulated games | broken balance, impossible states |
| Step-through | a test hook that sets state and advances the clock by hand | timers, order of events, saves |
| Bot | random or scripted input for 10 minutes at high speed | crashes, soft locks, leaks, falling out of the world |
| Golden run | recorded inputs replayed with a fixed seed | changes in behaviour between versions |
| Screenshot | same camera, same seed, compare pictures | visual breakage |

To make this possible: keep rules apart from drawing, put all randomness behind one seeded generator, and let time be passed in instead of read from the system clock. Fast-forward breaks anything that waits on real time (network messages, held buttons): test those at real speed.

After a change, run the game for real at least once without any test helper. Helpers hide start-up bugs.

## Sessions with people

- **Five players per round** find most problems; three rounds of five with fixes between them beat one round of fifteen. Take new players each round: nobody can see a game for the first time twice.
- Give a goal, not instructions. Then stay silent. If you have to explain, write it down as a bug.
- Ask them to think aloud. Watch the hands and the face, not the screen.
- Afterwards ask what happened, not what they want: "What were you trying to do there?", "What did you think that was?", "What would you tell a friend this game is?" Suggestions from players point at a real problem and usually at the wrong fix.

## What to record

Per section: time, deaths and where, retries, where they quit. Per session: first minute with nothing happening, first time they laugh or lean in. Keep telemetry to a few events with position and time; tell players that it is recorded.

## Reading results

1. One line per problem: what happened, how many of the players, how bad (stops play, slows it, annoys).
2. Sort by number of players times severity. Fix the top three. Ignore taste differences that only one player mentioned.
3. Check it against the design page: a "problem" that is the intended difficulty stays, but the game must then make its cause clear.
4. Test again. A fix that was not retested is a guess.

## Signals

- Players miss something you find obvious: it is not readable. Size, contrast, sound, position.
- They do the same wrong thing: the game taught them that. Find where.
- They ask "what do I do now?": goal or feedback is missing, not a tutorial text.
- They are silent and tense: good. They look at their phone: pacing.
