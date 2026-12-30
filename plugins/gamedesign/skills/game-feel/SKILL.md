---
name: game-feel
description: Improves how a game feels to control - input response, movement, jumping, camera, hit feedback, screen shake, juice. Use when controls feel floaty, stiff, laggy, weak or unresponsive.
---

# Game feel

Feel is the first 100 ms after an input. Fix response first, feedback second, polish third.

## Response

- Read input, simulate and draw in the same frame. Something visible must change in the frame after the press: start the animation or sound now, even if the action lands later.
- Fixed simulation step with interpolation for drawing. Uneven steps feel like lag even at a high frame rate.
- Never smooth the player's own input over time. Smooth the camera instead.
- Stick dead zone: radial, about 0.15 to 0.25, then rescale so movement starts at 0. Offer the value as a setting.

## Forgiveness (players call this "tight")

| Trick | Value | Effect |
|---|---|---|
| Coyote time | 80 to 120 ms after leaving a ledge | the jump still works |
| Jump buffer | 100 to 150 ms before landing | early presses count |
| Variable jump | cut upward speed to about 40% on release | short and long jumps |
| Faster fall | gravity 1.5 to 2 times on the way down | not floaty |
| Apex hang | gravity about half near the top, when held | time to aim |
| Corner correction | nudge up to about 4 px or 10 cm around edges | no stuck corners |
| Generous hits | player hurtbox smaller, pickups larger than they look | fair |
| Input buffer for attacks | 100 to 200 ms | combos work |

Movement: reach top speed in 50 to 150 ms, stop in 30 to 100 ms. Slower reads as heavy or icy. Turning around should be faster than starting.

## Feedback, in order of value for cost

1. **Sound**, in the same frame, with 3 to 5 variants and slight pitch change.
2. **Animation on the object itself**: squash and stretch (keep volume), flash, recoil. Anticipation is short for the player (under 100 ms) and long for enemies (300 to 600 ms, it is their telegraph).
3. **Hit stop**: freeze attacker and target for 50 to 100 ms on strong hits only.
4. **Particles and marks** that stay for a while.
5. **Camera**: shake as a decaying *trauma* value, squared, driven by noise and not by random jumps; rotation under 3 degrees. Always a setting, and off for small events.
6. **Controller rumble**: short and distinct per event.

If everything shakes, nothing does. Scale feedback with importance: three levels are enough.

## Camera

Follow with damping (critically damped spring, about 0.15 to 0.3 s), look ahead in the movement direction, keep a dead zone for small moves, never go through walls (shorten the arm, then fade the blocker). Vertical movement follows more slowly than horizontal. Speed can be shown with field of view: plus 5 to 10 degrees, eased.

## Check

Record 60 FPS video and count frames from press to first visible change: 3 or fewer feels instant, more than 6 feels laggy. Test at a low frame rate and with a controller. Say plainly that this checks response, not fun: only a person can judge how it feels.
