---
name: frame-perf
description: Finds why a game or renderer is slow or stutters, and fixes the real bottleneck. Use for low FPS, frame spikes, hitches, frame pacing, PresentMon logs or GPU and CPU budgets.
---

# Frame performance

Work in milliseconds, not FPS. 60 to 55 FPS is 1.5 ms; 30 to 25 FPS is 6.7 ms.

## Measure

Log at least 30 s of the same route twice; the difference between the two runs is your noise, and smaller gains are not gains. Close other programs, turn off v-sync and frame caps, warm the caches with one lap first.

PresentMon log: `python "${CLAUDE_SKILL_DIR}/scripts/frametime.py" log.csv [after.csv]`. It reads v1 and v2 column names and prints average, 1% low, spikes, uneven pacing, and whether the CPU or the GPU limits. Do not read the CSV into the conversation.

## Which side limits

| Test | Faster | Same |
|---|---|---|
| Render at 50% scale | GPU: pixels | CPU, or GPU geometry |
| Empty view (look at the sky) | GPU, or CPU draw submission | game logic |
| Pause the simulation | game logic | rendering |

Never optimise the other side. Generated frames (DLSS or FSR frame generation) hide a CPU limit: count real frames only.

## Averages low

- **GPU pixels**: overdraw, transparent layers, full-resolution post effects, shadow resolution, ray counts. Lower one effect at a time and write down the ms.
- **GPU geometry**: triangles below 2 px, missing LODs, shadow passes drawing everything again.
- **CPU submission**: too many draws or state changes. Batch by material, instance, move culling to the GPU.
- **CPU logic**: profile, take the top item, ask whether it must run every frame, for every object, at this distance.

## Average fine, but it stutters

| Pattern | Cause | Fix |
|---|---|---|
| Spike the first time something appears | shader or pipeline compile | precompile during loading; show every material once off screen |
| Spike at regular intervals | garbage collection, autosave, timers | no allocation per frame, pooling, spread the work |
| Spike when moving to a new area | streaming, uploads | budget the upload per frame (1 to 2 ms), load earlier |
| Even average, feels jerky | physics tick without interpolation, uneven waits | interpolate, fixed step, a limiter just below the refresh rate |
| Slowly worse | leak: targets, materials, listeners | count live resources each minute |
| Worse when hot, or on battery | throttling | log clock speeds next to the frame time |

## Budget to start from at 60 FPS (16.6 ms, keep 1.5 ms free)

GPU: geometry and depth 2, shadows 2, lighting and GI 4 to 5, transparent 1.5, post and upscaling 2 to 3. CPU main thread: game 4, animation and physics 3, culling and submission 4.

## Rules

One change, one measurement. Keep a table (change, before, after, picture same or not). Undo what does not help. Lossless fixes come first; anything that lowers quality is offered as a setting and named as such.
