---
name: lighting-look
description: Sets up or fixes lighting, exposure, tone mapping, shadows, GI and colour grading in a 3D scene. Use when a scene looks flat, washed out, too dark, blown out, or lacks mood.
---

# Lighting and look

Measure before changing anything: `python "${CLAUDE_SKILL_DIR}/scripts/shot_stats.py" shot.png [after.png]` prints brightness, clipping, contrast and saturation of a PNG, and what changed between two. It is cheaper than looking at several images.

## Order (do not skip ahead)

1. **Colour pipeline.** Colour textures decoded from sRGB; normal, roughness, metal and AO textures left linear. Lighting in linear HDR. Tone map once, encode to sRGB once. Washed out usually means encoded twice; dark and crunchy means never encoded or never decoded.
2. **Exposure.** Fix it by hand while lighting. Turn auto exposure back on last, with a narrow range (about 2 to 3 EV), or it cancels every change you make.
3. **Key light.** One dominant direction. Choose the angle for shape: 30 to 60 degrees to the side of the view. Light straight behind the camera flattens everything.
4. **Sky or ambient.** Comes from an environment, not a constant colour. Outdoors key to fill is about 5:1 to 10:1 in sun, about 2:1 when overcast.
5. **Occlusion and contact.** AO affects indirect light only. If it darkens sunlit surfaces, it is applied in the wrong place.
6. **Accents.** Few, motivated by something visible in the scene (lamp, window, screen).
7. **Grade.** Last. If a grade is needed to make the scene readable, go back to step 3.

## Tone mapper

| Curve | Pick it for | Cost |
|---|---|---|
| AgX | bright coloured lights, fire, neon, natural scenes | softer; usually needs added contrast or a "punchy" look |
| ACES-style | high-contrast film look | strong saturated colours shift hue (blue to purple, red to orange) |
| PBR Neutral | product colours must match the texture | highlights look flat |
| None | UI, data, pixel art | clips |

Changing the curve changes every light in the scene. Choose it first, then light.

## Shadows

- Acne means too little bias; objects that float mean too much. Prefer normal-offset bias to constant bias.
- Fit the shadow frustum tightly before raising the resolution: half the covered width equals double the resolution, for free.
- Cascades: 3 or 4, split mix about 0.7 to 0.9 logarithmic. Snap the cascade to whole texels, or edges crawl when the camera moves.
- Reversed-Z float depth for the camera; near plane as far out as gameplay allows.

## Global illumination, by need

Static scene: baked lightmaps plus probes. Moving sun or doors, mid-range hardware: probe grids. Fully dynamic on strong hardware: Lumen, SDFGI or ray-traced probes. Light leaks: walls thinner than the probe spacing or voxel. Thicken the walls or move the probes before touching settings.

## Mood without losing readability

Decide what the player must see (path, enemies, interactables) and check the image in greyscale: those must differ from the background by value, not only by hue. Dark scenes work through contrast and small bright areas, not through low exposure.
