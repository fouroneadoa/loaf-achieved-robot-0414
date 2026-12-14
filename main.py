import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)
rng = random.Random(1412)


def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = c
        else:
            px[i] = int(px[i] * (1 - a) + c[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(cy - R, cy + R):
        for x in range(cx - R, cx + R):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W, int(xs[i + 1]) + 1)):
                blend(x, y, c, a)


def line(x1, y1, x2, y2, w, c, a=1.0):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(n + 1):
        t = i / n
        ellipse(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t), w, w, c, a)


def curve(pts, w, c, a=1.0):
    for p, q in zip(pts, pts[1:]):
        line(p[0], p[1], q[0], q[1], w, c, a)


def arc(cx, cy, r, a0, a1, w, c, alpha=1.0):
    n = 90
    prev = None
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        p = (int(cx + r * math.cos(t)), int(cy + r * math.sin(t)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p


def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, c, a)


CREAM = (252, 240, 214)
TEAL = (38, 128, 124)
TEAL_D = (24, 92, 92)
CORAL = (232, 104, 78)
INK = (52, 40, 36)
CRUST = (196, 116, 52)
CRUST_D = (146, 76, 34)
CRUST_L = (232, 168, 92)
FLOUR = (255, 250, 238)


def background():
    for y in range(H):
        t = y / H
        c = (int(250 - 38 * t), int(222 - 52 * t), int(178 - 48 * t))
        rect(0, y, W, y + 1, c)
    # morning window, light from the left
    rrect(52, 70, 330, 560, 90, (255, 244, 196))
    rrect(72, 90, 310, 540, 74, (255, 226, 156))
    ellipse(150, 190, 62, 62, (255, 248, 210))
    for gx, gy, gr in [(250, 300, 70), (110, 420, 86), (280, 470, 60)]:
        ellipse(gx, gy, gr, gr // 2, (168, 196, 128), 0.55)
    rect(182, 90, 198, 540, (150, 104, 70))
    rect(72, 306, 310, 322, (150, 104, 70))
    rrect(52, 70, 330, 560, 90, (0, 0, 0), 0.0)
    poly([(330, 120), (1024, 330), (1024, 640), (330, 560)], (255, 236, 180), 0.20)
    # shelf with jars, right background layer
    rect(700, 210, 990, 232, (146, 96, 58))
    rect(700, 392, 990, 414, (146, 96, 58))
    for jx, jc, jh in [(740, (214, 150, 92), 92), (812, (150, 184, 168), 118),
                       (892, (232, 190, 120), 84), (950, (196, 120, 92), 104)]:
        rrect(jx - 30, 210 - jh, jx + 30, 210, 14, jc)
        rect(jx - 34, 210 - jh - 14, jx + 34, 210 - jh, (110, 72, 44))
        ellipse(jx - 12, 210 - jh // 2, 8, jh // 3, (255, 255, 255), 0.28)
    for jx, jc in [(752, (240, 226, 196)), (838, (222, 158, 104)), (928, (168, 198, 178))]:
        rrect(jx - 34, 306, jx + 34, 392, 12, jc)
        ellipse(jx, 306, 34, 10, (120, 82, 50))
    # hanging ladle and whisk silhouettes
    line(660, 90, 660, 250, 5, (120, 84, 56))
    ellipse(660, 282, 30, 40, (176, 140, 104))
    line(620, 90, 620, 220, 5, (120, 84, 56))
    for dx in (-22, -8, 8, 22):
        curve([(620, 220), (620 + dx, 280), (620, 330)], 3, (150, 116, 82))
    # bunting across the top
    curve([(330, 60), (560, 118), (800, 66), (1000, 110)], 3, (150, 104, 70), 0.8)
    cols = [CORAL, (244, 184, 84), TEAL, (244, 150, 130), (150, 196, 150)]
    for i, bx in enumerate(range(380, 980, 76)):
        by = 84 + int(26 * math.sin(i * 1.1))
        poly([(bx, by), (bx + 44, by + 6), (bx + 20, by + 52)], cols[i % len(cols)], 0.92)
    # wooden counter
    for y in range(800, H):
        t = (y - 800) / 224
        rect(0, y, W, y + 1, (int(176 - 40 * t), int(118 - 30 * t), int(70 - 18 * t)))
    for py_ in (852, 908, 964):
        rect(0, py_, W, py_ + 5, (120, 78, 44), 0.7)
    for _ in range(260):
        gx, gy = rng.randrange(W), rng.randrange(806, H)
        line(gx, gy, gx + rng.randrange(24, 90), gy, 2, (140, 92, 52), 0.35)
    ellipse(512, 912, 330, 52, (90, 52, 30), 0.35)


def robot_and_loaf():
    # legs and big shoes planted on the counter
    line(452, 800, 438, 884, 26, TEAL_D)
    line(576, 800, 592, 884, 26, TEAL_D)
    ellipse(428, 896, 66, 26, CORAL)
    ellipse(604, 896, 66, 26, CORAL)
    ellipse(404, 886, 30, 10, (255, 170, 140), 0.8)
    ellipse(580, 886, 30, 10, (255, 170, 140), 0.8)
    # arms raised, trembling under the loaf
    curve([(396, 640), (300, 540), (282, 392)], 30, TEAL)
    curve([(630, 640), (724, 556), (742, 430)], 30, TEAL)
    curve([(396, 640), (300, 540), (282, 392)], 12, (84, 178, 168))
    curve([(630, 640), (724, 556), (742, 430)], 12, (84, 178, 168))
    # round enamel body with a little apron
    ellipse(512, 700, 168, 150, (250, 232, 196))
    ellipse(512, 700, 168, 150, (0, 0, 0), 0.0)
    ellipse(452, 646, 66, 96, (255, 248, 228), 0.85, rot=0.35)
    ellipse(596, 724, 62, 110, (226, 196, 156), 0.55, rot=-0.3)
    poly([(424, 646), (604, 646), (640, 826), (388, 826)], (250, 246, 234))
    poly([(424, 646), (604, 646), (616, 716), (412, 716)], (238, 228, 208))
    line(424, 646, 604, 646, 6, CORAL)
    rrect(470, 736, 560, 806, 16, (240, 232, 214))
    line(470, 736, 560, 736, 4, (200, 180, 150))
    # flour handprints on the apron
    for hx, hy in [(448, 764), (586, 690)]:
        ellipse(hx, hy, 17, 20, FLOUR, 0.9)
        for fx in (-16, -6, 5, 15):
            ellipse(hx + fx, hy - 26, 5, 11, FLOUR, 0.9)
    # chest dial and buttons
    ellipse(512, 610, 34, 34, TEAL)
    ellipse(512, 610, 26, 26, CREAM)
    line(512, 610, 530, 592, 5, CORAL)
    ellipse(512, 610, 6, 6, INK)
    for bx in (462, 562):
        ellipse(bx, 612, 10, 10, (244, 184, 84))
    # head: big, earnest, gazing up at the loaf
    ellipse(512, 478, 158, 138, (252, 238, 208))
    ellipse(438, 424, 62, 74, (255, 250, 234), 0.9, rot=0.4)
    ellipse(602, 520, 52, 92, (228, 200, 162), 0.5, rot=-0.35)
    ellipse(356, 486, 26, 42, TEAL)
    ellipse(668, 486, 26, 42, TEAL)
    ellipse(356, 486, 12, 22, (244, 184, 84))
    ellipse(668, 486, 12, 22, (244, 184, 84))
    # antenna with a wheat stalk
    curve([(512, 344), (500, 296), (522, 262)], 6, TEAL_D)
    for i in range(5):
        wy = 300 - i * 13
        ellipse(506 - i * 2, wy, 9, 16, (232, 178, 84), 1.0, rot=-0.6)
        ellipse(528 - i * 2, wy - 6, 9, 16, (244, 196, 96), 1.0, rot=0.6)
    # face screen
    rrect(396, 404, 628, 566, 66, (46, 58, 66))
    rrect(408, 414, 616, 556, 58, (58, 74, 82))
    ellipse(452, 448, 52, 30, (120, 160, 166), 0.35, rot=-0.4)
    # hopeful eyes looking up, tiny open smile
    for ex in (462, 562):
        ellipse(ex, 472, 30, 38, (255, 252, 244))
        ellipse(ex + 4, 456, 15, 19, INK)
        ellipse(ex + 9, 448, 6, 7, (255, 255, 255))
    arc(462, 424, 34, math.pi * 1.15, math.pi * 1.85, 6, (255, 226, 170))
    arc(562, 424, 34, math.pi * 1.15, math.pi * 1.85, 6, (255, 226, 170))
    arc(512, 516, 34, math.pi * 0.12, math.pi * 0.88, 8, (255, 244, 230))
    ellipse(512, 548, 15, 9, (246, 150, 128))
    ellipse(416, 522, 26, 15, (246, 150, 128), 0.85)
    ellipse(608, 522, 26, 15, (246, 150, 128), 0.85)
    # flour dusted over the head like a baker's cap
    for fx, fy, fr in [(430, 372, 52), (512, 348, 66), (592, 374, 48), (470, 392, 40), (556, 394, 38)]:
        ellipse(fx, fy, fr, fr // 2, FLOUR, 0.92)
    for _ in range(90):
        ellipse(rng.randrange(380, 650), rng.randrange(330, 430),
                rng.randrange(2, 7), rng.randrange(2, 5), FLOUR, 0.8)
    loaf()
    # mitten hands gripping the loaf's underside
    for hx, hy in [(282, 386), (742, 424)]:
        ellipse(hx, hy, 42, 34, CORAL)
        ellipse(hx - 14, hy - 12, 18, 12, (255, 170, 140), 0.8)
        for fx in (-24, -8, 9, 25):
            ellipse(hx + fx, hy - 30, 9, 16, CORAL)
    # effort marks and a flour puff at the feet
    for sx, sy in [(238, 330), (790, 360), (250, 470), (786, 500)]:
        line(sx - 18, sy, sx + 18, sy, 6, (255, 250, 238), 0.9)
        line(sx, sy - 18, sx, sy + 18, 6, (255, 250, 238), 0.9)
    for fx, fy, fr in [(392, 928, 70), (512, 944, 92), (640, 928, 70)]:
        ellipse(fx, fy, fr, fr // 3, FLOUR, 0.5)
    # flour dusting visible on shoulders, arms and head sides
    for fx, fy, fr in [(386, 420, 40), (640, 414, 36), (330, 520, 30), (696, 540, 30),
                       (404, 646, 34), (622, 646, 34)]:
        ellipse(fx, fy, fr, fr // 2, FLOUR, 0.8)
    for _ in range(160):
        ellipse(rng.randrange(240, 800), rng.randrange(856, 970),
                rng.randrange(2, 8), rng.randrange(1, 4), FLOUR, 0.65)


def loaf():
    # hilariously lopsided: proud high dome on the left, sagging droop right
    body = [(252, 372), (262, 268), (348, 178), (500, 142), (640, 176),
            (748, 262), (782, 392), (742, 478), (664, 452), (600, 392),
            (470, 410), (340, 404)]
    poly(body, CRUST)
    ellipse(452, 268, 238, 128, CRUST_L, 0.85, rot=-0.12)
    ellipse(700, 392, 92, 96, CRUST, 1.0, rot=0.5)
    ellipse(716, 448, 58, 52, CRUST_D, 0.75, rot=0.5)
    ellipse(330, 330, 92, 66, CRUST_D, 0.45, rot=0.4)
    ellipse(420, 206, 150, 52, (248, 196, 118), 0.8, rot=-0.14)
    # scored slashes opening pale
    for sx, sy, ln in [(356, 252, 92), (492, 218, 108), (622, 262, 84)]:
        ellipse(sx, sy, ln // 2, 15, (250, 226, 178), 0.95, rot=-0.32)
        ellipse(sx, sy + 4, ln // 2 - 8, 7, (238, 204, 150), 0.9, rot=-0.32)
    # flour dusting and blistered crust spots
    for fx, fy, fr in [(392, 196, 86), (548, 178, 70), (292, 286, 52), (668, 300, 46)]:
        ellipse(fx, fy, fr, fr // 3, FLOUR, 0.55, rot=-0.15)
    for _ in range(240):
        lx, ly = rng.randrange(280, 770), rng.randrange(160, 440)
        ellipse(lx, ly, rng.randrange(2, 7), rng.randrange(2, 5),
                rng.choice([CRUST_D, CRUST_L, FLOUR]), 0.5)
    # steam curls rising off the fresh crust
    for sx in (386, 512, 636):
        pts = [(sx + int(16 * math.sin(i / 2.0)), 138 - i * 11) for i in range(7)]
        curve(pts, 5, (255, 252, 244), 0.38)


def props():
    # bubbling starter jar, the proud parent of the loaf
    rrect(96, 700, 216, 884, 26, (226, 238, 232), 0.92)
    rrect(108, 748, 204, 872, 20, (244, 222, 178))
    for bx, by, br in [(134, 790, 13), (168, 820, 17), (146, 846, 10), (184, 772, 9)]:
        ellipse(bx, by, br, br, (252, 240, 206), 0.95)
    rect(92, 676, 220, 706, (150, 96, 58))
    ellipse(128, 800, 10, 56, (255, 255, 255), 0.5)
    # flour sack slumped on the right
    poly([(806, 884), (820, 736), (884, 700), (950, 736), (966, 884)], (238, 224, 196))
    poly([(820, 736), (884, 700), (950, 736), (936, 776), (834, 776)], (250, 240, 216))
    ellipse(886, 742, 52, 20, FLOUR)
    ellipse(886, 828, 44, 34, (232, 196, 140))
    arc(886, 828, 30, math.pi * 0.15, math.pi * 0.85, 6, CRUST_D)
    for fx in (-30, 0, 30):
        line(886 + fx, 806, 886 + fx, 826, 5, CRUST_D)
    # rolling pin resting in spilled flour
    line(700, 934, 930, 900, 20, (214, 168, 112))
    line(664, 940, 706, 933, 11, (150, 96, 58))
    line(926, 901, 968, 894, 11, (150, 96, 58))
    ellipse(812, 946, 130, 20, FLOUR, 0.7)
    # wheat stalks leaning by the jar
    for wx in (250, 272, 294):
        curve([(wx, 892), (wx - 8, 780), (wx + 4, 690)], 4, (196, 150, 76))
        for i in range(4):
            ellipse(wx - 8, 724 - i * 16, 7, 13, (232, 178, 84), 1.0, rot=-0.6)
            ellipse(wx + 12, 716 - i * 16, 7, 13, (244, 196, 96), 1.0, rot=0.6)


def grain():
    for _ in range(9000):
        x, y = rng.randrange(W), rng.randrange(H)
        i = (y * W + x) * 3
        d = rng.randrange(-9, 10)
        for k in range(3):
            px[i + k] = max(0, min(255, px[i + k] + d))
    # soft vignette, warmer at the edges
    for y in range(0, H, 4):
        for x in range(0, W, 4):
            d = math.hypot(x - 512, y - 470) / 720
            if d > 0.72:
                a = min(0.30, (d - 0.72) * 0.55)
                rect(x, y, x + 4, y + 4, (96, 58, 34), a)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def check_canvas():
    assert (W, H) == (1024, 1024) and len(px) == W * H * 3
    return True


def check_size(size):
    assert 0 < size <= 1048576, size
    return size


def main():
    background()
    robot_and_loaf()
    props()
    grain()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    check_canvas()
    size = write_png(os.path.join(out_dir, "entry.png"))
    check_size(size)


if __name__ == "__main__":
    main()
