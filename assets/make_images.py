"""Regenerate the banner, social preview and plugin icon. Needs Pillow and the Inter font."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = "/usr/share/fonts/opentype/inter/"
BG, FG, MUTED, A, B = (11, 13, 23), (245, 246, 252), (148, 155, 178), (124, 108, 255), (46, 230, 200)

def font(name, size):
    return ImageFont.truetype(F + name + ".otf", size)

def mix(t):
    return tuple(round(a + (b - a) * t) for a, b in zip(A, B))

def gradient(size):
    w, h = size
    row = Image.new("RGB", (w, 1))
    row.putdata([mix(x / max(1, w - 1)) for x in range(w)])
    return row.resize((w, h))

def canvas(w, h):
    img = Image.new("RGB", (w, h), BG)
    glow = Image.new("RGB", (w, h), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((-w * .15, -h * .7, w * .45, h * .55), fill=(38, 30, 92))
    g.ellipse((w * .6, h * .45, w * 1.15, h * 1.6), fill=(10, 62, 66))
    return Image.blend(img, glow.filter(ImageFilter.GaussianBlur(h // 5)), .9)

def banner(w, h, path):
    s = 2  # supersample for smooth edges
    W, H = w * s, h * s
    img = canvas(W, H)
    d = ImageDraw.Draw(img)

    word, f = "memento", font("InterDisplay-Black", int(W * .15))
    box = d.textbbox((0, 0), word, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y = (W - tw) // 2, int(H * .16)
    # outlines of "older versions" trailing behind the wordmark
    for i, t in ((3, .20), (2, .34), (1, .52)):
        edge = tuple(round(b + (c - b) * t) for b, c in zip(BG, A))
        d.text((x - box[0] - i * W * .017, y - box[1]), word, font=f,
               fill=BG, stroke_width=2 * s, stroke_fill=edge)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((x - box[0], y - box[1]), word, font=f, fill=255)
    fill = Image.new("RGB", (W, H), BG)
    fill.paste(gradient((tw, H)), (x, 0))
    img.paste(fill, (0, 0), mask)

    def center(text, fnt, cy, color, cx=W / 2):
        d.text((cx, cy), text, font=fnt, fill=color, anchor="mm")

    center("Time travel for your AI agent", font("InterDisplay-SemiBold", int(W * .034)), y + th + H * .12, FG)

    ly, x0, x1 = int(H * .80), W * .14, W * .86
    for px in range(int(x0), int(x1)):
        d.line((px, ly, px + 1, ly), fill=mix((px - x0) / (x1 - x0)), width=3 * s)
    years = ["2008", "2012", "2016", "2020", "2026"]
    for i, year in enumerate(years):
        cx = x0 + (x1 - x0) * i / (len(years) - 1)
        r = 9 * s
        d.ellipse((cx - r, ly - r, cx + r, ly + r), fill=BG, outline=mix(i / 4), width=4 * s)
        center(year, font("Inter-Medium", int(W * .017)), ly + H * .085, MUTED, cx)
    img.resize((w, h), Image.LANCZOS).save(path)

def icon(path, n=1024):
    img = canvas(n, n)
    mask = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(mask)
    d.text((n / 2, n * .46), "m", font=font("InterDisplay-Black", int(n * .72)), fill=255, anchor="mm")
    img.paste(gradient((n, n)), (0, 0), mask)
    d = ImageDraw.Draw(img)
    for i in range(4):
        cx, r = n * (.29 + .14 * i), n * .022
        d.ellipse((cx - r, n * .81 - r, cx + r, n * .81 + r), fill=mix(i / 3))
    img.save(path)

banner(1600, 640, "assets/banner.png")
banner(1280, 640, "assets/social-preview.png")
icon("plugins/memento/.claude-plugin/icon.png")
