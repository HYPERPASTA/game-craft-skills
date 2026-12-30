# three.js (checked at r189)

Update in steps of at most 10 releases: deprecation warnings last 10 releases. An old `three.min.js` in a project (for example r128) is a *global build*: no ES modules, addons from the same release only.

## Changes that break old code and tutorials

| Since | Change |
|---|---|
| r147 | Point and spot light `decay` defaults to 2 |
| r152 | `outputEncoding` is `outputColorSpace`; `texture.encoding` is `texture.colorSpace`; colour management on by default |
| r155 | Physical light units always on: old scenes come out far too dark or too bright. Intensities are candela and lux |
| r162 | `WebGLMultipleRenderTargets` removed: use a render target with `count` |
| r163 | WebGL 1 removed; `stencil` defaults to false; `envMapIntensity` only affects the material's own map, use `scene.environmentIntensity` |
| r171 | WebGPU build is imported from `three/webgpu`, node functions from `three/tsl` |
| r174 | `Timer` needs `timer.connect(document)` to follow page visibility |
| r180 | `RGBELoader` is `HDRLoader` |
| r181 | `renderAsync` deprecated: `await renderer.init()` once, then `render()` |
| r183 | `PostProcessing` is `RenderPipeline`; `Clock` deprecated for `Timer` |
| r186 | `Object3D.dispose()` exists: subclasses must call `super.dispose()` |
| r188 | Ambient and hemisphere lights also add specular; `LightProbe` no longer lights: use `scene.environment`. `SSRPass`, `SAOPass`, `SSAOPass`, `GTAOPass`, `TAARenderPass` removed from the WebGL addons |

## Two renderers

`WebGLRenderer` takes GLSL, `ShaderMaterial`, `onBeforeCompile` and `EffectComposer`. `WebGPURenderer` (falls back to WebGL 2) takes node materials and TSL only: the two do not mix. Choose one per project. Custom GLSL means staying on WebGL or rewriting in TSL.

## Colour and light

- Colour textures: `texture.colorSpace = THREE.SRGBColorSpace`. Normal, roughness, metal, AO: leave as is.
- `renderer.toneMapping` is off by default: set AgX, ACES or Neutral, then `toneMappingExposure`.
- With a post chain, tone mapping moves into `OutputPass` at the end.
- PBR needs `scene.environment` (through `PMREMGenerator` or `HDRLoader`); without it metals are black.

## Speed

- Draw calls matter most: `InstancedMesh`, `BatchedMesh`, merged static geometry. Read `renderer.info.render.calls`.
- `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.
- Shadows: tight shadow camera; `shadowMap.autoUpdate = false` for static scenes.
- No `new THREE.Vector3()` per frame. `matrixAutoUpdate = false` for static objects.
- `renderer.compileAsync(scene, camera)` during loading.
- Transparent objects sort per object, not per triangle.

## Memory

Removing from the scene frees nothing. Call `dispose()` on geometries, materials, textures, render targets and passes; `ImageBitmap` textures also need `close()`. Watch `renderer.info.memory`.

## Loading

glTF with `KTX2Loader` and `MeshoptDecoder` set on the `GLTFLoader`. Loader paths for decoders must match the installed release. `flipY` is false for glTF and compressed textures.
