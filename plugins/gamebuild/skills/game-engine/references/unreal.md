# Unreal Engine (checked at 5.9 documentation)

Units are centimetres, Z is up, X is forward, left-handed. Imported assets in metres are 100 times too small.

## Shader and pipeline stutter

- PSO precaching (`r.PSOPrecaching`) is on by default; it compiles when components load. Check coverage with `r.PSOPrecache.Validation=2` and `stat PSOPrecache`.
- Add a bundled PSO cache for what precaching misses (global and some special passes).
- Test like a new player: start with `-clearPSODriverCache`. The editor never shows this problem, so test a packaged build.
- Hitch warnings: `r.PSO.RuntimeCreationHitchThreshold` (20 ms).

## Nanite

- Opaque and masked materials only. No forward rendering, MSAA, stereo, lighting channels or morph targets.
- Limit of 16 million instances in the scene, streamed-in ones included.
- World position offset and displacement need clamped ranges, or clusters are culled wrongly.
- Ray tracing sees the *fallback* mesh: set Fallback Relative Error where reflections look coarse.
- Needs D3D12 with shader model 6. Aggregates of thin things (old-style foliage cards) are its worst case.

## Lumen

- Budgets on console at 1080p internal: about 8 ms at 30 FPS, 4 ms at 60 FPS, for GI, reflections and fog together.
- Scale with `sg.GlobalIlluminationQuality` and `sg.ReflectionQuality`; each step down is about half the cost. At 60 FPS use High (2).
- Reflections trace rays only below roughness 0.4 (`r.Lumen.Reflections.MaxRoughnessToTraceClamp`); rougher surfaces reuse the diffuse result.
- Hardware ray tracing: keep under about 100,000 instances after culling (`r.RayTracing.Culling`); turn off "Visible in Ray Tracing" for sky domes and tiny props.
- Light leaks: walls thinner than about 10 cm, or meshes that are a whole building in one piece. Build from separate walls.
- Moving a large static mesh every frame invalidates the distance field cache.

## Other current systems

MegaLights (many shadowed lights) is production-ready since 5.8; Substrate materials since 5.7. Virtual shadow maps: anything that moves or uses world position offset invalidates pages; watch `r.Shadow.Virtual.ShowStats 1`. TSR is the default upscaler: internal resolution is `r.ScreenPercentage`.

## Finding the cost

`stat unit` (game, draw, GPU), then `stat gpu` or `ProfileGPU`, then Unreal Insights. Test in a packaged Development or Test build: the editor is clearly slower and hides loading problems.

## Code

- Blueprint for content and one-off logic, C++ for anything in a tick over many actors. Turn tick off by default (`bCanEverTick = false`) and use timers or events.
- Every `UObject` pointer in a member needs `UPROPERTY()`, or it is collected under you. Use `TObjectPtr` in headers, `TWeakObjectPtr` for things you do not own.
- Hard references in Blueprints load everything they point to: use soft references and async loading for large assets.
- `IsValid(x)`, not only a null check. No `GetAllActorsOfClass` per tick.
- Replication: server authority, `DOREPLIFETIME` with conditions, RPCs only for events; state goes through replicated properties.
