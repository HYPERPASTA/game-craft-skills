# Conventions that differ without an error

| | D3D / HLSL | Vulkan / GLSL | OpenGL / WebGL | Metal | WebGPU / WGSL |
|---|---|---|---|---|---|
| Clip Z | 0..1 | 0..1 | -1..1 | 0..1 | 0..1 |
| Clip Y | up | down | up | up | up |
| Framebuffer origin | top left | top left | bottom left | top left | top left |
| Uniform packing | 16-byte rows; an array element takes 16 | std140 / std430 | std140 | C-like, `float3` = 16 | `vec3f` aligned to 16 |

| Engine | Up | Hand | Forward | Depth | Units |
|---|---|---|---|---|---|
| three.js | Y | right | -Z (camera), +Z (objects) | 1 = far (reversed is optional) | m |
| Godot 4 | Y | right | -Z | reversed since 4.3 | m |
| Unity | Y | left | +Z | reversed except OpenGL | m |
| Unreal | Z | left | +X | reversed, infinite far | cm |

## Matrices

`mul(M, v)` in HLSL treats `v` as a column; `mul(v, M)` as a row. HLSL and GLSL both store columns first by default, but C++ maths libraries differ (DirectXMath is row-major with row vectors). Constructors differ: `float3x3(a, b, c)` in HLSL takes rows, `mat3(a, b, c)` in GLSL takes columns, so a ported TBN matrix comes out transposed. If the picture is wrong, transpose once at upload; never patch it in several shaders.

## Normal maps

OpenGL style has green up (three.js, Godot, Unity, glTF); DirectX style has green down (Unreal). Light that seems to come from below means the green channel must be flipped. BC5 stores only XY: `z = sqrt(saturate(1 - dot(xy, xy)))`.

## Word for word

| HLSL | GLSL | WGSL |
|---|---|---|
| `lerp` | `mix` | `mix` |
| `frac` | `fract` | `fract` |
| `saturate(x)` | `clamp(x, 0., 1.)` | `saturate(x)` |
| `ddx`, `ddy` | `dFdx`, `dFdy` | `dpdx`, `dpdy` |
| `atan2(y, x)` | `atan(y, x)` | `atan2(y, x)` |
| `fmod` (sign of x) | `mod` (sign of y) | `%` (sign of x) |
| `clip(x)` | `if (x < 0.) discard;` | `if (x < 0) { discard; }` |

`fmod` against `mod` breaks tiling patterns at negative coordinates. WGSL has no ternary (`select(falseValue, trueValue, cond)`, note the order) and no implicit conversions. Textures and samplers are separate in HLSL, WGSL and Metal.
