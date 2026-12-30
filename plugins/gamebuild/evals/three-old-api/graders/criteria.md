---
type: llm
weight: 1
---

Pass only if ALL hold:
- It replaces outputEncoding with renderer.outputColorSpace = THREE.SRGBColorSpace.
- It replaces texture.encoding with texture.colorSpace = THREE.SRGBColorSpace.
- It replaces RGBELoader with HDRLoader for r180.
- It does not suggest downgrading three.js.
