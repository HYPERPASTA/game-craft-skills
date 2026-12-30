# Unity (checked at 6.3 LTS)

Find the render pipeline first (Built-in, URP or HDRP: Project Settings > Graphics). Shaders, post effects and render features are not portable between them, and most tutorials do not say which one they use.

## URP render graph

- Compatibility Mode (the old `Execute` path) was deprecated in 6.0 and removed in 6.3; the `URP_COMPATIBILITY_MODE` define brings it back in 6.3 only.
- Custom passes implement `RecordRenderGraph`. Resources are handles from the graph: no `RTHandle` allocation or release inside the pass, and no global state outside the declared inputs.
- A pass that the graph thinks nobody reads is culled. Declare what it writes.
- Use the Render Graph Viewer to see merged and culled passes.

## Draw calls

**SRP Batcher** (on by default) batches by shader variant, not by material. What breaks it:

- `MaterialPropertyBlock`: use material instances, or instancing
- custom shaders whose properties are not all in one `UnityPerMaterial` buffer
- particle systems (never batched this way)

**GPU Resident Drawer** needs: Forward+ path, SRP Batcher on, "BatchRendererGroup Variants: Keep All", compute shader support (no OpenGL ES), and the URP asset set to Instanced Drawing. Objects fall out if they use a `MaterialPropertyBlock`, real-time GI, proxy-volume light probes, or per-instance callbacks such as `OnRenderObject`.

Check the Frame Debugger: it states why a batch ended.

## Scripts

- No `GetComponent`, `Find`, `Camera.main` or LINQ in `Update`. Cache in `Awake`.
- No allocation per frame: no string building, no `new` lists, no lambdas that capture, no `foreach` over non-generic collections. Check "GC Alloc" in the Profiler; a rising sawtooth is your stutter. Incremental GC spreads it and does not remove it.
- Physics in `FixedUpdate`, input in `Update`, cameras in `LateUpdate`. Rigidbodies: Interpolate on the player.
- `Time.deltaTime` in `Update`; never in `FixedUpdate` maths you wrote for a fixed step.
- Thousands of objects: Jobs with Burst, or ECS. Not thousands of `MonoBehaviour.Update` calls.
- Destroyed objects compare equal to null but are not null: `?.` and `??` skip Unity's check.
- `Resources.Load` and scene-wide references pull everything into memory: use Addressables.

## Shaders and variants

Keywords multiply: 10 `multi_compile` toggles are 1,024 variants per pass. Use `shader_feature` for what is fixed per material, strip the rest, and prewarm with a `ShaderVariantCollection` or the pipeline state tracing so first use does not hitch.

## Versions

Unity 6 numbering is 6000.x. `ProjectVersion.txt` wins over anything the folder name says. Opening a project in a newer editor converts it one way: copy or commit first.
