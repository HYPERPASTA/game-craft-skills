---
name: make-it-real
description: Turns vague visual requests ("make it more realistic", "more detailed", "better graphics", "shinier") into concrete work on surfaces, meshes, light and reactions. Use for any 3D scene or game.
---

# Make it real

The request is short on purpose. Do not ask what "realistic" means: look, pick the biggest gaps, fix them, show before and after. Ask only if realism would replace a deliberate art style (cel, low-poly, pixel).

## What the words mean

| They say | Do |
|---|---|
| more realistic, better graphics | the whole pass below |
| more roughness, more texture | more surface *variation*: roughness map, normal, height. Never just raise the roughness number; that makes everything matte and flat |
| more detailed, higher quality meshes | real geometry at the silhouette, bevels, denser hero meshes: [meshes](references/meshes.md) |
| reflective, shiny, wet | lower roughness *in places*, water film, puddles, and something worth reflecting: [surfaces](references/surfaces.md) |
| reactive, alive | the world keeps a mark of what touched it: [reactive](references/reactive.md) |
| one named material ("very good mud", "real snow") | treat it as the hero surface: its row in [surfaces](references/surfaces.md), its reaction in [reactive](references/reactive.md), then the same standard for what is around it |

An example in the request ("like mud") shows the wanted quality level. Apply that level to the whole scene, not only to the example.

Rough and reflective together is not a contradiction: a wet street is matte grit next to mirror water. The contrast is what reads as real.

## Pass

1. **Look first.** Screenshot from the player's camera, read the materials, lights, mesh sizes and the frame time. Name the three things that look most fake.
2. **Fix in this order.** Each step is wasted if the one before is wrong.
   1. Colour pipeline and tone mapping correct, real-world scale (1 unit = 1 m).
   2. Light: one clear key, sky or environment light, contact shadows and AO. Without an environment map nothing can look wet or metallic.
   3. Materials: albedo in range, roughness that varies *inside* each surface, normal detail at two scales.
   4. Geometry: silhouettes, bevels, things that sit *in* the ground and not on it.
   5. Wear and history: dirt in cavities, worn edges, wet low spots, leaks, tracks.
   6. Reaction: ground, plants, water and materials answer to the player.
   7. Camera: mild bloom and exposure last. Never use them to hide steps 1 to 5.
3. **Spend where the player looks.** Hero objects and the first 10 m of ground get the detail. Far things get less than they have now.
4. **Check.** Same camera, before and after, plus one shot at grazing angle towards the light (this shows roughness and normals) and one in motion (this shows shimmer). Report the frame time change.

## Tells that give away "fake"

- One roughness value over a whole object
- Perfectly sharp edges: real ones are 1 to 5 mm round and catch a highlight
- Visible tiling: blend two scales, rotate one, add large-scale colour variation
- Pure black or pure white albedo, or over-saturated colour
- Objects that meet the ground in a clean line: add AO, dirt, sinking, debris
- Everything equally clean, equally spaced, exactly upright
- Normal map detail on a silhouette that stays a straight line

## Limits

Keep the frame budget the project had. If a step costs more than it gives, say so and offer it as a quality setting. Never lower existing resolution or quality to pay for it without saying so. Do not add photo assets with unclear licences; generate textures or use ones the user has.
