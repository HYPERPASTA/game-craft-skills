---
name: game-engine
description: Supplies version-specific pitfalls and current APIs for three.js, Godot, Unity and Unreal. Use before writing or fixing engine code, on an engine upgrade, or when a tutorial's API does not exist.
---

# Engine work

Engines change faster than memory of them. Before writing engine code, find the installed version and trust it over what you remember.

| Engine | Where the version is | Reference |
|---|---|---|
| three.js | `package.json`, or `THREE.REVISION`, or the header of `three.min.js` | [threejs](references/threejs.md) |
| Godot | `project.godot` (`config/features`) | [godot](references/godot.md) |
| Unity | `ProjectSettings/ProjectVersion.txt` | [unity](references/unity.md) |
| Unreal | `EngineAssociation` in the `.uproject` | [unreal](references/unreal.md) |

Read only the reference for the engine in use. If the project's version is newer than the reference, or an API is missing, read the engine's migration guide for the versions in between instead of guessing.

## Rules for every engine

- **Do not upgrade the engine as a side effect** of another task. Say what an upgrade would bring and cost, then let the user decide.
- **Match the project's style**: its own patterns, folder layout and naming beat general best practice.
- **Fixed step for simulation, interpolation for drawing.** Never multiply physics by the raw frame time.
- **No allocation per frame** in hot paths: reuse vectors, arrays and objects, pool what spawns often.
- **Free GPU resources explicitly** when content is removed. Garbage collection does not do it.
- **Data in data files**: numbers, levels and texts are not code.
- **Compile shaders and pipelines during loading**, not at first sight.
- **Run it after the change.** Read the engine's log or console; compiling is not the same as working.

## Picking an engine for a new game

| Need | Pick |
|---|---|
| Runs from a link in the browser, small 3D | three.js (or Babylon.js for a full engine) |
| 2D, or small to middle 3D, open source, fast iteration | Godot |
| Mobile, wide device range, large asset store | Unity |
| High-end 3D, large worlds, film-like look | Unreal |
| Special technology (voxels, huge simulation) | own engine: only if the technology *is* the game |

The engine the team already knows usually wins over the better fit.
