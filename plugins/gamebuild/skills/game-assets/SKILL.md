---
name: game-assets
description: Builds and checks game asset pipelines - glTF and GLB, texture compression (KTX2, BC7, ASTC), LODs, texel density, memory budgets, procedural assets. Use when importing, optimising or generating models and textures.
---

# Game assets

Inspect before changing: `python "${CLAUDE_SKILL_DIR}/scripts/glb_info.py" model.glb` prints triangles, draw calls, materials, each texture's size and format, estimated video memory and warnings. Do not open model files as text.

## Budgets to set per project

| | Web, mobile | PC, console |
|---|---|---|
| Download for first play | 5 to 30 MB | not the limit |
| Texture memory | 150 to 500 MB | 2 to 6 GB |
| Largest texture | 1024 to 2048 | 2048 to 4096 (hero), virtual texturing beyond |
| Draw calls on screen | 100 to 500 | 2,000 to 5,000, more with GPU-driven drawing |

## Textures

Memory is what counts, not file size. A PNG or JPEG is unpacked on the GPU to `width * height * 4 * 1.33` bytes: a 4096 texture is about 85 MB, however small the file. GPU-compressed formats stay compressed:

| Format | Bytes per pixel | Use |
|---|---|---|
| BC7 (desktop) | 1 | colour, high quality |
| BC5 | 1 | normal maps (two channels) |
| BC1, BC4 | 0.5 | colour without alpha, single channel |
| ASTC 4x4 to 8x8 (mobile) | 1 to 0.25 | everything |
| KTX2 with UASTC | transcodes to the above | normals, packed roughness and metal |
| KTX2 with ETC1S | smallest files, lower quality | colour, UI |

- Sizes are powers of two, and multiples of 4.
- Texel density is even across the scene: pick one value (for example 512 px per metre for first person, 256 for third) and check it with a checker texture.
- Pack occlusion, roughness and metal into R, G, B of one texture; it can be half the resolution of the colour map.
- A single flat colour is a material value, not a texture.
- Always mips, except UI drawn at exact size.
- Colour maps are sRGB; everything else is linear. A wrong flag here looks like a lighting bug.

## Models

- `gltfpack -i in.glb -o out.glb -cc -tc` gives meshopt compression and KTX2 textures; `-si 0.5` halves triangles; `-kn` keeps named nodes you address from code. The loader needs the meshopt decoder and KTX2 transcoder.
- One material per mesh where possible: every extra material is a draw call. Atlas small props together.
- LODs: halve triangles per step, switch by size on screen, last step can be a card or nothing. Hysteresis stops flicker at the border.
- Collision is a separate, simple shape.
- Origin at the base centre, real scale in metres, transforms applied, forward axis as the engine expects.
- Names: `kind_object_variant_lod` (for example `prop_crate_a_lod1`), lower case, no spaces. Code finds things by name, so renaming is a breaking change.

## Assets made in code

Procedural geometry and textures are small and endlessly variable, but cost start-up time. Generate once, cache, reuse through instancing. Fix the seed. Keep the shape language consistent with hand-made assets: same bevel size, same texel density, same palette.

## Sources and rights

Use only assets whose licence is known and allows the use; write source and licence into an `ASSETS.md` next to them. Never take models, textures or sounds out of other games. Generated or self-made is the safe default.

## Check

Run the script again after optimising and report before and after: file size, video memory, triangles, draw calls. Then look at the result in the game: compression artefacts show on gradients and normal maps first.
