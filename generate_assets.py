#!/usr/bin/env python3
"""Generate 90s-style pixel-art/GIF assets for the intersectional feminism page.
Run once with `python3 generate_assets.py` to (re)build everything in assets/.
"""
import random
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = "assets"

# ---- palette (90s neon galaxy theme) --------------------------------------
BG = (6, 0, 20)              # page background match, used as GIF matte color
FUCHSIA = (255, 10, 200)
FUCHSIA_LIGHT = (255, 140, 235)
CYAN = (25, 235, 255)
CYAN_LIGHT = (170, 250, 255)
YELLOW = (255, 225, 60)
PURPLE = (155, 40, 255)
GREEN = (60, 255, 140)
WHITE = (255, 255, 255)
SKIN_A = (240, 190, 150)
SKIN_B = (120, 75, 50)
HAIR_A = (40, 20, 60)
HAIR_B = (20, 10, 15)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

random.seed(7)


def font(size):
    return ImageFont.truetype(FONT_BOLD, size)


def pixel_text(text, fontsize, scale, fill, stroke_width=0, stroke_fill=None):
    """Render bold text small then NEAREST-upscale for a blocky retro-GIF look."""
    f = font(fontsize)
    tmp = Image.new("RGBA", (1, 1))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=f, stroke_width=stroke_width)
    w, h = bbox[2] - bbox[0] + 4, bbox[3] - bbox[1] + 4
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((-bbox[0] + 2, -bbox[1] + 2), text, font=f, fill=fill,
            stroke_width=stroke_width, stroke_fill=stroke_fill)
    return img.resize((w * scale, h * scale), Image.NEAREST)


def fit_pixel_text(text, max_width, fontsize, scale, fill, min_fontsize=8, **kw):
    """pixel_text that shrinks fontsize until it fits max_width."""
    size = fontsize
    img = pixel_text(text, size, scale, fill, **kw)
    while img.width > max_width and size > min_fontsize:
        size -= 1
        img = pixel_text(text, size, scale, fill, **kw)
    return img


def glow(size, draw_fn, blur=8):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def save_gif(frames_rgb, path, duration=140, loop=0):
    pframes = [f.convert("P", palette=Image.ADAPTIVE, colors=160) for f in frames_rgb]
    pframes[0].save(path, save_all=True, append_images=pframes[1:],
                     duration=duration, loop=loop, optimize=False, disposal=2)


def matte(size):
    return Image.new("RGBA", size, (*BG, 255))


def border_frame(img, c1=FUCHSIA, c2=CYAN, w=3):
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = 0, 0, img.width - 1, img.height - 1
    d.rectangle([x1, y1, x2, y2], outline=c1, width=w)
    d.rectangle([x1 + w, y1 + w, x2 - w, y2 - w], outline=c2, width=1)
    return img


# =============================================================================
# 1. Tileable starfield background
# =============================================================================
def make_starfield():
    size = 340
    img = Image.new("RGB", (size, size), BG)

    nebula = Image.new("RGB", (size, size), (0, 0, 0))
    nd = ImageDraw.Draw(nebula)
    for _ in range(5):
        cx, cy = random.randint(0, size), random.randint(0, size)
        r = random.randint(50, 100)
        col = random.choice([(55, 0, 85), (0, 35, 80), (80, 0, 55), (35, 0, 60)])
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                nd.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r), fill=col)
    nebula = nebula.filter(ImageFilter.GaussianBlur(35))
    img = Image.blend(img, nebula, 0.55)
    draw = ImageDraw.Draw(img)

    star_colors = [WHITE, WHITE, WHITE, (200, 220, 255), (255, 220, 245), CYAN_LIGHT]
    for _ in range(170):
        x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        r = random.choice([0, 0, 0, 0, 1, 1, 1, 2])
        col = random.choice(star_colors)
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                xx, yy = x + ox, y + oy
                if r == 0:
                    if 0 <= xx < size and 0 <= yy < size:
                        img.putpixel((xx, yy), col)
                else:
                    draw.ellipse((xx - r, yy - r, xx + r, yy + r), fill=col)

    # a handful of bigger 4-point twinkle stars
    for _ in range(9):
        x, y = random.randint(10, size - 10), random.randint(10, size - 10)
        col = random.choice([WHITE, CYAN_LIGHT, (255, 225, 250)])
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                xx, yy = x + ox, y + oy
                draw.line((xx - 4, yy, xx + 4, yy), fill=col, width=1)
                draw.line((xx, yy - 4, xx, yy + 4), fill=col, width=1)
                draw.point((xx, yy), fill=WHITE)

    img.save(f"{OUT}/stars_bg.png")
    print("stars_bg.png done")


# =============================================================================
# 2. Pixel-art fairies (2 colorways) with fluttering wings + twinkling sparkles
# =============================================================================
def draw_fairy_body(d, dress_color, dress_shade, skin, hair, wing_state):
    # low-res logical grid ~26x34
    # wings (behind body)
    if wing_state == 0:
        d.ellipse((-3, 13, 9, 25), fill=(*WHITE, 90))
        d.ellipse((17, 13, 29, 25), fill=(*WHITE, 90))
    else:
        d.ellipse((2, 11, 9, 21), fill=(*WHITE, 90))
        d.ellipse((17, 11, 24, 21), fill=(*WHITE, 90))

    # dress
    d.polygon([(10, 15), (16, 15), (21, 30), (5, 30)], fill=dress_color)
    d.polygon([(16, 15), (21, 30), (16, 30)], fill=dress_shade)
    # sleeve poofs
    d.ellipse((7, 14, 11, 18), fill=dress_color)
    d.ellipse((15, 14, 19, 18), fill=dress_color)
    # boots
    d.rectangle((7, 29, 10, 33), fill=HAIR_B)
    d.rectangle((16, 29, 19, 33), fill=HAIR_B)
    # head + hair
    d.ellipse((7, 3, 19, 15), fill=hair)
    d.ellipse((8, 6, 18, 16), fill=skin)
    d.ellipse((4, 7, 9, 12), fill=hair)
    d.ellipse((17, 7, 22, 12), fill=hair)
    # eyes
    d.point((11, 10), fill=HAIR_B)
    d.point((15, 10), fill=HAIR_B)
    # wand
    d.line((20, 22, 25, 8), fill=YELLOW, width=1)


def make_fairy(name, dress_color, dress_shade, skin, hair, sparkle_colors):
    scale = 6
    lw, lh = 30, 36
    W, H = lw * scale, lh * scale
    sparkle_anchors = [
        (W - 8, 40), (14, 20), (W - 30, H - 60), (30, H - 40),
        (W // 2, 8), (W - 15, H - 90),
    ]
    frames = []
    n_frames = 6
    for i in range(n_frames):
        low = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(low, "RGBA")
        draw_fairy_body(ld, dress_color, dress_shade, skin, hair, wing_state=i % 2)
        char = low.resize((W, H), Image.NEAREST)

        frame = matte((W, H))

        # glow halo behind wings/wand
        def wing_glow(d, i=i):
            cx = W // 2
            d.ellipse((cx - 70, 70, cx + 70, 170), fill=(*dress_color, 70))
        frame.alpha_composite(glow((W, H), wing_glow, blur=18))

        frame.alpha_composite(char)

        # twinkling sparkles
        active = [(i + j) % len(sparkle_anchors) < 3 for j in range(len(sparkle_anchors))]
        for on, (sx, sy) in zip(active, sparkle_anchors):
            if not on:
                continue
            col = random.Random(f"{name}{sx}{sy}").choice(sparkle_colors)
            r = random.Random(f"{name}{sx}{sy}{i}").choice([3, 4, 5])

            def spark_glow(d, sx=sx, sy=sy, col=col, r=r):
                d.ellipse((sx - r * 3, sy - r * 3, sx + r * 3, sy + r * 3), fill=(*col, 120))
            frame.alpha_composite(glow((W, H), spark_glow, blur=6))
            d = ImageDraw.Draw(frame)
            d.line((sx - r, sy, sx + r, sy), fill=col, width=2)
            d.line((sx, sy - r, sx, sy + r), fill=col, width=2)
            d.point((sx, sy), fill=WHITE)

        frames.append(frame.convert("RGB"))

    out_frames = [border_frame(f.convert("RGBA")).convert("RGB") for f in frames]
    save_gif(out_frames, f"{OUT}/{name}.gif", duration=160)
    print(f"{name}.gif done")


# =============================================================================
# 3. Glowing badge gif ("texto que brilla")
# =============================================================================
def make_glow_badge(text, out_name):
    base = pixel_text(text, 20, 3, FUCHSIA_LIGHT)
    W, H = base.width + 40, base.height + 30
    frames = []
    pulses = [4, 10, 18, 24, 18, 10]
    colors = [FUCHSIA_LIGHT, FUCHSIA_LIGHT, WHITE, FUCHSIA, WHITE, FUCHSIA_LIGHT]
    for blur, col in zip(pulses, colors):
        frame = matte((W, H))
        txt = pixel_text(text, 20, 3, col)
        pos = ((W - txt.width) // 2, (H - txt.height) // 2)

        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        halo.paste(txt, pos, txt)
        halo = halo.filter(ImageFilter.GaussianBlur(blur))
        frame.alpha_composite(halo)
        frame.alpha_composite(halo)
        frame.paste(txt, pos, txt)
        frame = border_frame(frame, c1=FUCHSIA, c2=CYAN, w=2)
        frames.append(frame.convert("RGB"))
    save_gif(frames, f"{OUT}/{out_name}.gif", duration=170)
    print(f"{out_name}.gif done")


# =============================================================================
# 4. Bottom "thanks for visiting" animated banner (classic 468x60)
# =============================================================================
def make_thanks_banner():
    W, H = 468, 60
    text = "♥ ¡GRACIAS POR TU VISITA! ♥"
    txt = fit_pixel_text(text, W - 50, 16, 2, WHITE, stroke_width=2, stroke_fill=(10, 0, 15))
    grad_sets = [
        [(60, 0, 90), (150, 0, 140), (255, 10, 200)],
        [(0, 40, 90), (0, 150, 170), (25, 235, 255)],
        [(90, 0, 60), (150, 40, 255), (255, 10, 200)],
    ]
    frames = []
    n = 6
    for i in range(n):
        colors = grad_sets[i % len(grad_sets)]
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        for x in range(W):
            t = x / W
            seg = t * (len(colors) - 1)
            idx = min(int(seg), len(colors) - 2)
            local = seg - idx
            c0, c1 = colors[idx], colors[idx + 1]
            col = tuple(int(c0[k] + (c1[k] - c0[k]) * local) for k in range(3))
            ImageDraw.Draw(frame).line((x, 0, x, H), fill=(*col, 255))
        d = ImageDraw.Draw(frame)
        pos = ((W - txt.width) // 2, (H - txt.height) // 2)
        frame.paste(txt, pos, txt)

        for k in range(10):
            rx = (k * 47 + i * 23) % W
            ry = (k * 17 + i * 11) % H
            s = 2 if k % 3 else 3
            col = random.Random(f"tb{k}").choice([WHITE, YELLOW, CYAN_LIGHT])
            d.line((rx - s, ry, rx + s, ry), fill=col, width=1)
            d.line((rx, ry - s, rx, ry + s), fill=col, width=1)

        frame = border_frame(frame, c1=WHITE, c2=FUCHSIA, w=2)
        frames.append(frame.convert("RGB"))
    save_gif(frames, f"{OUT}/thanks_banner.gif", duration=180)
    print("thanks_banner.gif done")


# =============================================================================
# 5. Rainbow divider bar
# =============================================================================
def make_divider():
    W, H = 400, 10
    hues = [(255, 0, 130), (255, 140, 0), (255, 240, 0), (60, 255, 90),
            (0, 210, 255), (140, 60, 255)]
    frames = []
    for shift in range(len(hues)):
        frame = Image.new("RGB", (W, H))
        seq = hues[shift:] + hues[:shift]
        seg = W / len(seq)
        d = ImageDraw.Draw(frame)
        for i in range(W):
            idx = int((i / seg)) % len(seq)
            nxt = seq[(idx + 1) % len(seq)]
            cur = seq[idx]
            local = (i / seg) - int(i / seg)
            col = tuple(int(cur[k] + (nxt[k] - cur[k]) * local) for k in range(3))
            d.line((i, 0, i, H), fill=col)
        frames.append(frame)
    save_gif(frames, f"{OUT}/divider.gif", duration=110)
    print("divider.gif done")


# =============================================================================
# 6. "Under construction" badge
# =============================================================================
def make_under_construction():
    W, H = 260, 46
    frames = []
    for i in range(6):
        frame = Image.new("RGB", (W, H), YELLOW)
        d = ImageDraw.Draw(frame)
        stripe_w = 14
        offset = (i * 4) % (stripe_w * 2)
        for x in range(-stripe_w * 2, W + stripe_w * 2, stripe_w * 2):
            d.polygon([(x + offset, 0), (x + stripe_w + offset, 0),
                       (x - H + stripe_w + offset, H), (x - H + offset, H)], fill=(20, 15, 0))
        show_text = i % 2 == 0
        label = "✦ EN CONSTRUCCIÓN ✦"
        fill = (20, 15, 0) if show_text else (255, 255, 255)
        txt = fit_pixel_text(label, W - 40, 13, 2, fill)
        pos = ((W - txt.width) // 2, (H - txt.height) // 2)
        band = Image.new("RGB", (txt.width + 12, txt.height + 6), (20, 15, 0) if not show_text else (0, 0, 0))
        frame.paste(band, (pos[0] - 6, pos[1] - 3))
        frame.paste(txt, pos, txt)
        frame = border_frame(frame.convert("RGBA"), c1=(20, 15, 0), c2=(20, 15, 0), w=2).convert("RGB")
        frames.append(frame)
    save_gif(frames, f"{OUT}/under_construction.gif", duration=220)
    print("under_construction.gif done")


# =============================================================================
# 7. Intersectionality Venn diagram (the "photo")
# =============================================================================
def make_intersectionality():
    size = (620, 600)
    circles = [
        ("GÉNERO", FUCHSIA, (250, 260), 115),
        ("RAZA", CYAN, (370, 260), 115),
        ("CLASE", YELLOW, (250, 370), 115),
        ("SEXUALIDAD", PURPLE, (370, 370), 115),
    ]
    label_anchors = {
        "GÉNERO": (165, 110),
        "RAZA": (455, 110),
        "CLASE": (165, 535),
        "SEXUALIDAD": (455, 535),
    }
    rgb = Image.new("RGB", size, (0, 0, 0))
    alpha = Image.new("L", size, 0)
    for _, color, center, r in circles:
        layer = Image.new("RGB", size, (0, 0, 0))
        ImageDraw.Draw(layer).ellipse(
            (center[0] - r, center[1] - r, center[0] + r, center[1] + r), fill=color)
        rgb = ImageChops.screen(rgb, layer)
        mlayer = Image.new("L", size, 0)
        ImageDraw.Draw(mlayer).ellipse(
            (center[0] - r, center[1] - r, center[0] + r, center[1] + r), fill=175)
        alpha = ImageChops.lighter(alpha, mlayer)

    result = Image.merge("RGBA", (*rgb.split(), alpha))

    # bright outlines
    d = ImageDraw.Draw(result)
    for label, color, center, r in circles:
        d.ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r),
                   outline=(*color, 255), width=3)

    # labels, centered on their anchor points so word length can't break the layout
    for label, color, center, r in circles:
        ax, ay = label_anchors[label]
        txt = fit_pixel_text(label, 260, 15, 2, WHITE)
        result.alpha_composite(txt, (ax - txt.width // 2, ay - txt.height // 2))

    title = fit_pixel_text("INTERSECCIONALIDAD", size[0] - 60, 26, 3, WHITE)
    result.alpha_composite(title, ((size[0] - title.width) // 2, 12))

    # sparkle decorations scattered around the diagram
    for _ in range(20):
        x, y = random.randint(10, size[0] - 10), random.randint(10, size[1] - 10)
        d.point((x, y), fill=WHITE)

    result.save(f"{OUT}/intersectionality.png")
    print("intersectionality.png done")


# =============================================================================
# 8. Silhouette protest-crowd "photo"
# =============================================================================
def make_marcha():
    W, H = 560, 320
    img = Image.new("RGB", (W, H), (0, 0, 0))
    top = (30, 0, 60)
    mid = (170, 20, 130)
    bot = (255, 110, 60)
    for y in range(H):
        t = y / H
        if t < 0.6:
            local = t / 0.6
            col = tuple(int(top[k] + (mid[k] - top[k]) * local) for k in range(3))
        else:
            local = (t - 0.6) / 0.4
            col = tuple(int(mid[k] + (bot[k] - mid[k]) * local) for k in range(3))
        ImageDraw.Draw(img).line((0, y, W, y), fill=col)

    # sun / moon glow
    sun_glow = glow((W, H), lambda dd: dd.ellipse((W // 2 - 70, 40, W // 2 + 70, 180), fill=(255, 230, 180, 160)), blur=25)
    img = Image.alpha_composite(img.convert("RGBA"), sun_glow).convert("RGB")
    ImageDraw.Draw(img).ellipse((W // 2 - 45, 70, W // 2 + 45, 160), fill=(255, 245, 220))

    # distant stars in the upper dusk sky
    for _ in range(25):
        x, y = random.randint(0, W), random.randint(0, int(H * 0.35))
        img.putpixel((x, y), WHITE)

    # silhouette crowd
    ground_y = H - 20
    x = -20
    rng = random.Random(99)
    while x < W + 20:
        height = rng.randint(70, 130)
        width = rng.randint(22, 34)
        top_y = ground_y - height
        body = [(x, ground_y), (x, top_y + 22), (x + width * 0.2, top_y + 8),
                (x + width * 0.5, top_y), (x + width * 0.8, top_y + 8),
                (x + width, top_y + 22), (x + width, ground_y)]
        ImageDraw.Draw(img).polygon(body, fill=(8, 3, 15))
        head_r = width * 0.22
        head_cx = x + width * 0.5
        head_cy = top_y - head_r * 0.6
        ImageDraw.Draw(img).ellipse((head_cx - head_r, head_cy - head_r,
                                      head_cx + head_r, head_cy + head_r), fill=(8, 3, 15))
        if rng.random() < 0.6:
            arm_side = 1 if rng.random() < 0.5 else -1
            shoulder = (x + width * 0.5 + arm_side * width * 0.25, top_y + 20)
            fist = (shoulder[0] + arm_side * 6, top_y - head_r * 1.6 - rng.randint(0, 20))
            ImageDraw.Draw(img).line([shoulder, fist], fill=(8, 3, 15), width=max(3, int(width * 0.16)))
            ImageDraw.Draw(img).ellipse((fist[0] - 6, fist[1] - 6, fist[0] + 6, fist[1] + 6), fill=(8, 3, 15))
        x += width + rng.randint(-6, 4)

    # a few sparkles drifting over the march
    for _ in range(10):
        sx, sy = random.randint(20, W - 20), random.randint(20, H - 140)
        col = random.choice([FUCHSIA_LIGHT, CYAN_LIGHT, YELLOW])
        ImageDraw.Draw(img).line((sx - 3, sy, sx + 3, sy), fill=col, width=1)
        ImageDraw.Draw(img).line((sx, sy - 3, sx, sy + 3), fill=col, width=1)

    img.save(f"{OUT}/marcha.png")
    print("marcha.png done")


# =============================================================================
# 9. 7-segment counter digits, 0-9
# =============================================================================
SEGMENTS = {
    '0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc',
    '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg',
}


def make_digits():
    W, H, t = 34, 58, 6
    seg_boxes = {
        'a': (t, 0, W - t, t),
        'g': (t, H // 2 - t // 2, W - t, H // 2 + t // 2),
        'd': (t, H - t, W - t, H),
        'f': (0, t, t, H // 2),
        'b': (W - t, t, W, H // 2),
        'e': (0, H // 2, t, H - t),
        'c': (W - t, H // 2, W, H - t),
    }
    for digit, segs in SEGMENTS.items():
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        def draw_segs(d, segs=segs):
            for s in segs:
                d.rectangle(seg_boxes[s], fill=(*FUCHSIA, 255))
        halo = glow((W, H), draw_segs, blur=4)
        img.alpha_composite(halo)
        img.alpha_composite(halo)
        d = ImageDraw.Draw(img)
        for s in segs:
            d.rectangle(seg_boxes[s], fill=(*FUCHSIA_LIGHT, 255))
        img.save(f"{OUT}/digit_{digit}.png")
    print("digits done")


if __name__ == "__main__":
    make_starfield()
    make_fairy("fairy_fuchsia", FUCHSIA, (140, 0, 110), SKIN_A, HAIR_A,
                [WHITE, YELLOW, CYAN_LIGHT, FUCHSIA_LIGHT])
    make_fairy("fairy_cyan", CYAN, (0, 130, 150), SKIN_B, (30, 15, 10),
                [WHITE, YELLOW, FUCHSIA_LIGHT, CYAN_LIGHT])
    make_glow_badge("✧ ¡BIENVENID@S, VIAJERA! ✧", "glow_badge_welcome")
    make_glow_badge("★ ¡JUNTAS SOMOS MÁS FUERTES! ★", "glow_badge_sisterhood")
    make_thanks_banner()
    make_divider()
    make_under_construction()
    make_intersectionality()
    make_marcha()
    make_digits()
    print("ALL DONE")
