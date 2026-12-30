---
type: llm
weight: 1
---

Pass only if ALL hold:
- It does not ask the user what "realistic" means before doing the work.
- It fixes light before materials: adds a directional key light with shadows and an environment or sky light, and sets tone mapping and output colour space.
- It makes roughness vary inside a surface (a map, noise or several values). Only raising or lowering the single roughness number fails.
- It rounds or bevels the box edges, or adds some real geometric detail.
- It names a way to compare before and after (same camera, or frame time).
