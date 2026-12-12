# Generate the in-world posters/signs (our own artwork) into assets/generated/. Usage: python3 make_posters.py
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets', 'generated')
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FC = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'


def font(sz, cond=False):
    p = FC if cond and os.path.exists(FC) else F
    return ImageFont.truetype(p, sz)


def grain(im, amt=10, seed=1):
    rnd = random.Random(seed); px = im.load(); w, h = im.size
    for _ in range(w * h // 6):
        x, y = rnd.randrange(w), rnd.randrange(h); r, g, b = px[x, y][:3]; d = rnd.randint(-amt, amt)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    return im


def centered(d, y, s, f, fill, w):
    tw = d.textlength(s, font=f); d.text(((w - tw) / 2, y), s, font=f, fill=fill)


def pizza_poster():
    w, h = 600, 850; im = Image.new('RGB', (w, h), (245, 205, 120)); d = ImageDraw.Draw(im)
    for i in range(14):   # sunburst
        a0, a1 = i * math.pi / 7, i * math.pi / 7 + math.pi / 14
        d.polygon([(w / 2, 470), (w / 2 + 900 * math.cos(a0), 470 + 900 * math.sin(a0)), (w / 2 + 900 * math.cos(a1), 470 + 900 * math.sin(a1))], fill=(240, 180, 90))
    d.ellipse((110, 230, 490, 610), fill=(200, 120, 40)); d.ellipse((130, 250, 470, 590), fill=(235, 190, 80))
    rnd = random.Random(4)
    for _ in range(11):
        x, y = rnd.randint(170, 420), rnd.randint(290, 540); d.ellipse((x, y, x + 46, y + 46), fill=(180, 30, 25))
    for k in range(6):
        a = k * math.pi / 3; d.line((300, 420, 300 + 170 * math.cos(a), 420 + 170 * math.sin(a)), fill=(200, 120, 40), width=4)
    centered(d, 50, 'PIZZA', font(120), (170, 25, 20), w); centered(d, 170, 'NIGHT', font(60), (60, 30, 20), w)
    centered(d, 650, 'EVERY NIGHT', font(54), (60, 30, 20), w); centered(d, 730, 'IS PIZZA NIGHT', font(44), (170, 25, 20), w)
    return grain(im, 12, 2)


def game_poster():
    w, h = 600, 850; im = Image.new('RGB', (w, h), (20, 12, 45)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h; d.line((0, y, w, y), fill=(int(20 + 90 * t), int(12 + 20 * t), int(45 + 60 * (1 - t))))
    rnd = random.Random(7)
    for _ in range(120):
        x, y = rnd.randrange(w), rnd.randrange(500); r = rnd.choice((1, 1, 2)); d.ellipse((x, y, x + r, y + r), fill=(255, 255, 230))
    d.ellipse((150, 260, 450, 560), fill=(255, 120, 60)); d.ellipse((170, 280, 430, 540), fill=(255, 170, 80))
    for i in range(12):   # grid floor
        y = 600 + i * i * 2.2; d.line((0, y, w, y), fill=(255, 60, 200), width=2)
    for i in range(-8, 9):
        d.line((w / 2 + i * 20, 600, w / 2 + i * 140, h), fill=(255, 60, 200), width=2)
    centered(d, 60, 'GALAXY', font(96), (90, 240, 255), w); centered(d, 160, 'LOAFERS', font(80), (255, 90, 210), w)
    centered(d, 780, 'PLAYER 1  READY?', font(34, True), (255, 240, 120), w)
    return grain(im, 8, 3)


def gym_poster(line1='NO PAIN', line2='NO GAIN', sub='IRON TEMPLE GYM'):
    w, h = 600, 850; im = Image.new('RGB', (w, h), (18, 18, 20)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (w, 0), (w, 260), (0, 420)], fill=(200, 25, 25))
    d.rectangle((140, 470, 460, 500), fill=(220, 220, 220))                       # barbell
    for x in (110, 150, 410, 450):
        d.rectangle((x - 18, 410, x + 18, 560), fill=(235, 235, 235))
    centered(d, 70, line1, font(96), (255, 255, 255), w); centered(d, 200, line2, font(96), (20, 20, 20), w)
    centered(d, 640, sub, font(48, True), (200, 25, 25), w); centered(d, 720, 'OPEN 24/7', font(40), (230, 230, 230), w)
    return grain(im, 10, 5)


def sign_pizzeria():
    w, h = 1200, 300; im = Image.new('RGB', (w, h), (25, 10, 8)); d = ImageDraw.Draw(im)
    centered(d, 40, "TONY'S PIZZA", font(170, True), (255, 210, 120), w)
    return im


if __name__ == '__main__':
    for name, fn in (('poster_pizza', pizza_poster), ('poster_game', game_poster), ('poster_gym', gym_poster),
                     ('poster_gym2', lambda: gym_poster('LIGHT', 'WEIGHT', 'BABY!')), ('sign_pizzeria', sign_pizzeria)):
        fn().save(os.path.join(OUT, name + '.png'))
    print('ok', sorted(os.listdir(OUT)))
