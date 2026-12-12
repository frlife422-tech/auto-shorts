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
    centered(d, 70, "TONY'S PIZZA", font(132, True), (255, 210, 120), w)
    return im


def _glow(d, box, col, r=60):
    """Soft additive glow around box (screen-blended onto the image d draws on)."""
    im = d._image; lay = Image.new('RGB', im.size, (0, 0, 0)); g = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box; g.ellipse((x0 - r * 0.3, y0 - r * 0.3, x1 + r * 0.3, y1 + r * 0.3), fill=col)
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.6))
    from PIL import ImageChops
    im.paste(ImageChops.screen(im, lay))


def _room_base(w, h, wall, floor, seed):
    im = Image.new('RGB', (w, h), wall); d = ImageDraw.Draw(im)
    for y in range(h):   # light falls off from the ceiling down
        t = y / h; c = tuple(int(v * (1.05 - 0.55 * t)) for v in wall); d.line((0, y, w, y), fill=c)
    d.rectangle((0, int(h * 0.78), w, h), fill=floor)
    return im, d


def win_room(kind, seed):
    """Out-of-focus room seen through an apartment window (for the facade glass)."""
    rnd = random.Random(seed * 7919 + 13); w, h = 256, 400
    if kind == 'warm':
        im, d = _room_base(w, h, (205, 150, 95), (90, 60, 40), seed)
        lx = rnd.randint(40, 200); d.rectangle((lx - 3, 60, lx + 3, 150), fill=(60, 40, 30)); d.ellipse((lx - 30, 30, lx + 30, 80), fill=(255, 225, 170))
        for _ in range(rnd.randint(1, 3)):   # furniture silhouettes
            x = rnd.randint(-40, 200); d.rectangle((x, int(h * 0.55), x + rnd.randint(60, 140), int(h * 0.82)), fill=(70, 45, 35))
        if rnd.random() < 0.6:
            x = rnd.randint(20, 160); d.rectangle((x, 120, x + 70, 210), fill=(120, 80, 50)); d.rectangle((x + 6, 126, x + 64, 204), fill=(180, 130, 80))
    elif kind == 'cool':
        im, d = _room_base(w, h, (150, 170, 200), (60, 65, 75), seed)
        d.rectangle((0, 0, w, 18), fill=(230, 240, 255))
        for _ in range(rnd.randint(2, 4)):
            x = rnd.randint(-30, 220); d.rectangle((x, rnd.randint(150, 230), x + rnd.randint(40, 90), int(h * 0.8)), fill=(55, 60, 75))
    else:   # tv: dark room lit by a blue screen
        im, d = _room_base(w, h, (35, 45, 80), (15, 18, 30), seed)
        x = rnd.randint(30, 140); _glow(d, (x, 200, x + 90, 260), (90, 130, 255), 90); d.rectangle((x, 200, x + 90, 260), fill=(150, 190, 255))
        d.rectangle((x - 30, int(h * 0.68), x + 130, int(h * 0.86)), fill=(20, 22, 35))
    return grain(im.filter(ImageFilter.GaussianBlur(5)), 6, seed)


def shop_interior(kind):
    """Shop interiors seen through the ground-floor glass (slightly defocused)."""
    w, h = 800, 440; rnd = random.Random(sum(map(ord, kind)))   # stable across runs (str hash is salted per process)
    if kind == 'pizzeria':
        im, d = _room_base(w, h, (180, 110, 60), (70, 35, 25), 1)
        d.rectangle((0, 0, w, 60), fill=(60, 30, 20))
        for k, x in enumerate((60, 330, 600)):   # menu boards
            d.rectangle((x, 90, x + 160, 190), fill=(25, 20, 18)); d.rectangle((x, 90, x + 160, 190), outline=(200, 160, 90), width=4)
            for j in range(4): d.line((x + 15, 112 + j * 20, x + 145 - rnd.randint(0, 50), 112 + j * 20), fill=(240, 220, 170), width=5)
        _glow(d, (520, 220, 700, 300), (255, 120, 30), 70); d.ellipse((530, 215, 690, 320), fill=(40, 20, 15)); d.ellipse((560, 245, 660, 315), fill=(255, 140, 40))
        d.rectangle((0, 300, w, 345), fill=(110, 40, 30)); d.rectangle((0, 290, w, 302), fill=(200, 190, 170))   # counter
        for x in (90, 150, 210): d.ellipse((x, 260, x + 70, 292), fill=(220, 150, 60)); d.ellipse((x + 8, 264, x + 62, 288), fill=(190, 60, 30))
        for x in (40, 260, 420):   # stools
            d.rectangle((x, 345, x + 8, 420), fill=(40, 25, 20)); d.ellipse((x - 25, 335, x + 33, 352), fill=(150, 30, 25))
    elif kind == 'market':
        im, d = _room_base(w, h, (225, 232, 225), (150, 150, 140), 2)
        for x in range(0, w, 160): d.rectangle((x + 20, 0, x + 120, 12), fill=(255, 255, 250))
        cols = [(200, 40, 40), (240, 190, 40), (40, 120, 200), (60, 160, 70), (230, 120, 30), (240, 240, 240)]
        for sx in (20, 300, 580):
            for row in range(5):
                y = 110 + row * 52; d.rectangle((sx, y + 40, sx + 220, y + 46), fill=(120, 120, 125))
                x = sx + 4
                while x < sx + 214:
                    bw = rnd.randint(10, 22); d.rectangle((x, y + 40 - rnd.randint(18, 36), x + bw, y + 40), fill=rnd.choice(cols)); x += bw + 2
    elif kind == 'laundry':
        im, d = _room_base(w, h, (200, 215, 220), (120, 125, 130), 3)
        for x in range(30, w, 150):
            d.rectangle((x, 220, x + 120, 360), fill=(235, 238, 240)); d.ellipse((x + 20, 245, x + 100, 325), fill=(70, 80, 95)); d.ellipse((x + 32, 257, x + 88, 313), fill=(120, 150, 190))
    elif kind == 'barber':
        im, d = _room_base(w, h, (150, 120, 105), (40, 35, 35), 4)
        for x in (80, 330, 580):
            d.rectangle((x, 70, x + 140, 230), fill=(190, 200, 205)); d.rectangle((x + 30, 250, x + 110, 330), fill=(25, 22, 22)); d.rectangle((x + 15, 230, x + 125, 260), fill=(130, 25, 25))
    else:   # bar
        im, d = _room_base(w, h, (70, 30, 50), (25, 12, 18), 5)
        for row in range(3):
            y = 80 + row * 55; d.rectangle((40, y + 40, 760, y + 45), fill=(90, 60, 50))
            for x in range(50, 750, 22): d.rectangle((x, y + 40 - rnd.randint(25, 38), x + 12, y + 40), fill=rnd.choice([(60, 140, 70), (150, 90, 40), (200, 200, 210), (120, 30, 40)]))
        _glow(d, (300, 30, 500, 70), (255, 60, 160), 40); d.rectangle((0, 290, w, 340), fill=(60, 30, 25))
    return grain(im.filter(ImageFilter.GaussianBlur(2.2)), 6, 9)


if __name__ == '__main__':
    for name, fn in (('poster_pizza', pizza_poster), ('poster_game', game_poster), ('poster_gym', gym_poster),
                     ('poster_gym2', lambda: gym_poster('LIGHT', 'WEIGHT', 'BABY!')), ('sign_pizzeria', sign_pizzeria)):
        fn().save(os.path.join(OUT, name + '.png'))
    for k in ('warm', 'cool', 'tv'):
        for v in range(3): win_room(k, v + 10 * len(k)).save(os.path.join(OUT, 'win_%s%d.png' % (k, v)))
    for k in ('pizzeria', 'market', 'laundry', 'barber', 'bar'): shop_interior(k).save(os.path.join(OUT, 'shop_%s.png' % k))
    print('ok', sorted(os.listdir(OUT)))
