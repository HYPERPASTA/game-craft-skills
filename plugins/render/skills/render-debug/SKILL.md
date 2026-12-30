---
name: render-debug
description: Finds the cause of visual artifacts - flicker, black or missing objects, shimmer, ghosting, z-fighting, wrong colours, seams, banding. Use when a rendered image looks broken.
---

# Finding a rendering bug

Do not guess at fixes. Name the symptom, run the one test that splits the causes, then fix. Change one thing at a time, and undo what did not help.

## Three questions first

1. Does it stay when the camera stops? No: temporal (TAA, motion vectors, streaming, occlusion one frame late). Yes: static.
2. Does it stick to the screen, the surface or the world? Screen: post effect or a history buffer. Surface: UV, normals, material. World: shadows, probes, clusters.
3. Does it depend on GPU, driver or build type? Yes: undefined behaviour (missing barrier, uninitialised memory, precision). No: logic.

## Symptom, splitting test, usual cause

| Symptom | Test | Usual cause |
|---|---|---|
| Nothing or black screen | clear to magenta, then draw one unlit triangle | wrong target, culling side, matrix order, near and far planes |
| One object missing | disable culling, then depth test, then frustum culling | bounds not updated, winding flipped by negative scale |
| Object black | output the normal, then albedo | missing normals or tangents, NaN, no light or environment |
| Black squares that grow | output `isnan(c) or isinf(c)` in red before bloom | NaN: `pow` of a negative, `normalize(0)`, divide by zero |
| Flicker between two surfaces | move the near plane out 10 times | z-fighting: near too small, coplanar faces, depth not reversed |
| Stripes on lit faces | raise shadow bias | shadow acne |
| Shimmer in motion | force a blurrier mip, or roughness 1 | no mips, specular aliasing, detail below 2 px |
| Trails behind moving things | show motion vectors | missing vectors for skinned, animated or displaced meshes |
| Whole image jitters | freeze the camera jitter | jitter not removed, wrong sign or wrong scale |
| Washed out or too dark | show a known mid-grey texture | sRGB decode or encode missing or done twice |
| Lines between tiles | clamp UV, look at mip 0 only | bleeding in the atlas, no gutter, filtering across an edge |
| Steps in gradients | add 1/255 noise before output | 8-bit banding: needs dithering or a 10-bit target |
| Transparent parts in the wrong order | show the draw order | sorting per object; split the mesh, alpha test or OIT |
| Fine in the editor, broken in the build | compare shader variants and quality level | stripped variants, platform override |
| Random blocks, only some GPUs | validation layer, then a full barrier after each pass | missing barrier, aliasing without clear |
| Late pop of objects | freeze culling and fly outside | occlusion result one frame late, bounds too small, LOD bias |

## Tools

A frame capture answers most questions in one look: RenderDoc (D3D11, D3D12, Vulkan, OpenGL), PIX (D3D12), Nsight Graphics, Xcode (Metal), Spector.js (WebGL). Find the first draw where the image is wrong, then read its inputs. In code, add a `debugView` switch that outputs one term at a time, and keep it.

Turn the API validation layer on before anything else: it often names the bug.

## Finish

State the cause, the evidence that proves it and the fix. Take the same shot again. Then look for the same mistake in sibling shaders and materials.
