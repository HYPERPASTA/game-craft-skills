---
name: game-ui
description: Designs game HUDs, menus, onboarding, settings and accessibility - text size, subtitles, remapping, colour-blind safety, flashing limits. Use when building or reviewing game interface.
---

# Game interface

The best HUD element is the one the world shows by itself. Before adding anything to the screen, ask whether the game can show it in the world (a gauge on the machine, a limp, a sound) or only when it changes.

## HUD

- Rank information: needed every second (centre of view, or in the world), every minute (screen edge), sometimes (menu). Most first drafts put everything at rank one.
- Elements appear when their value changes and fade after a few seconds.
- Keep the centre third of the screen free. Keep 5% safe margin on TVs, and respect phone notches.
- Shape and position carry the meaning; colour only supports it. Never colour alone.
- Scale with the screen height, never fixed pixels. Check at 720p and at 4K.

## Text

| Screen | Minimum default size at 1080p |
|---|---|
| Console or TV | 26 px |
| PC, VR | 18 px |
| Mobile | 18 px at 100 DPI, scaled with density |

Double these at 4K. Let players scale text to 200%. Sentence case and not all capitals for running text, line spacing 1.5, at most about 80 characters per line. Contrast at least 4.5:1; over the game world use an outline or a dark plate.

## Subtitles and sound

Subtitles for all important speech, speaker names, at most two lines, background plate with adjustable opacity; make the first-start default "on". Important sounds also get a visual cue (direction marker, flash at the edge). Separate volume sliders for music, effects and speech.

## Controls

Full remapping on every device. Hold actions can be switched to toggle. No rapid button mashing without an option. Sensitivity, inverted axes and dead zones are settings. Show button pictures for the device in use, and change them the moment the player switches.

## Seeing

- Colour-blind safety: pairs that fail are red with green, green with brown, blue with purple. Add shape, pattern or text; offer palettes instead of a filter over the whole screen.
- Flashing: never more than 3 flashes per second over more than about 20% of the screen; saturated red is the most dangerous. Offer reduced flashes and reduced camera shake.
- Motion sickness: field of view slider (90 to 110 on PC), head bob off, motion blur off, a fixed dot or crosshair.

## Menus

Start to playing in at most three presses. Pause works everywhere, in single player. Settings apply at once and show a preview. "Back" always goes where the player came from, and the same button does it everywhere. Dangerous choices (delete save) need a confirmation that names what is lost.

## Onboarding

Teach by doing, one thing at a time, at the moment it is needed. Prompt only after the player has not done it for a few seconds. Never stop play for a text wall. Everything taught can be looked up again later.

## Check

Play with the sound off, then with the screen in greyscale, then with one hand, then from three metres away. Each shows a different group of players what they would get.
