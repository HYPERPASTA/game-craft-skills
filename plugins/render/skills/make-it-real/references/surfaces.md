# Surfaces: numbers to start from

Roughness is perceptual (the slider value). Albedo is sRGB 0 to 255. Keep dielectric albedo within about 40 to 240 and metals bright (above about 170), since metal colour *is* the reflection.

| Surface | Albedo | Roughness range inside it | What makes it real |
|---|---|---|---|
| Dry soil | 120 95 70 | 0.85 to 1.0 | stones, clumps, colour patches metres wide |
| Wet mud | 55 42 30 | 0.03 to 0.8 | crumbs, wet film and standing water within one square metre |
| Snow | 235 238 242 | 0.5 to 0.9 | blue shadows from the sky, sparse sparkle, crust versus powder |
| Concrete | 140 138 132 | 0.6 to 0.95 | stains running down, polished paths, chipped edges |
| Asphalt | 60 60 62 | 0.5 to 0.95 | puddles in ruts, tar seams, gravel normal |
| Painted steel | paint colour | 0.25 to 0.6 | chips show bare metal at edges, rust runs below bolts |
| Bare steel | 195 195 195, metal 1 | 0.15 to 0.6 | fingerprints and brushed direction in roughness, not colour |
| Rust | 110 60 35, metal 0 | 0.8 to 1.0 | rust is not metal; hard mask, never metalness 0.5 |
| Varnished wood | 110 70 42 | 0.15 to 0.5 | clear coat 1 over a rougher grain, worn where hands go |
| Raw wood | 160 125 90 | 0.6 to 0.9 | end grain, cracks along the grain only |
| Cloth | dye colour | 0.7 to 1.0 | sheen at grazing angle, folds in the geometry |
| Skin | varies | 0.3 to 0.6 | oily nose and forehead, subsurface, pores in normal |
| Glass, water | near white, transmits | 0.0 to 0.1 | dirt and drops; IOR 1.5 and 1.33 |

## Making roughness do the work

Roughness variation is the cheapest realism there is. Build it from three layers: a large patchy layer (1 to 3 m), a use layer (hands, feet, water paths) and a fine grain layer. Aim for at least 0.25 between the lowest and highest value within one surface. Check it with a light behind the object.

## Making it wet

- Porous things (soil, concrete, cloth, raw wood) get darker *and* glossier. Metal, glass and glazed tile only get glossier.
- `albedo *= lerp(1, lerp(1, 0.2, (1 - metal) * porosity), wetness)`
- Standing water: roughness to about 0.03, normal to straight up plus ripples, F0 0.02. Dirty water turns opaque within a few cm, so blend to the silt colour with `1 - exp(-depth * k)`.
- Upward faces and cavities hold water; vertical faces have streaks; ground under a roof stays dry. That dry edge is a strong realism cue.
- Wet surfaces need a clear coat or a low roughness layer whose normal is *smoother* than the base normal.

## Reflection sources, cheapest first

Environment map or probes (box-projected indoors), planar for one flat mirror or lake, screen space (loses anything off screen, so fade to a probe), ray traced. If reflections look dead, check that the environment has real contrast: a sun or windows many times brighter than the rest.

## Tiling

Sample the detail twice, the second time rotated by about 37 degrees at 0.31 times the scale, and blend by a large noise. Add a colour variation of plus or minus 10% over several metres. Use height-based blending between two materials, not a linear fade.
