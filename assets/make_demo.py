"""Draw assets/demo.gif from the real example in the README. An illustration, not a screen recording. Needs Pillow."""
from PIL import Image, ImageDraw, ImageFont

F = "/usr/share/fonts/opentype/inter/"
BG, BAR, FG, MUTED, A, B = (11, 13, 23), (22, 25, 40), (235, 237, 246), (140, 147, 170), (124, 108, 255), (46, 230, 200)
W, H = 960, 540
QUESTION = "How did the GitHub home page change since 2012?"
ROWS = [("2012", "GitHub is the best way to collaborate with others", "20120612150442"),
        ("2016", "How people build software", "20160602012102"),
        ("2020", "Built for developers", "20200601004049"),
        ("2024", "Let's build from here", "20240601000114"),
        ("2026", "The future of building happens together", "20260601001858")]


def font(name, size):
    return ImageFont.truetype(F + name + ".otf", size)


BOLD, TEXT, SMALL = font("Inter-SemiBold", 24), font("Inter-Regular", 22), font("Inter-Regular", 17)


def frame(typed, rows, note):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 48), fill=BAR)
    for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        d.ellipse((20 + i * 24, 18, 32 + i * 24, 30), fill=c)
    d.text((W / 2, 24), "memento", font=BOLD, fill=FG, anchor="mm")
    d.text((36, 82), ">", font=BOLD, fill=B, anchor="lm")
    d.text((62, 82), typed, font=TEXT, fill=FG, anchor="lm")
    if typed != QUESTION:
        x = 64 + d.textlength(typed, font=TEXT)
        d.rectangle((x, 70, x + 10, 94), fill=A)
    if note:
        d.text((36, 128), note, font=SMALL, fill=MUTED, anchor="lm")
    for i, (year, headline, stamp) in enumerate(ROWS[:rows]):
        y = 162 + i * 64
        d.rounded_rectangle((36, y, W - 36, y + 54), 10, fill=BAR)
        d.text((56, y + 27), year, font=BOLD, fill=A if i % 2 == 0 else B, anchor="lm")
        d.text((140, y + 17), headline, font=TEXT, fill=FG, anchor="lm")
        d.text((140, y + 40), "web.archive.org/web/" + stamp + "/github.com", font=SMALL, fill=MUTED, anchor="lm")
    d.text((W / 2, H - 22), "Shortened example from a live run. Animated illustration.", font=SMALL, fill=MUTED, anchor="mm")
    return img


frames, times = [], []


def add(img, ms):
    frames.append(img)
    times.append(ms)


for n in range(0, len(QUESTION) + 1, 2):
    add(frame(QUESTION[:n], 0, ""), 70)
add(frame(QUESTION, 0, ""), 600)
add(frame(QUESTION, 0, "Reading web archive snapshots..."), 1200)
for n in range(1, len(ROWS) + 1):
    add(frame(QUESTION, n, "One snapshot per year, each with a link"), 700)
times[-1] = 5000
frames[0].save("assets/demo.gif", save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
frames[-1].save("/tmp/demo_last.png")
