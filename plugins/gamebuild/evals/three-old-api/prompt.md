---
max_turns: 6
allowed_tools: [Read, Glob, Grep, Skill]
---

My project uses three.js r180. This code from a tutorial gives a washed-out picture and an import error. Fix it.

```js
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
renderer.outputEncoding = THREE.sRGBEncoding;
texture.encoding = THREE.sRGBEncoding;
```
