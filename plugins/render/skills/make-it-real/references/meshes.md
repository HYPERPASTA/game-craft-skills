# Meshes: where extra geometry pays off

Detail belongs where the eye can check it: silhouettes, contact lines and things within arm's reach. Triangles in the middle of a flat wall buy nothing; a normal map does that.

## Order of value

1. **Bevels.** 1 to 5 mm on furniture and machines, 1 to 3 cm on stone and concrete, 2 or 3 segments, with weighted normals (face area) so flat faces stay flat. In code: `RoundedBoxGeometry` in three.js addons, or `ExtrudeGeometry` with bevel.
2. **Broken silhouettes.** Displace real vertices on stone, bark, ground and cloth. Edges about 2 to 8 px long on screen for hero objects; below 2 px triangles cost more than they show.
3. **Real parts instead of drawn ones.** Bolts, hinges, handles, cables, pipes, plank gaps, roof edges. Repeat them with instancing.
4. **Secondary shape.** Sag in cables and roofs, dents, leaning posts, planks with slightly different lengths. Perfect straight lines read as computer made.
5. **Ground dressing.** Pebbles, twigs, grass tufts and rubble where objects meet the floor; density falls off with distance from the object. Sink everything 1 to 5 cm.

## Budgets (triangles, starting points and not limits)

| Thing | Web, mobile | PC, console |
|---|---|---|
| Main character | 15k to 40k | 60k to 150k |
| Hero prop near the camera | 3k to 15k | 20k to 100k |
| Ordinary prop | 200 to 2k | 1k to 10k |
| Scene on screen | 0.5M to 2M | 5M to 20M, or Nanite |

Draw calls usually run out before triangles: merge static meshes by material, instance repeats.

## Making a plain mesh richer in code

- Subdivide only what will be displaced, then displace along the normal with two or three noise octaves: a large one for shape, a small one for chips.
- Recompute normals after displacement. Split vertices at hard edges first, or shading goes blurry.
- Seed every random value from the object position, so the scene is the same on every load.
- Vary instances: scale plus or minus 8%, any yaw, tilt up to 3 degrees, colour plus or minus 6%.
- Bake ambient occlusion into vertex colours: darker towards the ground and inside corners.

## Do not

- Do not subdivide everything evenly. It costs memory and looks the same.
- Do not leave dense meshes without LODs: halve the triangles at each step and switch by screen size, not by distance.
- Do not use dense render meshes for physics. Use boxes, capsules or a simple hull.
