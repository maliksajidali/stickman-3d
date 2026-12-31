"""Ready-made animated scenes. Every scene is a function (t, T, a): t seconds since it began, T its whole length, a its arguments.
SPECS tells the script writer what each scene shows and which arguments it takes. A picture argument is a name from icons.ICONS."""
import math
from draw import *
from icons import icon

LOOK = {'fn': pro}  # the main character's outfit, chosen per video
LOOKS = [pro, hero, saver, capped, boss, wise]
HIPS_L, HIPS_R, DOWN_L, DOWN_R = (-55, 45), (55, -45), (-25, -20), (25, 20)


def me(x, g, s=1, **k): return LOOK['fn'](man(x, g, s, **k), s)
def cheer(t, n=0): q = 14 * math.sin(t * 11 + n); return dict(la=(-70, -150 - q), ra=(70, 150 + q))
def hop(t, h=8, n=0): return h * abs(math.sin(t * 8 + n))
def grow(ls, x, y, u): return xf(ls, x, y, max(.05, back(u / .22))) if u > 0 else []
def floor(): return [L([(10, G), (530, G)], 5)]
def point(t): return dict(la=HIPS_L, ra=(70, 112 + 9 * math.sin(t * 8)), look=1)
def winner(x, t, s=1, on=True, **k): return me(x, G - (hop(t) if on else 0), s, **{'look': 1, **(cheer(t) if on else k or dict(la=HIPS_L, ra=DOWN_R))})
def label(s, x, y, h, w, c=INK): return txt(s, x, y - h / 2, h, c, h * .15, mw=w) if s else []


def show(t, T, a):
    y = 510 + 5 * math.sin(t * 3)
    return (rays(355, y, 128, t, 14) if t > .4 * T else []) + icon(a['picture'], 355, y, 205, t) + me(110, G, 1.05, **point(t))


def compare(t, T, a):
    m, o = .5 * T, floor()
    o += [L([(270, 340), (270, 640)], 4, GR)] + icon(a['bad'], 140, 440, 150, t) + label(a.get('bad_text'), 140, 555, 32, 220)
    if t > .25 * T: o += grow(cross(140, 440, 70, w=11), 140, 440, t - .25 * T)
    if t > m: o += grow(icon(a['good'], 400, 440, 150, t) + label(a.get('good_text'), 400, 555, 32, 220, GREEN), 400, 440, t - m)
    if t > .72 * T: o += grow(tick(470, 380, 34), 470, 380, t - .72 * T)
    x = 140 + 260 * ease((t - m) / .4)
    return o + me(x, G, .42, look=1 if t > m else 0, face='smile' if t > m + .3 else 'sad', **(cheer(t) if t > .72 * T else {}))


def checklist(t, T, a):
    items = a['items']; n = len(items); done = sum(t > (.3 + .5 * k / n) * T for k in range(n)); step = 330 / max(3, n)
    o = [rect(205, 335, 515, 684, w=5, f=(255, 255, 255)), rect(315, 324, 405, 346, w=4.4, f=GR)]
    for k, x in enumerate(items):
        y = 395 + step * k
        o += [rect(224, y - 23, 270, y + 23, w=4.4, f=MINT if k < done else WH)] + (tick(247, y, 15) if k < done else []) + label(x, 392, y, 30, 220)
    return o + winner(95, t, 1, done == n, **point(t))


def steps(t, T, a):
    u = ease(t / (.75 * T)); n = min(4, int(u * 4.001)); o = floor()
    for k in range(4): o.append(rect(150 + 80 * k, G - 35 * (k + 1), 230 + 80 * k, G, w=4.8, f=(CORAL, YEL, SKY, MINT)[k]))
    x = 75 + 80 * 4 * u + (28 if n == 4 else 0); y = G - 35 * n
    o += icon(a['picture'], 487, G - 60, 74, t) if a.get('picture') and n < 4 else []
    if n == 4: return o + icon(a['picture'], x + 6, y - 185, 88, t) + rays(x + 6, y - 185, 60, t, 12) + me(x - 28, y, .55, **cheer(t))
    return o + me(x, y - 12 * abs(math.sin(u * 4 * math.pi)), .62, legs=t * 9, la=(-40, 20), ra=(40, 80), look=1, lean=10)


def growth(t, T, a):
    u = ease(t / (.8 * T)); done = u > .98; arm = (62, 88); hx, hy = hand(165, G, .85, arm)
    return floor() + (rays(380, G - 225, 130, t, 14) if done else []) + tree(380, G, max(.05, u)) + winner(165, t, .85, done, la=HIPS_L, ra=arm) + ([] if done else can(hx + 14, hy + 8, t))


def push(t, T, a):
    v = clampf(t / T); x = 95 + 175 * v; rise = lambda q: G - max(0, q - 60) * .27; bx = x + 128
    return [poly([(60, G), (535, G), (535, rise(535))], w=5, f=SAND)] + boulder(bx, rise(bx) - 72, 70, v * 3.2, a.get('text') or 'KAAM') + drop(x - 38 - 10 * math.sin(t * 9), rise(x) - 190 + (t * 90) % 40, .7) \
        + me(x, rise(x), .92, legs=t * 8, la=(75, 92), ra=(82, 98), look=1, lean=22, face='flat')


def talk(t, T, a):
    inside = label(a['text'], 300, 405, 40, 290, RED) if a.get('text') else icon(a.get('picture', 'bulb'), 300, 405, 88, t)
    q = 10 * math.sin(t * 7)
    return bubble(300, 405, 330, 116, 165, 495, f=(255, 255, 255)) + inside + me(105, G, 1, la=HIPS_L, ra=(60, 120 + q), look=1) + man(430, G, .95, look=-1, la=DOWN_L, ra=DOWN_R, face='smile' if t > T / 2 else 'flat')


def teach(t, T, a):
    o = bubble(265, 408, 220, 118, 150, 492, f=(255, 255, 255)) + icon(a['picture'], 265, 408, 92, t) + me(95, G, 1, la=HIPS_L, ra=(60, 120 + 10 * math.sin(t * 7)), look=1); on = t > T / 2
    for n, x in enumerate((335, 415, 495)): o += man(x, G - (hop(t, 6, n) if on else 0), .68, look=-1, face='smile' if on else 'flat')
    return o


def listen(t, T, a):
    o = bubble(345, 400, 240, 116, 410, 480, f=(255, 255, 255)) + [L([(255, y), (256 + 180 * clampf(t * 1.1 - k * .3), y)], 6, GR) for k, y in enumerate((374, 400, 426))]
    o += man(440, G, 1, la=(-60, -115 - 14 * math.sin(t * 8)), ra=DOWN_R, look=-1); x, y = 146, G - 215
    for k in range(3): u = (t * 1.1 + k / 3) % 1; r = 26 + 46 * (1 - u); o.append(L(arc_pts(x + 34, y, r, r, -38, 38, 10), 4.4, BLUE))
    return o + me(130, G, 1, ra=(70, 176), look=1, lean=16)


def block_out(t, T, a):
    o, v = floor(), t / T * 3.6
    for n in range(3):
        u = v - n * .8; name = a['pictures'][n % len(a['pictures'])]
        if 0 < u < 1: o += icon(name, 560 - 330 * u, 590 - 45 * n, 88, t)
        elif 1 <= u < 2.4: q = u - 1; o += icon(name, 230 + 260 * q, 590 - 45 * n - 260 * q + 330 * q * q, 88, t, q * 3)
    arm = (82, 98); hx, hy = hand(115, G, 1.05, arm)
    return o + me(115, G, 1.05, la=HIPS_L, ra=arm, look=1) + shield(hx + 6, hy, 1.15)


def chart(t, T, a):
    up = a.get('direction') != 'down'; u = ease((t - .12 * T) / (.6 * T)); o = floor()
    for k in range(4):
        h = 60 + 62 * k if up else 246 - 62 * k; v = clampf(u * 4 - k * .8)
        if v > 0: o.append(rect(222 + 80 * k, G - h * v, 278 + 80 * k, G, w=4.8, f=(SKY, YEL, LILAC, MINT)[k] if up else (MINT, YEL, CORAL, (226, 72, 62))[k]))
    if u > .9: o += arrow(230, G - 130, 500, G - 330, 11, GREEN) if up else arrow(240, G - 310, 510, G - 110, 11, RED)
    return o + (winner(95, t, 1, u > .9, **point(t)) if up else me(95, G, 1, la=(-140, -170), ra=(140, 170), face='sad' if u > .5 else 'o', look=1))


def save(t, T, a):
    o = floor() + piggy(365, G - 78, 1.25); arm = (75, 118)
    n = int(t * 2.2)
    for k in range(n + 1):
        u = (t * 2.2 - k) * 1.3
        if 0 < u < 1: o += cash(170 + 195 * u, 480 - 220 * u * (1 - u) * 1.2 + 60 * u, 20)
    return o + stack(500, G, min(9, 1 + 8 * t / T)) + me(105, G, 1, la=HIPS_L, ra=arm, look=1)


def lose(t, T, a):
    o = floor()
    for k in range(4):
        u = t * .75 - k * .35
        if u > 0: u %= 1.6; o += icon(a['picture'], 215 + 235 * u, 560 - 190 * u + 18 * math.sin(t * 5 + k), 78, t, .3 * math.sin(t * 4 + k))
    return o + me(120, G, 1.05, la=(-40, -20), ra=(80, 120 + 12 * math.sin(t * 10)), face='sad' if t > .4 * T else 'o', look=1)


def deadline(t, T, a):
    u = clampf(t / (.72 * T)); win = u == 1
    o = floor() + [L([(430, G), (430, 400)], 6), rect(330, 385, 530, 445, w=5, f=RED)] + label(a.get('text') or 'DEADLINE', 430, 416, 34, 180, WH) + clock(110, 400, 48, 4.6 + 1.3 * u)
    return o + me(70 + 270 * u, G - (hop(t) if win else 0), .85, look=1, **(cheer(t) if win else dict(legs=t * 13, la=(-40, 20), ra=(40, 80), face='o', lean=12)))


def fix(t, T, a):
    u = ease((t - .35 * T) / (.35 * T)); done = u > .98; o = floor() + vase(330, G, 1.9, u)
    if done: o = [r for r in rays(330, G - 90, 125, t, 14) if max(p[1] for p in r[0]) < G - 8] + o
    return o + winner(110, t, 1.05, done, ra=(70, 80 + 14 * math.sin(t * 14) * (u > 0)), face='smile' if u > .3 else 'sad')


def doors(t, T, a):
    o = floor(); at = [.25 * T, .42 * T, .59 * T]
    for k, (x, c) in enumerate(((205, CORAL), (335, SKY), (465, MINT))): o += door(x, G, clampf((t - at[k]) / .35), c)
    return o + winner(75, t, .9, t > at[2] + .3, la=HIPS_L, ra=(65, 110))


def network(t, T, a):
    P = ((70, 520, CORAL), (175, 470, YEL), (365, 470, MINT), (470, 520, LILAC)); o, at = [], .2 * T
    for n, (x, g, c) in enumerate(P):
        u = ease((t - at - .22 * n) / .35)
        if u > 0: o.append(L([(270, 585), (270 + (x - 270) * u, 585 + (g - 40 - 585) * u)], 6, BLUE))
    for n, (x, g, c) in enumerate(P):
        on = t > at + .22 * n + .3; o += capped(man(x, g - (hop(t, 6, n) if on else 0), .52, look=1 if x < 270 else -1, face='smile' if on else 'flat'), .52, c)
    q = 7 * math.sin(t * 12)
    return o + capped(man(403, G, .85, la=(-68, -96 + q), look=-1), .85, SKY) + me(270, G, .85, ra=(68, 96 - q), look=1)


def idea(t, T, a):
    m = .45 * T; o = floor() + [circ(180, 480, 8, f=WH), circ(205, 458, 12, f=WH)] + cloud(355, 420, 2.3, WH)
    if t < m: return o + txt("?", 355 + 6 * math.sin(t * 5), 375, 88, RED, 11) + me(130, G, 1.05, la=HIPS_L, ra=(35, 172), look=1, face='flat')
    return o + grow(icon(a['picture'], 355, 418, 118, t), 355, 418, t - m) + icon('bulb', 60, 395, 64) + rays(60, 395, 42, t, 10) + me(130, G - hop(t, 5), 1.05, **cheer(t))


def fear(t, T, a):
    u = ease((t - .5 * T) / (.3 * T)); s = 1.55 - .95 * u; brave = u > .5
    return floor() + monster(385 + 5 * math.sin(t * 9), G - 78 * s, s, t) + label(a.get('text'), 385, 350, 38, 270, RED) + (winner(115, t, 1.05, True) if brave else me(115 + 3 * math.sin(t * 40), G, 1.05, la=(-130, -160), ra=(130, 160), face='o', look=1))


def lazy(t, T, a):
    x, y = 236, G - 62; m = LOOK['fn'](sit(x - 10, y, 1, la=(20, 95), ra=(35, 100), look=1, face='flat'), 1); hx, hy = lim(x - 10, y - 72, [(35, 42), (100, 40)])[-1]
    return floor() + sofa(200, G, 1.25) + m + icon(a.get('picture', 'phone'), hx + 14, hy - 10, 62, t) + clock(440, 410, 58, t * 7) + [L(arc_pts(440, 410, 78, 78, d, d + 50, 8), 5, RED) for d in ((t * 260) % 360, (t * 260 + 180) % 360)]


def walk(t, T, a):
    v = t * 190; o = sun(465, 385, 25, t) + [L([(0, G), (540, G)], 6)]
    for k in range(9): x = k * 90 - v % 90 - 40; o.append(L([(x, G + 14), (x + 40, G + 14)], 5, GR))
    for k in range(3): x = (k * 280 + 400 - v) % 840 - 150; o += icon(a['picture'], x, G - 48, 88, 0)
    return o + me(215, G - 95 - 52 * abs(math.sin(t * 5.2)), .85, look=1, legs=t * 10, la=(-40, 20), ra=(60, 120), lean=12)


def throw_away(t, T, a):
    v = clampf((t - .3 * T) / .55); o = floor()
    if v < 1: o += xf(block(0, 0, 150, 58, a['text'], CORAL, 30), 0, 0, 1, 2.6 * v, 205 + 230 * v, 490 - 330 * v * (1 - v) + 90 * v)
    return o + bin_(440, G, 1.35) + winner(110, t, 1.05, v == 1, la=DOWN_L, ra=(85, 110 + 25 * v))


def balance(t, T, a):
    q = .17 * math.sin(t * 2.6) * (1 - ease((t - .55 * T) / (.3 * T)))
    return floor() + scale_beam(330, 395, q, a['left'], a['right']) + winner(80, t, .85, t > .85 * T, **point(t))


def fork(t, T, a):
    lit = t > .5 * T; right = a.get('pick') != 'left'; x = 285
    o = floor() + signpost(x, G, lit and right)
    if lit and not right: o[1] = (o[1][0], o[1][1], o[1][2], (170, 226, 180))
    o += label(a['left'], x - 54, G - 224, 30, 120) + label(a['right'], x + 54, G - 150, 30, 120)
    if not lit: return o + txt("?", 110, 375, 56, RED, 8) + me(110, G, 1, la=HIPS_L, ra=(35, 172), look=math.sin(t * 5), face='flat')
    u = clampf((t - .5 * T) / (.5 * T))
    return o + (me(110 + 360 * u, G, 1, legs=t * 11, la=(-40, 20), ra=(40, 80), look=1, lean=10) if right else me(110 - 60 * u, G, 1, look=-1, **cheer(t)))


def burden(t, T, a):
    m = .6 * T; o = floor()
    if t < m: q = 3 * math.sin(t * 16); return o + block(270 + q, 395, 210, 88, a['text'], CORAL, 38) + drop(330, 470 + (t * 90) % 50, .8) + me(270 + q, G, 1.05, la=(-150, -178), ra=(150, 178), face='sad')
    u = clampf((t - m) / .4)
    return o + xf(block(0, 0, 210, 88, a['text'], CORAL, 38), 0, 0, 1, 1.2 * u if u < 1 else 0, 270 + 130 * u, 395 + (G - 44 - 395) * u * u) + winner(150, t, 1.05, u == 1)


def fall_rise(t, T, a):
    u = t / T; o = floor() + boulder(300, G - 20, 24, .4, '')
    if u < .3: return o + icon('flag', 480, G - 60, 100) + me(70 + 200 * u / .3, G, 1, legs=t * 12, la=(-40, 20), ra=(40, 80), look=1, lean=12)
    o += icon('flag', 480, G - 60, 100)
    if u < .55: m = me(0, 0, 1, la=(-120, -150), ra=(120, 150), face='o'); return o + xf(m, 0, 0, 1, 1.45 * ease((u - .3) / .06), 260, G - 18) + [star(430 + 30 * math.cos(t * 5 + k * 2), 590 + 14 * math.sin(t * 5 + k * 2), 11) for k in range(3)]
    return o + winner(390, t, 1, True)


def stand_out(t, T, a):
    u = back((t - .4 * T) / .35) if t > .4 * T else 0; top = G - 165 * u; o = []
    for n, x in enumerate((55, 145, 395, 485)): o += man(x, G, .8, face='o' if u else 'flat', look=(1 if x < 270 else -1) if u else 0, c=GR)
    if u: o += rays(270, top - 95, 125, t, 14) + [rect(212, top, 328, G, w=5, f=GOLD)] + (icon(a['picture'], 270, G - 62, 84, t) if a.get('picture') else [])
    return o + me(270, top - (hop(t) if t > .4 * T + .4 else 0), .8, **(cheer(t) if u else dict(la=HIPS_L, ra=HIPS_R, look=math.sin(t * 4))))


def daily(t, T, a):
    n = int(12 * ease(t / (.8 * T))); return floor() + calendar(365, 490, n, s=1.45) + winner(100, t, 1, n == 12, **point(t))


def search(t, T, a):
    m = .55 * T; found = t > m; o = floor(); P = ((225, 400), (345, 400), (465, 400), (225, 540), (345, 540), (465, 540)); k = min(4, int(t / m * 5)) if not found else 4
    for n, (x, y) in enumerate(P):
        o += grow(icon(a['picture'], x, y, 118, t), x, y, t - m) if found and n == 4 else txt("?", x, y - 30, 60, GR, 7)
    x, y = P[k]
    return o + ([] if found else magnifier(x, y, 42)) + (rays(345, 540, 78, t, 12) if found else []) + winner(95, t, .95, found, **point(t))


def give(t, T, a):
    u = ease((t - .25 * T) / (.3 * T)); done = u > .98; o = floor() + icon(a['picture'], 190 + 165 * u, 520 - 70 * math.sin(math.pi * u), 96, t)
    o += man(435, G - (hop(t) if done else 0), 1, look=-1, **(dict(la=(-80, -110), ra=(70, 150)) if done else dict(la=(-60, -95))))
    return o + (icon('heart', 270, 400, 56 + 8 * math.sin(t * 6), t) if done else []) + me(105, G, 1, la=DOWN_L, ra=(75, 100), look=1)


def quarrel(t, T, a):
    o = floor() + scribble(420, 395, t * 6) + scribble(265, 400, -t * 6); m = man(300, G, .95, la=DOWN_L, ra=(80, 110 + 14 * math.sin(t * 13)), look=1, face='sad'); n = man(470, G, .95, la=(-80, -110 - 14 * math.sin(t * 12)), look=-1, face='sad')
    return o + m + brows(m, .95) + steam(m, t) + n + brows(n, .95) + steam(n, t) + me(90, G, 1, la=HIPS_L, ra=(70, 165) if t > T / 2 else DOWN_R, look=1, face='smile')


def bullseye(t, T, a):
    m = .5 * T; hit = t > m; o = floor() + [L([(400, G), (430, 560)], 6, BROWN), L([(490, G), (460, 560)], 6, BROWN)] + [circ(445, 500, r, w=4.6, f=c) for r, c in ((88, WH), (64, RED), (40, WH), (17, RED))]
    x = 445 if hit else 215 + 230 * clampf((t - m + .3) / .3); o += arrow(x - 85, 500, x, 500, 6, INK)
    return o + (rays(445, 500, 100, t, 14) if hit else []) + winner(105, t, 1.05, hit, la=(80, 98), ra=(80, 98))


def sleep(t, T, a):
    m = .6 * T; up = t > m; b = G - 36
    o = floor() + [L([(60, G), (60, G - 150)], 5), L([(60, G - 50), (350, G - 50)], 9, BROWN), L([(350, G), (350, G - 80)], 5)]
    if up: return sun(440, 400, 34, t) + o + me(440, G, .95, **cheer(t))
    o += [rect(66, G - 86, 128, G - 54, w=4, f=WH), circ(118, G - 96, 28, w=4, f=WH), L(arc_pts(108, G - 100, 6, 4, 10, 170, 6), 3), L(arc_pts(128, G - 100, 6, 4, 10, 170, 6), 3), L([(112, G - 84), (124, G - 84)], 3)]
    o.append(L([(146, G - 54), (150, G - 88), (210, G - 98), (290, G - 84), (346, G - 78), (350, G - 54), (146, G - 54)], 4, INK, SKY))
    for k in range(3): u = (t * .6 + k / 3) % 1; o += txt("Z", 150 + u * 90, b - 90 - u * 130, 22 + u * 26, (90, 120, 190), 4)
    return icon('moon', 440, 400, 90) + o


def boxes(t, T, a):
    """Opening: how many points are coming."""
    n = min(15, a['count']); cols = 5 if n > 12 else 4 if n > 9 or n in (4, 7, 8) else 3; rows = -(-n // cols); w = 440 / cols; h = min(88, 270 / rows); o = []
    for k in range(n):
        c0 = .05 + .06 * k; x, y = 270 + (k % cols - (cols - 1) / 2) * w, 350 + h * (k // cols)
        if k // cols == rows - 1 and n % cols: x += (cols - n % cols) * w / 2
        if t > c0: o += grow([rect(x - w * .42, y - h * .42, x + w * .42, y + h * .42, w=4.6, f=(SKY, MINT, YEL, CORAL)[(k + k // cols) % 4])] + txt(str(k + 1), x, y - h * .23, h * .46, INK, 6, mw=w * .75), x, y, t - c0)
    g = 350 + h * rows
    return o + (me(270, G, min(.75, (G - g + 20) / 255), la=HIPS_L, ra=(50, 168 + 8 * math.sin(t * 7)), look=math.sin(t * 5)))


def outro_caption(t, T, a):
    o = me(105, G, 1, la=(-60, -40), ra=(50, 25 + 10 * math.sin(t * 9)), look=1); nums = a['numbers'][:5]; w = 480 / len(nums); q = min(108, w - 14)
    for n, x in enumerate(nums):
        cx = 270 + (n - (len(nums) - 1) / 2) * w; c0 = .1 + n * .12
        if t > c0: o += grow([rect(cx - q / 2, 290, cx + q / 2, 425, w=5, f=(YEL, SKY, MINT, CORAL)[n % 4])] + txt(str(x), cx, 304, 48, INK, 7, mw=q - 14) + txt("?", cx, 366 + 5 * math.sin(t * 3 + n), 44, RED, 7), cx, 357, t - c0)
    return o + tag("CAPTION PARHEIN", 350, 500, 330, RED, 44, 0) + [p for d in (-85, 0, 85) for p in arrow(350 + d, 560 + 9 * math.sin(t * 9), 350 + d, 660 + 9 * math.sin(t * 9), 14, RED)]


SCENES = {'show': show, 'compare': compare, 'checklist': checklist, 'steps': steps, 'growth': growth, 'push': push, 'talk': talk, 'teach': teach, 'listen': listen, 'block_out': block_out, 'chart': chart, 'save': save, 'lose': lose,
          'deadline': deadline, 'fix': fix, 'doors': doors, 'network': network, 'idea': idea, 'fear': fear, 'lazy': lazy, 'walk': walk, 'throw_away': throw_away, 'balance': balance, 'fork': fork, 'burden': burden, 'fall_rise': fall_rise,
          'stand_out': stand_out, 'daily': daily, 'search': search, 'give': give, 'quarrel': quarrel, 'bullseye': bullseye, 'sleep': sleep, 'boxes': boxes, 'outro_caption': outro_caption}

# scene: (what it shows, {argument: kind}); kinds: picture, pictures, word, words, or a list of allowed values. A trailing ? means optional.
SPECS = {
    'show': ('the hero points at one big picture', {'picture': 'picture'}),
    'compare': ('a wrong thing is crossed out, then the right thing gets a tick', {'bad': 'picture', 'good': 'picture', 'bad_text?': 'word', 'good_text?': 'word'}),
    'checklist': ('3 or 4 tasks get ticked one by one', {'items': 'words'}),
    'steps': ('the hero climbs stairs and lifts the picture as a prize (goal, progress, success)', {'picture': 'picture'}),
    'growth': ('the hero waters a sprout until it is a tree with golden fruit (patience, long term result, investing)', {}),
    'push': ('the hero pushes a heavy rock with a word on it uphill (hard work, struggle)', {'text': 'word'}),
    'talk': ('the hero says a short text, or shows a picture, to another person', {'text?': 'word', 'picture?': 'picture'}),
    'teach': ('the hero explains the picture to three people (audience, team, customers)', {'picture': 'picture'}),
    'listen': ('the hero listens carefully to someone', {}),
    'block_out': ('distracting or harmful things fly in and bounce off a shield', {'pictures': 'pictures'}),
    'chart': ('bars go up or down', {'direction': ['up', 'down']}),
    'save': ('coins go into a piggy bank', {}),
    'lose': ('the things in the picture fly away from the sad hero (waste, loss)', {'picture': 'picture'}),
    'deadline': ('the hero runs against the clock and reaches a sign with a word', {'text': 'word'}),
    'fix': ('a broken vase is repaired (mistake, responsibility, improvement)', {}),
    'doors': ('three doors open with stars behind them (opportunities)', {}),
    'network': ('the hero shakes hands and lines link five people (contacts, relationships)', {}),
    'idea': ('the hero wonders, then thinks of the picture', {'picture': 'picture'}),
    'fear': ('a big ghost with a word above it frightens the hero, then shrinks (fear, doubt, anxiety)', {'text': 'word'}),
    'lazy': ('the hero sits on a sofa with the picture while the clock races (wasting time)', {'picture': 'picture'}),
    'walk': ('the hero runs along a road past the pictures (journey, keep going)', {'picture': 'picture'}),
    'throw_away': ('the hero throws a word into the bin (quit a bad habit)', {'text': 'word'}),
    'balance': ('scales with two words come into balance', {'left': 'word', 'right': 'word'}),
    'fork': ('a signpost with two words, the hero picks one (decision)', {'left': 'word', 'right': 'word', 'pick': ['left', 'right']}),
    'burden': ('the hero carries a heavy box with a word, then drops it and feels light (stress, debt, guilt)', {'text': 'word'}),
    'fall_rise': ('the hero trips over a stone, gets up and reaches the flag (failure, not giving up)', {}),
    'stand_out': ('the hero rises out of a grey crowd (being different, confidence)', {'picture?': 'picture'}),
    'daily': ('calendar days get ticked (habit, consistency)', {}),
    'search': ('the hero searches with a magnifier and finds the picture', {'picture': 'picture'}),
    'give': ('the hero gives the picture to a happy person (kindness, value, help)', {'picture': 'picture'}),
    'quarrel': ('two people argue while the hero stays calm (anger, ego, conflict)', {}),
    'bullseye': ('an arrow hits the middle of a target (focus, accuracy)', {}),
    'sleep': ('the hero sleeps, then gets up fresh with the sun (rest, morning, health)', {}),
}
SOUNDS = {'compare': [(.25, 'buzz'), (.5, 'pop'), (.72, 'ding')], 'checklist': [(.3, 'tick'), (.45, 'tick'), (.6, 'tick')], 'steps': [(0, 'run'), (.8, 'ding')], 'growth': [(.8, 'ding')], 'block_out': [(.28, 'thud'), (.5, 'thud'), (.72, 'thud')],
          'chart': [(.7, 'sting')], 'save': [(.15, 'ding'), (.4, 'ding'), (.65, 'ding')], 'lose': [(.4, 'sting')], 'deadline': [(0, 'run'), (.72, 'ding')], 'fix': [(.35, 'boing'), (.7, 'ding')], 'doors': [(.25, 'boing'), (.42, 'boing'), (.59, 'boing')],
          'network': [(.2, 'pop'), (.28, 'pop'), (.36, 'pop')], 'idea': [(.45, 'ding')], 'fear': [(0, 'sting'), (.6, 'boing')], 'lazy': [(.2, 'tick'), (.4, 'tick'), (.6, 'tick'), (.8, 'tick')], 'walk': [(0, 'run')], 'throw_away': [(.4, 'thud')],
          'fork': [(.5, 'pop')], 'burden': [(.7, 'thud')], 'fall_rise': [(0, 'run'), (.3, 'thud'), (.55, 'boing')], 'stand_out': [(.4, 'boing'), (.5, 'ding')], 'daily': [(.1, 'tick'), (.3, 'tick'), (.5, 'tick'), (.7, 'ding')], 'search': [(.55, 'ding')],
          'give': [(.55, 'ding')], 'quarrel': [(0, 'buzz')], 'bullseye': [(.5, 'thud'), (.55, 'ding')], 'sleep': [(.6, 'ding')], 'boxes': [(0, 'tick'), (.1, 'tick'), (.2, 'tick'), (.3, 'ding')], 'outro_caption': [(0, 'thud'), (.3, 'boing')]}
