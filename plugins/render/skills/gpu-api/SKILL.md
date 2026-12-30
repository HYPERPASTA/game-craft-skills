---
name: gpu-api
description: Guides low-level Direct3D 12, Vulkan and WebGPU work - barriers, descriptors, pipeline creation, memory, queues, device lost errors and mesh or ray tracing passes. Use for renderer or engine code.
---

# Low-level GPU work

Turn on validation first (D3D12 debug layer with GPU-based validation, Vulkan validation with synchronization checks). A clean run is the condition for any performance work.

Details by API: [D3D12](references/d3d12.md), [Vulkan and WebGPU](references/vulkan-webgpu.md). Read only the one in use.

## Design rules for both

- **Render graph.** Passes declare reads and writes; barriers, lifetimes and memory aliasing come out of that. Hand-placed barriers do not survive the tenth pass.
- **Barriers.** Batch them into one call. Name the exact stages. No read-to-read transitions: combine the read states at the last write.
- **Pipelines.** Create on worker threads and cache to disk. Key the cache by state you normalised, so fields that do not matter cannot create duplicates. A pipeline created during play is a hitch.
- **Descriptors.** Bindless: one large heap, indices in constants. Mark indices that vary per pixel as non-uniform.
- **Uploads.** Ring buffer, one region per frame in flight. Never write to memory the GPU may still be reading.
- **Memory.** Heaps of about 256 MB with suballocation. Stay below about 80% of video memory, and react to the budget before the system starts paging.
- **Frames in flight.** 2 for low latency, 3 for throughput. Wait at the start of the frame, not after present.
- **Depth.** Reversed Z, 32-bit float, cleared to 0.

## Async compute

Worth it only when the graphics queue leaves units idle: shadow maps or the depth pre-pass next to SSAO, light culling or BVH builds. Measure with a GPU trace. Two passes that both fill the cache or memory bandwidth get slower together. Each fence costs time: aim for one or two overlaps per frame, not ten.

## Device lost

1. Read the reason code, then turn on DRED (D3D12) or `VK_EXT_device_fault`, with a marker around each pass.
2. Hang: endless loop or a shader over about 2 s. Page fault: resource freed too early, or an index out of range.
3. Cut passes in half until it stops. Test with one frame in flight and a full barrier after each pass: if that cures it, it is synchronisation.
4. Out of memory and a driver update both look the same from inside the game: log memory use and the driver version.

## Newer paths

Mesh shaders: meshlets of about 64 vertices and 124 triangles; cull per meshlet in the amplification stage. Ray tracing: rebuild the top level each frame, refit skinned meshes and rebuild them now and then, compact static ones, keep the payload small. Query the feature and keep a fallback path.
