# game-craft-skills

![The three packs: render, gamedesign and gamebuild, with their 17 skills](docs/overview.svg)

Seventeen small skills that make Claude better at rendering, game design and game building, at a low token cost.

- **About 870 tokens in every session** for all 17 (about 50 each): only names and one-line descriptions.
- **About 520 to 970 tokens when a skill is used.** Detail sits in reference files that are read only when needed.
- **Four scripts do the measuring**, so logs, screenshots and models never have to be pasted into the conversation.

The numbers are from `claude plugin details`, which reports estimates.

## Install

In Claude Code:

```
/plugin marketplace add HYPERPASTA/game-craft-skills
/plugin install render@game-craft
/plugin install gamedesign@game-craft
/plugin install gamebuild@game-craft
```

Install only the plugins you need. Without plugins: copy any skill folder into `~/.claude/skills/` (or a project's `.claude/skills/`). The skills use only `name` and `description` in their frontmatter, so they also load in other tools that read `SKILL.md`; there, run the scripts by their path inside the skill folder.

## The skills

### render

| Skill | Use it for |
|---|---|
| `make-it-real` | "make it more realistic", "more detailed", "better graphics": surfaces, meshes, light, reactions |
| `lighting-look` | flat, dark or blown-out scenes; exposure, tone mapping, shadows, GI |
| `shader-write` | writing and porting HLSL, GLSL, WGSL and TSL |
| `render-debug` | flicker, black objects, shimmer, ghosting, z-fighting, wrong colours |
| `frame-perf` | low FPS and stutter; reads PresentMon logs |
| `gpu-api` | Direct3D 12, Vulkan and WebGPU: barriers, pipelines, memory, device lost |
| `temporal-upscale` | TAA, DLSS, FSR, XeSS, TSR and frame generation |

### gamedesign

| Skill | Use it for |
|---|---|
| `game-concept` | idea to a one-page design, scope, what to prototype first |
| `game-balance` | damage, costs, curves, drop rates, economies |
| `game-feel` | controls, jumping, camera, hit feedback |
| `level-design` | layout, pacing, guidance, generated levels checked by code |
| `playtest` | automated game tests and sessions with people |
| `game-ui` | HUD, menus, onboarding, accessibility |

### gamebuild

| Skill | Use it for |
|---|---|
| `game-engine` | version-specific pitfalls in three.js, Godot, Unity and Unreal |
| `game-netcode` | prediction, interpolation, rollback, lag, bandwidth |
| `game-assets` | glTF, texture compression, LODs, memory budgets |
| `game-audio` | mixing, variation, spatial sound, adaptive music, Web Audio |

## Scripts

Plain Python 3, no packages to install.

| Script | Does |
|---|---|
| `frame-perf/scripts/frametime.py log.csv [after.csv]` | average, 1% low, spikes and their rhythm, pacing, CPU or GPU limit, before and after |
| `lighting-look/scripts/shot_stats.py shot.png [after.png]` | brightness, clipping, contrast, saturation and colour cast of a screenshot |
| `game-balance/scripts/balance.py` with `curve`, `ttk` or `drop` | cost curves with time per level, time-to-kill tables, drop odds with pity |
| `game-assets/scripts/glb_info.py model.glb` | triangles, draw calls, textures, video memory and warnings |

## How the token cost is kept low

1. **Short descriptions.** They are the only part that is always in context. Limit: 220 characters, what it does plus when to use it.
2. **Small bodies.** Limit: 750 words. Only what a strong model does not already know or gets wrong: current API changes, real numbers, the order of work, splitting tests.
3. **References one step away.** A skill that covers several engines or APIs keeps one file for each, and only the one in use is read.
4. **Scripts instead of reading.** A 20 MB frame log becomes 10 lines.
5. **Three plugins**, so a rendering project does not carry the design skills.
6. **Checked on every push.** `tools/validate.py` fails the build when a limit is broken.

## Working on the skills

```
python tools/validate.py       # rules and the token table
python tools/test_scripts.py   # runs every script on generated data
claude plugin validate . --strict
```

Rules for a change: facts need a source and a version, numbers beat adjectives, and a line that Claude would get right without the skill is removed. Each plugin has a few cases in `evals/` for `claude plugin eval plugins/<name>`; they compare answers with and without the plugin. They have not been run yet.

## Sources

API and engine facts were checked in December 2026, mostly against the pages below. Design values, art budgets and mix levels (jump timings, triangle counts, loudness and similar) are common starting points from practice, not taken from these pages: tune them for your game.

[Claude Code skills](https://code.claude.com/docs/en/skills),
[plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces),
[skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices),
[SkillsBench](https://arxiv.org/abs/2602.12670),
[three.js migration guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide),
[Godot documentation](https://docs.godotengine.org/en/stable/),
[Unity 6.3 manual](https://docs.unity.com/en-us/engine/6000.3/manual),
[Unreal Engine documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine),
[NVIDIA advanced API performance](https://developer.nvidia.com/blog/advanced-api-performance-barriers/),
[AMD RDNA performance guide](https://gpuopen.com/learn/rdna-performance-guide/),
[FSR documentation](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/),
[Streamline DLSS guide](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS.md),
[PresentMon](https://github.com/GameTechDev/PresentMon),
[Filament](https://google.github.io/filament/Filament.md.html),
[physically based wet surfaces](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/),
[Gaffer on Games](https://gafferongames.com/),
[client-side prediction](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html),
[value chains](https://lostgarden.com/2021/12/12/value-chains/),
[Xbox accessibility guidelines](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101),
[Game accessibility guidelines](https://gameaccessibilityguidelines.com/),
[KTX artist guide](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md),
[gltfpack](https://meshoptimizer.org/gltf/).

Engine facts go out of date. Each engine reference says which version it was checked against.

## Licence

MIT
