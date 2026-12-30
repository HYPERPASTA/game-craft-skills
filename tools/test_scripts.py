#!/usr/bin/env python3
"""Run every bundled script on generated sample data and check the results.

usage: python tools/test_scripts.py
"""
import json, os, random, struct, subprocess, sys, tempfile, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, "plugins", *a)
FRAME = P("render", "skills", "frame-perf", "scripts", "frametime.py")
SHOT = P("render", "skills", "lighting-look", "scripts", "shot_stats.py")
BAL = P("gamedesign", "skills", "game-balance", "scripts", "balance.py")
GLB = P("gamebuild", "skills", "game-assets", "scripts", "glb_info.py")
fails = []


def run(*args, code=0):
    r = subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, timeout=60)
    if r.returncode != code:
        fails.append(f"{os.path.basename(args[0])} {args[1:]}: exit {r.returncode}\n{r.stdout}{r.stderr}")
    return r.stdout + r.stderr


def expect(out, *parts):
    for p in parts:
        if p not in out:
            fails.append(f"missing '{p}' in:\n{out}")


def png(path, w, h, fn, alpha=False, filt=0):
    bpp = 4 if alpha else 3
    raw, prev = bytearray(), bytearray(w * bpp)
    for y in range(h):
        line = bytearray()
        for x in range(w):
            line += bytes(fn(x, y)) + (b"\xff" if alpha else b"")
        if filt == 0:
            enc = line
        elif filt == 1:
            enc = bytearray((line[i] - (line[i - bpp] if i >= bpp else 0)) & 255 for i in range(len(line)))
        elif filt == 2:
            enc = bytearray((a - b) & 255 for a, b in zip(line, prev))
        elif filt == 3:
            enc = bytearray((line[i] - (((line[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255 for i in range(len(line)))
        else:
            enc = bytearray()
            for i in range(len(line)):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                enc.append((line[i] - (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255)
        raw += bytes([filt]) + enc
        prev = line
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if alpha else 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw))) + chunk(b"IEND", b""))


def main():
    t = tempfile.mkdtemp(prefix="gcs-")
    rnd = random.Random(7)

    # --- frametime: v1 names, GPU-bound, steady
    a = os.path.join(t, "v1.csv")
    with open(a, "w") as f:
        f.write("Application,ProcessID,Dropped,msBetweenPresents,msGPUActive\n")
        for i in range(4000):
            f.write(f"game.exe,1,0,{16.6 + rnd.uniform(-0.3, 0.3):.3f},{16.0:.3f}\n")
        f.write("other.exe,2,0,5.0,1.0\n")
    out = run(FRAME, a)
    expect(out, "4000 frames", "limit     GPU", "(even)", "spikes    0 ")
    avg = float(out.split("average")[1].split("ms")[0])
    if abs(avg - 16.6) > 0.1:
        fails.append(f"average {avg} is not 16.6")

    # --- frametime: v2 names, CPU-bound, a spike every 2 s
    b = os.path.join(t, "v2.csv")
    with open(b, "w") as f:
        f.write("Application,FrameTime,GPUBusy,CPUBusy\n")
        clock, nxt = 0.0, 2000.0
        for i in range(6000):
            v = 10.0 + rnd.uniform(-0.2, 0.2)
            if clock >= nxt:
                v, nxt = 60.0, nxt + 2000.0
            clock += v
            f.write(f"game.exe,{v:.3f},4.0,9.5\n")
    out = run(FRAME, b)
    expect(out, "limit     CPU or a frame cap", "spikes about every 2.0 s")
    out = run(FRAME, a, b)
    expect(out, "change, first to second", "average ms", "better")
    # current names
    c = os.path.join(t, "cur.csv")
    with open(c, "w") as f:
        f.write("Application,MsBetweenPresents,MsGPUBusy\n" + "".join(f"g.exe,{8.3:.2f},8.0\n" for _ in range(500)))
    expect(run(FRAME, c), "500 frames", "120.5 fps", "under 30 s")
    bad = os.path.join(t, "bad.csv")
    open(bad, "w").write("a,b\n1,2\n")
    expect(run(FRAME, bad, code=1), "no frame time column")

    # --- shot_stats: every PNG filter must decode to the same numbers
    ref = None
    grad = lambda x, y: (x * 255 // 63, y * 255 // 47, 128)
    for filt in range(5):
        p = os.path.join(t, f"g{filt}.png")
        png(p, 64, 48, grad, alpha=(filt % 2 == 1), filt=filt)
        out = run(SHOT, p)
        nums = out.split("\n")[1]
        ref = ref or nums
        if nums != ref:
            fails.append(f"filter {filt} decodes differently:\n{nums}\n{ref}")
    expect(out, "64x48", "average colour R 12")
    dark = os.path.join(t, "dark.png")
    png(dark, 32, 32, lambda x, y: (3, 3, 3))
    expect(run(SHOT, dark), "crushed black 100.0%", "large black areas", "no bright accent")
    white = os.path.join(t, "white.png")
    png(white, 32, 32, lambda x, y: (255, 255, 255))
    out = run(SHOT, dark, white)
    expect(out, "clipped white 100.0%", "highlights clip", "change, first to second")
    mid = os.path.join(t, "mid.png")
    png(mid, 32, 32, lambda x, y: (128, 128, 128))
    out = run(SHOT, mid)
    expect(out, "mean 50.2", "flat")

    # --- balance
    out = run(BAL, "curve", "--base", "100", "--growth", "1.15", "--levels", "5", "--income", "10", "--income-growth", "1.05")
    expect(out, "    5          175", "pacing: every level")
    out = run(BAL, "curve", "--kind", "exp", "--growth", "2.5", "--levels", "4", "--income", "10")
    expect(out, "a wall")
    out = run(BAL, "ttk", "--hp", "100,300", "--dps", "50,10")
    expect(out, "      2.00      6.00", "     10.00     30.00", "damage sponge")
    out = run(BAL, "drop", "--p", "0.02", "--tries", "50", "--pity", "80")
    expect(out, "50% chance 35", "99% 228", "in 50 tries: 63.6%", "average 40.")

    # --- glb_info: a 2-triangle quad with one 4096 PNG header and one KTX2 header
    quad = os.path.join(t, "quad.glb")
    pos = struct.pack("<12f", 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0)
    idx = struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    png_head = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 4096, 4096) + b"\x08\x06\x00\x00\x00"
    ktx = b"\xabKTX 20\xbb\r\n\x1a\n" + struct.pack("<III", 0, 1, 1024) + struct.pack("<I", 1000)
    while len(png_head) % 4:
        png_head += b"\x00"
    blob = pos + idx + png_head + ktx
    o1, o2, o3 = len(pos), len(pos) + len(idx), len(pos) + len(idx) + len(png_head)
    doc = {"asset": {"version": "2.0", "generator": "test"}, "scenes": [{"nodes": [0, 1]}],
           "nodes": [{"mesh": 0}, {"mesh": 0}], "meshes": [{"name": "quad", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
           "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3"},
                         {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
           "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": o1, "byteLength": len(idx)},
                           {"buffer": 0, "byteOffset": o2, "byteLength": len(png_head)}, {"buffer": 0, "byteOffset": o3, "byteLength": len(ktx)}],
           "images": [{"bufferView": 2, "mimeType": "image/png", "name": "big"}, {"bufferView": 3, "mimeType": "image/ktx2", "name": "small"}],
           "materials": [{}], "buffers": [{"byteLength": len(blob)}]}
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    blob += b"\x00" * (-len(blob) % 4)
    with open(quad, "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\x00") + blob)
    out = run(GLB, quad)
    expect(out, "triangles 2 unique, 4 in the scene", "draw calls about 2", "4096x4096 PNG", "about 85.3 MB",
           "1024x1000 KTX2", "larger than 2048", "not a power of two (1024x1000)", "has no normals", "unpacks to")
    for s in (FRAME, SHOT, BAL, GLB):
        expect(run(s, "--help"), "usage")

    if fails:
        print("\n\n".join(fails))
        print(f"\n{len(fails)} FAILED")
        return 1
    print("all script tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
