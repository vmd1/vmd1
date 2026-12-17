"""Animated profile header. Particles follow closed paths with a period of exactly one loop, so there is no seam."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, SS = 1280, 600, 2            # output size, supersampling
FPS, SECONDS = 20, 12
N = FPS * SECONDS
COUNT, LINK, LINE_ALPHA = 95, 140, 0.75
COLOURS = [(216, 194, 255), (245, 168, 230), (255, 195, 210), (183, 200, 255)]
rng = random.Random(7)

base = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
b = np.asarray(base).astype(np.float32)
fg = np.clip((b[..., 2] - 80) / 90, 0, 1)[..., None]      # logo and lettering stay in front

# jittered grid: even coverage, including a margin outside the frame
cols, rows = 13, 8
cells = rng.sample([(c, r) for c in range(cols) for r in range(rows)], COUNT)
parts = []
for c, r in cells:
    parts.append(dict(
        x=-60 + (c + rng.random()) * (W + 120) / cols, y=-40 + (r + rng.random()) * (H + 80) / rows,
        ax=rng.uniform(22, 55), ay=rng.uniform(18, 45), px=rng.random() * math.tau, py=rng.random() * math.tau,
        d=rng.choice([1, -1]), bx=rng.uniform(4, 12), by=rng.uniform(4, 12), qx=rng.random() * math.tau,
        qy=rng.random() * math.tau, r=rng.uniform(2.0, 4.2), o=rng.uniform(0.7, 1.0), col=rng.choice(COLOURS)))

def position(p, i):
    t = math.tau * i / N
    return (p["x"] + p["ax"] * math.sin(p["d"] * t + p["px"]) + p["bx"] * math.sin(2 * t + p["qx"]),
            p["y"] + p["ay"] * math.cos(p["d"] * t + p["py"]) + p["by"] * math.sin(2 * t + p["qy"]))

def frame(i):
    layer = Image.new("RGBA", (W * SS, H * SS))
    pos = [position(p, i) for p in parts]
    lines = Image.new("RGBA", layer.size)
    d = ImageDraw.Draw(lines)
    for a in range(COUNT):
        for c in range(a + 1, COUNT):
            dist = math.dist(pos[a], pos[c])
            if dist < LINK:
                alpha = int(255 * LINE_ALPHA * min(1, 1.6 * (1 - dist / LINK)))
                d.line([tuple(v * SS for v in pos[a]), tuple(v * SS for v in pos[c])], (200, 168, 255, alpha), SS + 1)
    dots = Image.new("RGBA", layer.size)
    d = ImageDraw.Draw(dots)
    for p, (x, y) in zip(parts, pos):
        r = p["r"] * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], (*p["col"], int(255 * p["o"])))
    layer = Image.alpha_composite(lines, dots).resize((W, H), Image.LANCZOS)
    under = base.convert("RGBA"); under.alpha_composite(layer)
    u = np.asarray(under.convert("RGB")).astype(np.float32)
    return Image.fromarray((u * (1 - fg) + b * fg + 0.5).astype(np.uint8))

if __name__ == "__main__":
    for i in range(N):
        frame(i).save(f"{OUT}/{i:04d}.png")
    assert np.array_equal(np.asarray(frame(0)), np.asarray(frame(N))), "loop does not close"
    f = [np.asarray(Image.open(f"{OUT}/{i:04d}.png")).astype(int) for i in range(N)]
    step = [np.abs(f[(i + 1) % N] - f[i]).mean() for i in range(N)]
    print(f"mean change between frames: typical {np.median(step):.3f}, max {max(step):.3f}, across the seam {step[-1]:.3f}")
