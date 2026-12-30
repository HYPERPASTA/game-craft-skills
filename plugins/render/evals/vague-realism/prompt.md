---
max_turns: 6
allowed_tools: [Read, Glob, Grep, Skill]
---

This is my whole three.js scene. Make it more realistic. Reply with the changed code and what you changed.

```js
const renderer = new THREE.WebGLRenderer();
const scene = new THREE.Scene();
scene.add(new THREE.AmbientLight(0xffffff, 1));
const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshStandardMaterial({ color: 0x808080, roughness: 0.5 }));
const crate = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0xff0000, roughness: 0.5 }));
scene.add(floor, crate);
```
