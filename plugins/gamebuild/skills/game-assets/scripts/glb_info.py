#!/usr/bin/env python3
"""Summarise a glTF or GLB file without loading it into the conversation.

usage: glb_info.py MODEL.glb|MODEL.gltf
"""
import json, os, struct, sys


def load(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] == b"glTF":
        _, _, total = struct.unpack("<III", data[:12])
        pos, doc, blob = 12, None, b""
        while pos < min(total, len(data)):
            ln, kind = struct.unpack("<I4s", data[pos:pos + 8])
            body = data[pos + 8:pos + 8 + ln]
            if kind == b"JSON":
                doc = json.loads(body)
            elif kind == b"BIN\x00":
                blob = body
            pos += 8 + ln
        if doc is None:
            sys.exit(f"{path}: no JSON chunk")
        return doc, blob, len(data)
    return json.loads(data.decode("utf-8-sig")), b"", len(data)


def image_size(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24]) + ("PNG",)
    if b[:12] == b"\xabKTX 20\xbb\r\n\x1a\n":
        return struct.unpack("<II", b[20:28]) + ("KTX2",)
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        if b[12:16] == b"VP8X":
            return (int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1, "WebP")
        if b[12:16] == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return ((v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1, "WebP")
        if b[12:16] == b"VP8 ":
            return (struct.unpack("<H", b[26:28])[0] & 0x3FFF, struct.unpack("<H", b[28:30])[0] & 0x3FFF, "WebP")
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return (w, h, "JPEG")
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return (0, 0, "?")


def mb(n):
    return f"{n / 1048576:.1f} MB"


def main(argv):
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    path = argv[0]
    doc, blob, fsize = load(path)
    acc = doc.get("accessors", [])
    views = doc.get("bufferViews", [])
    meshes = doc.get("meshes", [])
    warn = []
    tris = verts = prims = 0
    per_mesh = []
    for m in meshes:
        t = 0
        for p in m.get("primitives", []):
            prims += 1
            mode = p.get("mode", 4)
            pos = p.get("attributes", {}).get("POSITION")
            vc = acc[pos]["count"] if pos is not None else 0
            verts += vc
            ic = acc[p["indices"]]["count"] if "indices" in p else vc
            t += ic // 3 if mode == 4 else (max(ic - 2, 0) if mode in (5, 6) else 0)
            if "NORMAL" not in p.get("attributes", {}) and mode == 4:
                warn.append(f"mesh '{m.get('name', '?')}' has no normals")
        per_mesh.append(t)
        tris += t
    nodes = doc.get("nodes", [])
    draws = scene_tris = 0
    for n in nodes:
        if "mesh" in n:
            inst = 1
            gi = n.get("extensions", {}).get("EXT_mesh_gpu_instancing")
            if gi:
                a = next(iter(gi.get("attributes", {}).values()), None)
                inst = acc[a]["count"] if a is not None else 1
            draws += len(meshes[n["mesh"]].get("primitives", []))
            scene_tris += per_mesh[n["mesh"]] * inst
    used = doc.get("extensionsUsed", [])
    print(f"{os.path.basename(path)}  {mb(fsize)}  generator: {doc.get('asset', {}).get('generator', '?')}")
    print(f"  nodes {len(nodes)}  meshes {len(meshes)}  primitives {prims}  materials {len(doc.get('materials', []))}")
    print(f"  triangles {tris:,} unique, {scene_tris:,} in the scene  vertices {verts:,}")
    print(f"  draw calls about {draws} (one per primitive per node, before any batching)")
    print(f"  animations {len(doc.get('animations', []))}  skins {len(doc.get('skins', []))}")
    print(f"  extensions: {', '.join(used) if used else 'none'}")
    images = doc.get("images", [])
    gpu_total = 0
    base = os.path.dirname(os.path.abspath(path))
    for i, im in enumerate(images):
        raw = b""
        if "bufferView" in im and blob:
            v = views[im["bufferView"]]
            raw = blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        elif "uri" in im and not im["uri"].startswith("data:"):
            p = os.path.join(base, im["uri"])
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    raw = f.read()
        w, h, kind = image_size(raw) if raw else (0, 0, "missing")
        gpu = int(w * h * (1 if kind == "KTX2" else 4) * 4 / 3)
        gpu_total += gpu
        name = im.get("name") or im.get("uri", f"image {i}")[:40]
        print(f"  texture {i}: {w}x{h} {kind}  file {len(raw) / 1024:.0f} KB  video memory about {mb(gpu)}  {name}")
        if kind in ("PNG", "JPEG", "WebP") and w * h >= 1024 * 1024:
            warn.append(f"texture {i} is {kind}: it unpacks to {mb(gpu)}; KTX2 would use about a quarter")
        if max(w, h) > 2048:
            warn.append(f"texture {i} is larger than 2048")
        if w and (w & (w - 1) or h & (h - 1)):
            warn.append(f"texture {i} is not a power of two ({w}x{h})")
    if images:
        print(f"  textures total: about {mb(gpu_total)} video memory (with mips; KTX2 counted at 1 byte per pixel)")
    if tris > 20000 and not any("meshopt" in e or "draco" in e for e in used):
        warn.append("geometry is not compressed (gltfpack -cc)")
    if draws > 100:
        warn.append(f"{draws} draw calls from one file: merge by material or use instancing")
    if len(doc.get("materials", [])) > 20:
        warn.append("more than 20 materials: consider an atlas")
    if verts and tris and verts > tris * 2.5:
        warn.append("many more vertices than triangles: split normals or UV seams everywhere, or unwelded mesh")
    for w_ in dict.fromkeys(warn):
        print("  warning: " + w_)
    if not warn:
        print("  no warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
