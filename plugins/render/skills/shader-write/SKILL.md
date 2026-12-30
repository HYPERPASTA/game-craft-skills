---
name: shader-write
description: Writes, ports or reviews HLSL, GLSL, WGSL, TSL or engine shaders, including noise, water, foliage, post effects and compute passes. Use for shader code, compile errors or shader cost.
---

# Writing shaders

Before writing: find out the language, the engine version, the space each input is in, and whether depth is reversed. Then copy the project's own naming and binding style. Name spaces in variables (`normalWS`, `posVS`); most shader bugs are two spaces mixed.

Porting between languages or engines: read [conventions](references/conventions.md) first. Clip space, matrix order and texture origin differ and fail without an error.

## Correct by default

- Guard every `normalize`, `pow`, `sqrt`, `acos`, `log` and division: `max(x, 1e-5)`, `pow(max(x, 0), n)`. One NaN pixel spreads over the whole screen through bloom and TAA.
- Clamp perceptual roughness to at least 0.045 (0.089 with half floats). GGX uses `a = roughness * roughness`; mixing up the two is the most common BRDF bug.
- Renormalise normals after interpolation. Transform them with the inverse transpose when scale is not uniform.
- Texture reads inside branches or loops: use an explicit level or gradients. Derivatives there are undefined.
- Half precision for colour and unit vectors; full precision for positions, UVs of large textures, depth and time. Wrap time on the CPU, or animation gets jerky after an hour.
- World-space noise far from the origin breaks down: use camera-relative positions plus a wrapped offset.

## Cost, by how often it matters

1. Work per pixel times overdraw: transparent layers and particles first.
2. Texture reads, above all dependent ones and those without mips (random access misses the cache).
3. Bandwidth: target format. `R11G11B10F` instead of `RGBA16F` when alpha is not used.
4. Arithmetic. `sin`, `exp`, `pow` run at about quarter rate on AMD; `atan`, `acos` cost 100 cycles or more, so avoid them.
5. Branches help only if nearby pixels agree; `discard` and depth writes disable early depth tests.

Bake noise into a small texture when more than about 3 octaves run per pixel. Blur in two passes, or at half resolution with bilinear taps.

## Compute

- 8x8 groups for images, 64 for buffers. Read with `Gather` when four neighbours of one channel are needed.
- Barrier between passes that write then read the same resource, even in the same command list.
- Bounds check indirect arguments and append counters. An overflow is a device loss, not an error.

## Verify

Compile with the real compiler (`dxc`, `glslangValidator`, `naga`, or the engine) before saying it works. Then view the result with one debug output per term (normal, roughness, diffuse only, specular only). Test at grazing angle, at distance, in motion, and with zero and very large inputs.
