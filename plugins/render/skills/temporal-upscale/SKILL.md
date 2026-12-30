---
name: temporal-upscale
description: Integrates or fixes TAA, DLSS, FSR, XeSS, TSR and frame generation, including jitter, motion vectors, mip bias, ghosting and blur. Use for anti-aliasing or upscaler work.
---

# Temporal anti-aliasing and upscaling

Nearly every quality problem is a wrong input, not the upscaler. Check the inputs in this order before touching presets or sharpness.

## Inputs

1. **Jitter.** Halton (2,3), offset in pixels within plus or minus 0.5. Length `ceil(8 * scale^2)` where scale is output divided by render width: 18 for 1.5x, 32 for 2x, 72 for 3x. Apply to the projection, pass the same value to the upscaler, and mind the Y sign.
   Test: still camera, still scene. The image must settle to sharp within the sequence. A steady wobble means wrong sign or scale.
2. **Motion vectors.** Current to previous position, *without* jitter, for everything that moves: skinned, vertex-animated, displaced, particles, scrolling UVs, sky.
   Test: output reprojected history alone. Moving objects must stay in place.
3. **Depth.** The same convention that you declare (reversed, infinite). Dilate vectors to the nearest depth in 3x3 if you write the TAA yourself.
4. **Exposure.** The value used for tone mapping, or the automatic mode. Wrong exposure shows as ghosting in dark areas.
5. **Reactive or bias mask.** For things without correct vectors: particles, glass, screens. Alpha is a good start; clamp to about 0.9.
6. **Reset flag** on camera cuts, teleports and resolution changes.

## Mip bias

`log2(renderWidth / outputWidth) - 1.0` for material textures: -1.58 at 1.5x, -2.0 at 2x, -2.58 at 3x. Without it, everything is blurry. If fine patterns shimmer, relax the bias for those textures only.

## Place in the frame

Render resolution: G-buffer, lighting, SSAO, SSR, denoisers. Then the upscaler, in linear HDR. Output resolution: motion blur, depth of field, bloom, tone mapping, grain, UI. Grain, chromatic aberration or UI before the upscaler always smears.

| Mode | Scale per axis | Pixels rendered |
|---|---|---|
| Quality | 1.5 | 44% |
| Balanced | 1.7 | 35% |
| Performance | 2.0 | 25% |
| Ultra Performance | 3.0 | 11% |

Ask the SDK for the exact render size instead of computing it.

## Symptoms

| Looks like | Look at |
|---|---|
| Trails behind characters | vectors for skinned meshes, previous bone matrices |
| Trails behind particles, holograms | reactive mask |
| Blur only in motion | vector scale or sign; history sampled bilinear and not bicubic |
| Blur always | mip bias, jitter length, target sizes |
| Shimmering fences and wires | vectors at thin geometry, dilation, alpha to coverage |
| Flicker in bright spots | tone-weight samples; clamp fireflies before the pass |
| Foliage boils | wind also applied in the previous-frame position |

Own TAA: clip history to neighbourhood variance in YCoCg, blend 5 to 10% of the new frame, Catmull-Rom history sampling.

## Frame generation

Needs about 60 real FPS first, and it adds latency: pair it with Reflex or Anti-Lag. Give it the UI separately. Report real and displayed FPS apart. SDK versions and supported cards change every few months: check the vendor page before promising support, and keep a spatial or older fallback.
