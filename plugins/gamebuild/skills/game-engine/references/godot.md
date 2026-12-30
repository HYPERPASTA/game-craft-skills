# Godot (checked at 4.8)

Godot 3 and 4 differ everywhere (`KinematicBody` is `CharacterBody3D`, `yield` is `await`, `export` is `@export`, `instance()` is `instantiate()`, `move_and_slide()` takes no arguments). Check which one a tutorial is for.

## Renderers

| | Forward+ | Mobile | Compatibility |
|---|---|---|---|
| Backend | Vulkan, D3D12, Metal | same | OpenGL |
| Default on | desktop | mobile | web |
| Colour buffer | RGBA16F | RGB10A2 | RGBA8 |
| Missing | | fewer lights per object, no SDFGI | no VoxelGI, SDFGI, SSIL, SSR |

Since 4.4 the device falls back between Vulkan and D3D12, then to Compatibility. Design for the weakest one you ship.

## Shader stutter

- Forward+ and Mobile precompile pipelines at load with ubershaders (since 4.4). 2D canvas pipelines are not precompiled.
- Things that still compile during play: changing MSAA, or the first VoxelGI, SDFGI or ReflectionProbe. Keep a hidden instance in the scene from the start.
- Compatibility has no cure: show every material for one frame behind the loading screen.
- Shader Baker (export preset, since 4.5) cuts load time; not on web.
- Monitor: the debugger's pipeline compilation counters. "Draw" counts are the visible stutters.

## Physics interpolation

Turn on Project Settings > Physics > Common > Physics Interpolation, then:

- Move things only in `_physics_process`. Tweens and animation players that move bodies run on the physics tick too.
- Teleport: set the transform, then `reset_physics_interpolation()`.
- Camera: read the target with `get_global_transform_interpolated()` in `_process`.
- Test at 10 physics ticks per second: every mistake becomes visible.

## GDScript speed and safety

- Static types (`var x: int`, typed arrays) are much faster and catch errors. Turn untyped warnings into errors.
- `@onready var n := $Path` once; never `get_node` or `find_child` per frame.
- Many similar objects: `MultiMeshInstance`, or the `RenderingServer` and `PhysicsServer` directly, not thousands of nodes.
- Signals over polling. `call_deferred` or `set_deferred` when changing physics state in a callback.
- `queue_free()`, not `free()`. `Resource`s are shared: `duplicate()` or "local to scene" before changing one.
- `load()` blocks: use `ResourceLoader.load_threaded_request` for anything large.

## 4.8 changes that break code

`Node3D._enter_world` and `_exit_world` are gone (use the notifications), a script cannot inherit its own inner class, .NET projects need .NET 10, editor plugins: main screens are docks now. Before any upgrade read "Upgrading to Godot 4.x" for each step and keep a copy of the project.
