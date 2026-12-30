# Vulkan

- Target 1.3 or later: dynamic rendering, synchronization2, timeline semaphores. Render pass objects are only worth it for tile-based mobile GPUs without the local read extension.
- `ALL_COMMANDS` barriers are fine for finding a bug, not for shipping. State the stage that writes and the first stage that reads.
- Image layout `UNDEFINED` as the old layout throws the content away. Use it on purpose for targets that are cleared, and never for ones that are loaded.
- One acquire semaphore per frame in flight, one present semaphore per swapchain image. Mixing them up is the classic validation error.
- Handle `VK_ERROR_OUT_OF_DATE_KHR` and `VK_SUBOPTIMAL_KHR` on both acquire and present.
- Memory through VMA; budget extension on; dedicated allocation for large targets.
- Descriptor indexing with `nonuniformEXT(i)`. Push constants: 128 bytes are guaranteed everywhere.
- Load and store operations matter on mobile: `DONT_CARE` for what is not needed, no store for depth or MSAA.
- V-sync on: `FIFO_RELAXED`, else `FIFO`. Off: `MAILBOX` or `IMMEDIATE`; only `FIFO` is guaranteed.
- Clip space Y points down: use a negative viewport height, not a change in each shader.

# WebGPU

- Request limits and features explicitly; the default limits are low (8 storage buffers per stage, 4 bind groups, 128 MiB per storage binding, 256 MiB per buffer). Check `adapter.limits` and keep a fallback.
- Uniform offsets align to 256 bytes, and `vec3f` in structs aligns to 16.
- Create pipelines with `createRenderPipelineAsync` during loading; the synchronous call stutters on first use.
- Bind groups by change rate: 0 frame, 1 pass, 2 material, 3 object. Create them once, not per frame.
- Render bundles help when thousands of draws stay the same.
- `writeBuffer` is fine for small updates. Many small calls: pack into one buffer.
- `mapAsync` readback takes 1 to 3 frames. Never wait for it inside the frame; use a ring of staging buffers.
- Barriers are automatic, but one buffer cannot be read and written in the same draw or dispatch scope: ping-pong.
- Handle `device.lost` and rebuild everything. Tab switches, driver resets and memory pressure trigger it in the field.
- Timings need the `timestamp-query` feature, and browsers round the values.
