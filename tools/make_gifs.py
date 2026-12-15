"""Draws the dashboard's original pixel-art GIFs.

    python3 tools/make_gifs.py

Writes scenes/{aquarium,fireplace,rain,city}.gif and
pet/{idle,sleep,busy,happy}.gif. Every animation loops seamlessly:
all motion is periodic in the frame count.
"""
import math
import os
import random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_SCENES = os.path.join(ROOT, "scenes")
OUT_PET = os.path.join(ROOT, "pet")
W, H = 160, 90          # scene pixel grid
SCALE = 4               # -> 640x360
TAU = math.pi * 2


def save_gif(frames, path, scale, ms):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    pal = [b.convert("P", palette=Image.ADAPTIVE, colors=64, dither=Image.NONE) for b in big]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=ms, loop=0, optimize=True, disposal=2)
    print("wrote", os.path.relpath(path, ROOT), "%d KB" % (os.path.getsize(path) // 1024))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(d, top, bottom, y0=0, y1=H):
    for y in range(y0, y1):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, (y - y0) / max(1, y1 - y0 - 1)))


# ------------------------------------------------------------------ aquarium
def aquarium(n=64):
    rnd = random.Random(7)
    fish = [  # y, speed (screen widths per loop, sign = direction), colour, size
        (22, 1, (255, 140, 60), 6), (40, -1, (250, 210, 70), 5), (55, 2, (90, 200, 255), 4),
        (32, -2, (255, 100, 150), 4), (65, 1, (170, 120, 255), 7)]
    bubbles = [(rnd.randint(10, 150), rnd.random(), rnd.choice([1, 1, 2])) for _ in range(14)]
    weeds = [(rnd.randint(4, 156), rnd.randint(14, 30), rnd.random()) for _ in range(9)]
    frames = []
    for t in range(n):
        p = t / n
        im = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(im)
        vgrad(d, (18, 70, 120), (8, 30, 70))
        # light rays
        for i in range(4):
            x = 20 + i * 40 + int(6 * math.sin(TAU * (p + i * .25)))
            d.polygon([(x, 0), (x + 8, 0), (x + 22, H), (x + 10, H)], fill=(26, 84, 136))
        # sand
        for y in range(78, H):
            d.line([(0, y), (W, y)], fill=lerp((194, 170, 112), (150, 124, 80), (y - 78) / 12))
        for i in range(0, W, 7):
            d.point((i + (i * 3) % 5, 80 + (i % 3)), fill=(120, 98, 60))
        # seaweed
        for x, h, ph in weeds:
            for k in range(h):
                sway = int(round(2.2 * math.sin(TAU * (p + ph) + k * .25) * (k / h)))
                c = (40, 150, 80) if k % 4 < 2 else (30, 120, 64)
                d.point((x + sway, 79 - k), fill=c)
                d.point((x + sway + 1, 79 - k), fill=c)
        # fish
        for y0, sp, col, sz in fish:
            x = ((p * sp) % 1) * (W + 20) - 10 if sp > 0 else (1 - ((p * -sp) % 1)) * (W + 20) - 10
            y = y0 + int(round(2 * math.sin(TAU * (p * 2 + y0 / 30))))
            face = 1 if sp > 0 else -1
            d.ellipse([x - sz, y - sz // 2 - 1, x + sz, y + sz // 2 + 1], fill=col)
            tail = x - face * sz
            wag = 1 if (t // 3) % 2 else -1
            d.polygon([(tail, y), (tail - face * 4, y - 3 + wag), (tail - face * 4, y + 3 + wag)], fill=col)
            d.point((x + face * (sz - 2), y - 1), fill=(10, 10, 20))
        # bubbles
        for bx, ph, r in bubbles:
            y = 80 - ((p + ph) % 1) * 84
            x = bx + int(round(math.sin(TAU * (p * 3 + ph)) * 1.5))
            d.ellipse([x - r, y - r, x + r, y + r], outline=(190, 230, 255))
        frames.append(im)
    save_gif(frames, os.path.join(OUT_SCENES, "aquarium.gif"), SCALE, 90)


# ------------------------------------------------------------------ fireplace
def fireplace(n=24):
    rnd = random.Random(3)
    sparks = [(rnd.randint(62, 98), rnd.random(), rnd.randint(1, 2)) for _ in range(10)]
    frames = []
    for t in range(n):
        p = t / n
        im = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(im)
        vgrad(d, (40, 26, 30), (24, 16, 20))
        glow = 0.75 + 0.25 * math.sin(TAU * p * 2) * math.sin(TAU * p * 3 + 1)
        # warm glow on the wall
        for r in range(46, 0, -3):
            c = lerp((40, 26, 30), (120, 60, 30), (1 - r / 46) * glow)
            d.ellipse([80 - r * 1.6, 58 - r, 80 + r * 1.6, 58 + r], fill=c)
        # brick surround
        d.rectangle([34, 22, 126, 84], fill=(110, 52, 40))
        for y in range(22, 84, 5):
            off = 0 if (y // 5) % 2 else 6
            for x in range(34 + off, 126, 12):
                d.line([(x, y), (x, y + 4)], fill=(80, 36, 28))
            d.line([(34, y), (126, y)], fill=(80, 36, 28))
        d.rectangle([28, 18, 132, 23], fill=(70, 46, 34))      # mantel
        d.rectangle([48, 36, 112, 84], fill=(14, 8, 8))        # firebox
        # flames
        for i in range(9):
            fx = 54 + i * 7
            h = 14 + 10 * abs(math.sin(TAU * (p * (2 + i % 3) + i * .37))) + 6 * glow
            sw = int(round(2 * math.sin(TAU * (p * 3 + i * .5))))
            d.polygon([(fx - 5, 78), (fx + 5, 78), (fx + sw, 78 - h)], fill=(230, 90, 30))
            d.polygon([(fx - 3, 78), (fx + 3, 78), (fx + sw, 78 - h * .65)], fill=(255, 170, 40))
            d.polygon([(fx - 1, 78), (fx + 2, 78), (fx + sw, 78 - h * .35)], fill=(255, 235, 140))
        # logs
        d.rounded_rectangle([52, 76, 108, 82], radius=3, fill=(90, 56, 34))
        d.rounded_rectangle([58, 73, 102, 78], radius=3, fill=(110, 70, 42))
        # sparks
        for sx, ph, s in sparks:
            y = 74 - ((p + ph) % 1) * 38
            x = sx + int(round(2 * math.sin(TAU * (p * 2 + ph))))
            d.point((x, y), fill=(255, 200, 90))
            if s == 2:
                d.point((x + 1, y), fill=(255, 150, 60))
        frames.append(im)
    save_gif(frames, os.path.join(OUT_SCENES, "fireplace.gif"), SCALE, 90)


# ------------------------------------------------------------------ rainy window
def rain(n=32):
    rnd = random.Random(11)
    lights = [(rnd.randint(0, W), rnd.randint(30, 80), rnd.randint(3, 7),
               rnd.choice([(255, 190, 90), (255, 120, 90), (120, 180, 255), (255, 230, 160)])) for _ in range(26)]
    drops = [(rnd.randint(0, W), rnd.random(), rnd.choice([1, 2])) for _ in range(70)]
    trails = [(rnd.randint(8, W - 8), rnd.random()) for _ in range(6)]
    frames = []
    for t in range(n):
        p = t / n
        im = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(im)
        vgrad(d, (20, 24, 44), (34, 30, 52))
        # blurry city lights (bokeh)
        for x, y, r, c in lights:
            for k in range(r, 0, -1):
                d.ellipse([x - k, y - k, x + k, y + k], fill=lerp((28, 28, 50), c, (1 - k / r) * .55 + .15))
        # falling rain
        for x, ph, sp in drops:
            y = ((p * sp + ph) % 1) * (H + 10) - 5
            d.line([(x, y), (x - 1, y + 4)], fill=(150, 170, 210))
        # drops running down the glass
        for x, ph in trails:
            y = ((p + ph) % 1) * (H + 8) - 4
            d.line([(x, y - 10), (x, y)], fill=(70, 80, 110))
            d.ellipse([x - 1, y - 1, x + 2, y + 2], fill=(190, 205, 235))
        # window frame
        d.rectangle([0, 0, W - 1, H - 1], outline=(52, 40, 34), width=4)
        d.line([(W // 2, 0), (W // 2, H)], fill=(52, 40, 34), width=3)
        d.line([(0, H // 2), (W, H // 2)], fill=(52, 40, 34), width=3)
        frames.append(im)
    save_gif(frames, os.path.join(OUT_SCENES, "rain.gif"), SCALE, 70)


# ------------------------------------------------------------------ night city
def city(n=48):
    rnd = random.Random(5)
    stars = [(rnd.randint(0, W), rnd.randint(0, 40), rnd.randint(0, n - 1)) for _ in range(40)]
    buildings, x = [], 0
    while x < W:
        w = rnd.randint(10, 22)
        h = rnd.randint(22, 56)
        buildings.append((x, w, h, rnd.choice([(26, 30, 48), (32, 36, 58), (22, 26, 42)])))
        x += w + rnd.randint(0, 2)
    windows = []
    for bx, bw, bh, _ in buildings:
        for wx in range(bx + 2, bx + bw - 2, 4):
            for wy in range(H - 12 - bh + 4, H - 14, 5):
                if rnd.random() < .45:
                    windows.append((wx, wy, rnd.randint(0, n - 1), rnd.random() < .12))
    frames = []
    for t in range(n):
        p = t / n
        im = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(im)
        vgrad(d, (10, 12, 34), (48, 34, 74), 0, H - 12)
        for sx, sy, ph in stars:
            on = (t + ph) % 12 < 9
            d.point((sx, sy), fill=(230, 230, 255) if on else (90, 90, 130))
        d.ellipse([122, 8, 136, 22], fill=(250, 240, 200))       # moon
        d.ellipse([127, 6, 140, 20], fill=(18, 18, 44))
        for bx, bw, bh, c in buildings:
            d.rectangle([bx, H - 12 - bh, bx + bw, H - 12], fill=c)
        for wx, wy, ph, blink in windows:
            lit = not blink or (t + ph) % n < n // 2
            d.rectangle([wx, wy, wx + 1, wy + 2], fill=(255, 210, 110) if lit else (40, 44, 66))
        # road + cars (one loop across per animation)
        d.rectangle([0, H - 12, W, H], fill=(20, 20, 28))
        for i in range(0, W, 10):
            d.line([(i + int(p * 10) % 10, H - 6), (i + int(p * 10) % 10 + 4, H - 6)], fill=(80, 80, 90))
        cx = int(p * (W + 30)) - 15
        d.rectangle([cx, H - 11, cx + 12, H - 7], fill=(200, 60, 70))
        d.point((cx + 12, H - 9), fill=(255, 250, 200))
        cx2 = W - int(((p + .5) % 1) * (W + 30)) + 15
        d.rectangle([cx2 - 12, H - 5, cx2, H - 1], fill=(70, 140, 220))
        d.point((cx2 - 12, H - 3), fill=(255, 250, 200))
        frames.append(im)
    save_gif(frames, os.path.join(OUT_SCENES, "city.gif"), SCALE, 110)


# ------------------------------------------------------------------ pixel pet "Byte"
PW, PH = 40, 32
BG = (23, 28, 36)        # widget card colour
BODY, BODY_DARK, BELLY = (108, 196, 255), (70, 150, 220), (190, 232, 255)


def pet_frame(t, n, mood):
    p = t / n
    im = Image.new("RGB", (PW, PH), BG)
    d = ImageDraw.Draw(im)
    bob = {"idle": round(math.sin(TAU * p) * 1), "sleep": 0,
           "busy": round(math.sin(TAU * p * 4) * 1), "happy": -round(abs(math.sin(TAU * p * 2)) * 4)}[mood]
    squash = 1 if mood == "sleep" and (t // (n // 2)) % 2 else 0
    x0, y0 = 10, 9 + bob + squash
    # shadow
    sw = 9 - (abs(bob) if mood == "happy" else 0)
    d.ellipse([20 - sw, 28, 20 + sw, 30], fill=(15, 18, 24))
    # body (round blob with little ears)
    d.polygon([(x0 + 3, y0 + 2), (x0 + 6, y0 - 3), (x0 + 9, y0 + 2)], fill=BODY_DARK)
    d.polygon([(x0 + 11, y0 + 2), (x0 + 14, y0 - 3), (x0 + 17, y0 + 2)], fill=BODY_DARK)
    d.ellipse([x0, y0, x0 + 20, y0 + 19 - squash], fill=BODY)
    d.ellipse([x0 + 5, y0 + 9, x0 + 15, y0 + 18 - squash], fill=BELLY)
    # face
    ey = y0 + 7
    if mood == "sleep":
        d.line([(x0 + 5, ey), (x0 + 8, ey)], fill=(20, 30, 50))
        d.line([(x0 + 12, ey), (x0 + 15, ey)], fill=(20, 30, 50))
        zs = [(30, 6), (33, 3), (36, 0)]
        k = (t * 3 // n) % 3
        for i in range(k + 1):
            zx, zy = zs[i]
            d.line([(zx, zy), (zx + 2, zy), (zx, zy + 2), (zx + 2, zy + 2)], fill=(200, 210, 240))
    else:
        blink = mood == "idle" and t % n in (n - 2, n - 1)
        if blink:
            d.line([(x0 + 5, ey), (x0 + 7, ey)], fill=(20, 30, 50))
            d.line([(x0 + 13, ey), (x0 + 15, ey)], fill=(20, 30, 50))
        elif mood == "happy":
            d.line([(x0 + 5, ey + 1), (x0 + 6, ey), (x0 + 7, ey + 1)], fill=(20, 30, 50))
            d.line([(x0 + 13, ey + 1), (x0 + 14, ey), (x0 + 15, ey + 1)], fill=(20, 30, 50))
        else:
            d.rectangle([x0 + 5, ey - 1, x0 + 7, ey + 1], fill=(20, 30, 50))
            d.rectangle([x0 + 13, ey - 1, x0 + 15, ey + 1], fill=(20, 30, 50))
            d.point((x0 + 6, ey - 1), fill=(255, 255, 255))
            d.point((x0 + 14, ey - 1), fill=(255, 255, 255))
        d.point((x0 + 3, ey + 3), fill=(255, 150, 170))
        d.point((x0 + 17, ey + 3), fill=(255, 150, 170))
        if mood == "happy":
            d.line([(x0 + 8, ey + 4), (x0 + 10, ey + 6), (x0 + 12, ey + 4)], fill=(20, 30, 50))
            hy = 6 - (t * 6 // n)
            d.point((33, hy), fill=(255, 90, 120)); d.point((35, hy), fill=(255, 90, 120))
            d.line([(33, hy + 1), (35, hy + 1)], fill=(255, 90, 120)); d.point((34, hy + 2), fill=(255, 90, 120))
        elif mood == "busy":
            d.line([(x0 + 8, ey + 5), (x0 + 12, ey + 5)], fill=(20, 30, 50))
            # sweat drop + little laptop
            sy = y0 + 2 + (t * 4 // n) % 3
            d.point((x0 + 19, sy), fill=(150, 210, 255)); d.point((x0 + 19, sy + 1), fill=(150, 210, 255))
            d.rectangle([2, 22, 9, 26], fill=(80, 90, 110)); d.rectangle([3, 23, 8, 25], fill=(120, 220, 160) if t % 2 else (90, 180, 130))
            d.line([(1, 27), (10, 27)], fill=(60, 66, 80))
        else:
            d.point((x0 + 10, ey + 4), fill=(20, 30, 50))
            d.line([(x0 + 9, ey + 5), (x0 + 11, ey + 5)], fill=(20, 30, 50))
    # feet
    d.rectangle([x0 + 4, y0 + 18 - squash, x0 + 7, y0 + 19 - squash], fill=BODY_DARK)
    d.rectangle([x0 + 13, y0 + 18 - squash, x0 + 16, y0 + 19 - squash], fill=BODY_DARK)
    return im


def pets():
    for mood, n, ms in (("idle", 16, 120), ("sleep", 16, 220), ("busy", 12, 80), ("happy", 12, 90)):
        frames = [pet_frame(t, n, mood) for t in range(n)]
        save_gif(frames, os.path.join(OUT_PET, mood + ".gif"), 5, ms)


if __name__ == "__main__":
    os.makedirs(OUT_SCENES, exist_ok=True)
    os.makedirs(OUT_PET, exist_ok=True)
    aquarium(); fireplace(); rain(); city(); pets()
