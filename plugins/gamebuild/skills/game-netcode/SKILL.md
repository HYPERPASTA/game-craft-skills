---
name: game-netcode
description: Designs and debugs multiplayer game networking - prediction, reconciliation, interpolation, rollback, lag compensation, desync, bandwidth. Use for online play, co-op, rubber-banding or lag.
---

# Multiplayer networking

Choose the model before writing code. Changing it later means rewriting the game.

| Model | Sends | Fits | Price |
|---|---|---|---|
| Host or server authority with snapshots | state, 10 to 30 times per second | co-op, shooters, most games | bandwidth grows with objects |
| The same plus client prediction | inputs up, state down | anything where your own lag would be felt | reconciliation code |
| Deterministic lockstep | inputs only | strategy with thousands of units | every machine must compute bit-identical results |
| Rollback | inputs only, re-simulates on late input | fighting games, 2 to 8 players | simulation must be savable and fast |
| Relay of events | events | turn-based, slow co-op | no fast action |

For co-op among friends: one player hosts with authority, the others predict only their own movement. Cheating matters little, feel matters a lot.

## The parts that are always needed

1. **Fixed simulation tick** (30 or 60 per second), with tick numbers in every message. Network send rate can be lower than the tick rate.
2. **Inputs carry a sequence number.** The server answers with the last number it processed.
3. **Prediction**: apply your own input at once. When the server state arrives, set it, then replay the inputs not yet confirmed. Small errors are smoothed in the *drawn* position only (remove about 10 to 15% of the error per frame); the simulation snaps.
4. **Interpolation for everyone else**: draw them about 2 send intervals in the past (100 ms at 20 per second), between two known states. Extrapolate for at most about 250 ms, then freeze.
5. **Jitter buffer** for inputs on the server: about 2 to 5 ticks, adapting.
6. **Lag compensation** for hits: the server rewinds targets to the time the shooter saw, with a cap of about 200 ms.
7. **Things that cannot be undone** (death, pickups, score) wait for the server. Show a predicted effect meanwhile.

## Bandwidth

- Budget first: for example 64 to 256 kbit/s per player. Then decide what fits.
- Quantise: position to mm or cm in a bounded range, rotation as the smallest three quaternion parts with 9 to 15 bits each.
- Send changes relative to the last state the receiver confirmed.
- Priority accumulator: each object gains priority every tick, the highest go into the packet, and only those that were sent are reset. Nothing starves.
- Only what is relevant to this player (distance, visibility).

## Transport

Fast state needs unreliable, unordered delivery: UDP, WebRTC data channels with `ordered: false, maxRetransmits: 0`, or WebTransport datagrams. WebSocket is TCP: one lost packet stalls everything behind it, which is fine for turn-based or slow co-op and bad for action. Reliable messages (chat, events) go on a separate ordered channel. Keep packets below about 1,200 bytes.

## Test under bad conditions, always

Never test only on one machine. Simulate 100 ms delay, 20 ms jitter and 2% loss (Clumsy on Windows, `tc netem` on Linux, or a delay queue in your own send function), then 300 ms and 10%. Run two clients side by side and record both.

## Symptoms

| Looks like | Cause |
|---|---|
| Own character snaps back | prediction and server differ: different step size, or input applied in a different tick |
| Others stutter | interpolation buffer too short, or drawn straight from packets |
| Others slide past walls | extrapolating too long |
| "I hit him!" | no lag compensation, or the wrong rewind time |
| Slow drift apart | state that is never sent again, floating point differences, random numbers not shared |
| Fine locally, broken online | order and timing assumptions: add the delay simulation |

## Safety

The server checks every input for what is possible (speed, cooldowns, line of sight). Never trust a client's position, hit or timer. Limit message size and rate per client. Never run anything that arrives as data.
