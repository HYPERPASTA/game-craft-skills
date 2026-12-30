#!/usr/bin/env python3
"""Brightness, clipping, contrast and colour of PNG screenshots, as numbers.

usage: shot_stats.py SHOT.png [AFTER.png]
Pure Python (uses Pillow when it is installed, which is faster).
"""
import struct, sys, zlib


def read_png(path):
    try:
        from PIL import Image  # optional
        im = Image.open(path).convert("RGB")
        w, h = im.size
        step = max(1, int((w * h / 200000) ** 0.5))
        px = im.load()
        return [px[x, y] for y in range(0, h, step) for x in range(0, w, step)], w, h
    except ImportError:
        pass
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit(f"{path}: not a PNG file")
    pos, idat, pal = 8, [], None
    while pos < len(data):
        ln, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, lace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            pal = body
        elif kind == b"IDAT":
            idat.append(body)
        pos += 12 + ln
    if lace:
        sys.exit(f"{path}: interlaced PNG is not supported; save it again without interlacing")
    if depth not in (8, 16):
        sys.exit(f"{path}: bit depth {depth} is not supported")
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bpp = chans * depth // 8
    stride = w * bpp
    raw = zlib.decompress(b"".join(idat))
    prev = bytearray(stride)
    step = max(1, int((w * h / 200000) ** 0.5))
    out = []
    for y in range(h):
        base = y * (stride + 1)
        ft = raw[base]
        line = bytearray(raw[base + 1:base + 1 + stride])
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ft == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif ft == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        prev = line
        if y % step:
            continue
        bs = depth // 8
        for x in range(0, w, step):
            o = x * bpp
            if ctype == 2 or ctype == 6:
                out.append((line[o], line[o + bs], line[o + 2 * bs]))
            elif ctype == 3:
                i = line[o] * 3
                out.append((pal[i], pal[i + 1], pal[i + 2]))
            else:
                out.append((line[o],) * 3)
    return out, w, h


def stats(path):
    px, w, h = read_png(path)
    n = len(px)
    lum = sorted((0.2126 * r + 0.7152 * g + 0.0722 * b) / 2.55 for r, g, b in px)
    q = lambda p: lum[min(n - 1, int(p / 100 * n))]
    sat = 0.0
    for r, g, b in px:
        mx, mn = max(r, g, b), min(r, g, b)
        sat += (mx - mn) / mx if mx else 0.0
    mr = sum(p[0] for p in px) / n
    mg = sum(p[1] for p in px) / n
    mb = sum(p[2] for p in px) / n
    hist = [0] * 10
    for v in lum:
        hist[min(9, int(v / 10))] += 1
    return dict(path=path, size=f"{w}x{h}", mean=sum(lum) / n, median=q(50), p1=q(1), p99=q(99),
                contrast=q(95) - q(5), black=sum(1 for v in lum if v < 2) / n * 100,
                white=sum(1 for v in lum if v > 98) / n * 100, sat=sat / n * 100,
                rgb=(mr, mg, mb), hist=[round(c / n * 100) for c in hist])


def show(s):
    print(f"{s['path']}  {s['size']}  (brightness in % of white, after display encoding)")
    print(f"  mean {s['mean']:.1f}   median {s['median']:.1f}   darkest 1% {s['p1']:.1f}   brightest 1% {s['p99']:.1f}")
    print(f"  contrast (p95 - p5) {s['contrast']:.1f}   saturation {s['sat']:.1f}")
    print(f"  crushed black {s['black']:.1f}% of pixels   clipped white {s['white']:.1f}%")
    r, g, b = s["rgb"]
    print(f"  average colour R {r:.0f} G {g:.0f} B {b:.0f}")
    print("  histogram, dark to bright, % per tenth: " + " ".join(str(v) for v in s["hist"]))
    hints = []
    if s["white"] > 3:
        hints.append("highlights clip: lower exposure or check the tone mapper")
    if s["black"] > 15:
        hints.append("large black areas: add fill or sky light, or check for missing output encoding")
    if s["contrast"] < 25:
        hints.append("flat: stronger key light, or the image is encoded twice (washed out)")
    if s["p99"] < 60:
        hints.append("no bright accent: underexposed, or lights too weak for the tone mapper")
    if s["mean"] > 70:
        hints.append("very bright overall: check exposure and double encoding")
    if s["sat"] > 60:
        hints.append("very saturated: check albedo values and that colour textures are decoded from sRGB")
    m = (r + g + b) / 3
    if m > 20 and max(abs(r - m), abs(g - m), abs(b - m)) / m > 0.2:
        hints.append("strong colour cast: intended grade, or a light or sky colour that is too pure")
    for hnt in hints:
        print("  hint: " + hnt)


def main(argv):
    if not argv or argv[0] in ("-h", "--help") or len(argv) > 2:
        print(__doc__.strip())
        return 0 if argv else 2
    res = [stats(p) for p in argv]
    for s in res:
        show(s)
    if len(res) == 2:
        a, b = res
        print("change, first to second:")
        for key, name in (("mean", "mean"), ("contrast", "contrast"), ("sat", "saturation"),
                          ("black", "crushed black %"), ("white", "clipped white %")):
            print(f"  {name:16} {a[key]:6.1f} -> {b[key]:6.1f}  ({b[key] - a[key]:+.1f})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
