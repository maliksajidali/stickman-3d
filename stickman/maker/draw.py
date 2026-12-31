"""Whiteboard stickman drawing: every function returns a list of pen strokes (points, width, colour, fill).
The board is 540 x 960; G is the ground line. Hand-made for the Stickman Advisor videos.
The letters (alphabet.json), arc_pts, sample_organic and make_circle come from github.com/doorlessai/stickman-video-director
(MIT, see LICENSE-stickman-video-director)."""
import json, math
from pathlib import Path

G = 690
INK, RED, WH = (22, 22, 22), (184, 41, 36), (254, 254, 252)
YEL, GR = (255, 214, 92), (140, 143, 150)
BLUE, GREEN, BRAIN = (70, 130, 205), (46, 140, 80), (250, 196, 200)
A = json.loads((Path(__file__).parent / 'alphabet.json').read_text())


def lerp(a, b, u): return a + (b - a) * u


def arc_pts(cx, cy, rx, ry, deg0, deg1, n=14):
    return [
        (
            cx + math.cos(math.radians(lerp(deg0, deg1, i / n))) * rx,
            cy + math.sin(math.radians(lerp(deg0, deg1, i / n))) * ry,
        )
        for i in range(n + 1)
    ]


def sample_organic(pts, density=4.5, seed=1, wobble=0.65):
    out = []
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(math.ceil(dist / density)))
        for s in range(steps if idx < len(pts) - 2 else steps + 1):
            u = s / steps
            bx, by = lerp(x0, x1, u), lerp(y0, y1, u)
            env = math.sin(u * math.pi)
            jx = math.sin(seed * 1.7 + idx * 2.9 + u * 5.8) * wobble * env
            jy = math.cos(seed * 2.1 + idx * 3.3 + u * 5.1) * wobble * env
            out.append((bx + jx, by + jy))
    return out if out else list(pts)


def make_circle(cx, cy, rx, ry=None, steps=36, seed=1):
    if ry is None:
        ry = rx
    return [
        (
            cx + math.cos(-1.6 + (i / steps) * math.pi * 2.03) * (rx + math.sin(i * 0.4 + seed) * 0.75),
            cy + math.sin(-1.6 + (i / steps) * math.pi * 2.03) * (ry - math.cos(i * 0.4 + seed) * 0.55),
        )
        for i in range(steps + 1)
    ]


def L(p, w=3.4, c=INK, f=None): return (p, w, c, f)
def circ(x, y, r, ry=None, **k): return L(make_circle(x, y, r, ry), **k)
def rect(x0, y0, x1, y1, **k): return L([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], **k)
def clampf(u): return max(0., min(1., u))
def ease(u): u = clampf(u); return u * u * (3 - 2 * u)
def back(u): u = clampf(u); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


def txt(s, x, y, h, c=INK, w=None, mw=None):
    tw = sum(A[ch][1] + .015 for ch in s) * h
    mw = mw or min(470, 2 * min(x, 540 - x) - 16)
    if tw > mw > 30: y += h * (1 - mw / tw) * .5; w = (w or h * .085) * (mw / tw) ** .5; h *= mw / tw
    r, cx = [], 0
    for ch in s:
        ps, adv = A[ch]
        r += [[(px * h + cx, py * h) for px, py in p] for p in ps]; cx += (adv + .015) * h
    return [L([(a + x - cx / 2, b + y) for a, b in p], w or max(2.2, h * .085), c) for p in r]


def xf(ls, x, y, s=1, rot=0, ox=0, oy=0):
    c, q = math.cos(rot), math.sin(rot)
    return [([(x + ox + s * ((a - x) * c - (b - y) * q), y + oy + s * ((a - x) * q + (b - y) * c)) for a, b in p], w * max(.5, min(1.3, s)), col, f) for p, w, col, f in ls]


def lim(x, y, seg):
    p = [(x, y)]
    for a, l in seg: a = math.radians(a); x += math.sin(a) * l; y += math.cos(a) * l; p.append((x, y))
    return p


def mouth(face, x, y, s, c=INK):
    if face == 'o': return L(make_circle(x, y + 13 * s, 6 * s, 7 * s, steps=14), 3, c)
    m = {'smile': lambda: arc_pts(x, y + 7 * s, 10 * s, 8 * s, 15, 165, 8), 'sad': lambda: arc_pts(x, y + 18 * s, 10 * s, 8 * s, 195, 345, 8),
         'flat': lambda: [(x - 8 * s, y + 13 * s), (x + 8 * s, y + 13 * s)]}
    return L(m[face](), 3, c)


def man(x, g, s=1, la=(-25, -20), ra=(25, 20), legs=None, face='smile', look=0, lean=0, c=INK):
    """0 head, 1-2 eyes, 3 mouth, 4 body, 5-6 arms, 7-8 legs"""
    hy, hp, nk, hx = g - 215 * s, (x, g - 92 * s), (x + lean * s, g - 184 * s), x + lean * 1.25 * s
    e = look * 6 * s
    r = [circ(hx, hy, 31 * s, w=3.6, c=c, f=WH)]
    r += [L([(hx + d * s + e, hy - 9 * s), (hx + d * s + e, hy - 1 * s)], 4, c) for d in (-10, 10)]
    r += [mouth(face, hx + e, hy, s, c), L([nk, hp], 3.6, c)]
    sh = (nk[0], nk[1] + 20 * s)
    r += [L(lim(*sh, [(a[0], 42 * s), (a[1], 40 * s)]), 3.6, c) for a in (la, ra)]
    q = [(-14, -10), (14, 10)] if legs is None else [(38 * math.sin(k), 38 * math.sin(k) - 28 - 22 * math.cos(k)) for k in (legs, legs + math.pi)]
    return r + [L(lim(*hp, [(a[0], 47 * s), (a[1], 47 * s)]), 3.6, c) for a in q]


def run(p, face='o'):
    q = 60 * math.sin(p)
    return dict(legs=p, la=(-q - 10, -q + 60), ra=(q - 10, q + 60), face=face, lean=14, look=1)


def brain(x, y, s=1, face='smile', la=None, ra=None):
    """The video's mascot: a pink brain with a face, stubby legs and optional arms."""
    o = [L([(x + d * 24 * s, y + 44 * s), (x + d * 26 * s, y + 68 * s), (x + d * 38 * s, y + 68 * s)], 3.8) for d in (-1, 1)]
    for a, d in ((la, -1), (ra, 1)):
        if a: o.append(L(lim(x + d * 62 * s, y + 8 * s, [(a[0], 30 * s), (a[1], 30 * s)]), 3.8))
    p = []
    for k in range(121):
        a = math.radians(3 * k - 90); r = 1 + .13 * abs(math.sin(5 * math.radians(3 * k)))
        p.append((x + 62 * s * r * math.cos(a), y + 46 * s * r * math.sin(a)))
    o.append(L(p, 4, INK, BRAIN))
    fold = (205, 110, 118)
    o += [L([(x, y - 46 * s), (x + 4 * s, y - 36 * s), (x - 3 * s, y - 27 * s), (x + 1 * s, y - 18 * s)], 3, fold)]
    for d in (-1, 1):
        o += [L([(x + d * u * s, y + v * s) for u, v in ((16, -36), (26, -28), (20, -20), (32, -16))], 3, fold),
              L([(x + d * u * s, y + v * s) for u, v in ((40, -26), (48, -16), (42, -6), (54, 2))], 3, fold),
              L([(x + d * u * s, y + v * s) for u, v in ((44, 14), (36, 24), (42, 32))], 3, fold)]
    if face == 'think': eyes = [L([(x + d * 15 * s + 4 * s, y - 8 * s), (x + d * 15 * s + 4 * s, y - 1 * s)], 5) for d in (-1, 1)]
    else: eyes = [L([(x + d * 15 * s, y - 4 * s), (x + d * 15 * s, y + 5 * s)], 5) for d in (-1, 1)]
    o += eyes
    if face == 'evil': o += [L([(x + d * 25 * s, y - 15 * s), (x + d * 8 * s, y - 9 * s)], 4) for d in (-1, 1)]
    if face in ('evil', 'grin'): o.append(L(arc_pts(x, y + 13 * s, 14 * s, 14 * s, 0, 180, 14) + [(x + 14 * s, y + 13 * s)], 3.4, INK, WH))
    elif face == 'think': o.append(L([(x - 5 * s, y + 20 * s), (x + 9 * s, y + 17 * s)], 3.6))
    else: o.append(L(arc_pts(x, y + 12 * s, 11 * s, 9 * s, 15, 165, 12), 3.4))
    return o


def star(x, y, r, a=0, as_list=False):
    p = []
    for k in range(11):
        q = r if k % 2 == 0 else r * .45; b = a - math.pi / 2 + k * math.pi / 5
        p.append((x + q * math.cos(b), y + q * math.sin(b)))
    l = L(p, 3, INK, YEL)
    return [l] if as_list else l


def cloud(x, y, s, f):
    p = []
    for k in range(97):
        a = math.radians(3.75 * k); r = 1 + .22 * abs(math.sin(4 * a))
        p.append((x + 56 * s * r * math.cos(a), y + 27 * s * r * math.sin(a)))
    return [L(p, 3.8, INK, f)]


def umbrella(x, y, k):
    r = 92 * k; top = y - 95
    o = [L([(x, y + 14), (x, top - 45 * k)], 4.4)]
    dome = arc_pts(x, top, r, 58 * k, 180, 360, 24)
    for q in range(4):
        cx = x + r - (q + .5) * r / 2
        dome += arc_pts(cx, top, r / 4, 9 * k, 0, -180, 6)
    return o + [L(dome, 4, INK, (226, 72, 62)), L([(x, top - 56 * k), (x, top - 68 * k)], 4.4)]


def heart(x, y, k):
    p = []
    for n in range(49):
        a = 2 * math.pi * n / 48
        p.append((x + k * 16 * math.sin(a) ** 3 * .95, y - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    return [L(p, 4.4, INK, (226, 72, 62)), L(arc_pts(x - 7 * k, y - 5 * k, 4 * k, 4 * k, 190, 270, 12), 4, WH)]


def sun(x, y, r, t):
    return [circ(x, y, r, w=3.6, f=YEL)] + [L([(x + math.cos(a) * (r + 8), y + math.sin(a) * (r + 8)), (x + math.cos(a) * (r + 18), y + math.sin(a) * (r + 18))], 3.4) for a in [t * .6 + i * math.pi / 5 for i in range(10)]]


def balloon(x, y, r, t):
    y += 3 * math.sin(t * 3)
    return [L([(x, y + r), (x + 6, y + r + 22), (x - 14, y + r + 46), (x - 18, y + r + 62)], 3), circ(x, y, r * .88, r, w=4, f=(226, 72, 62)), L(arc_pts(x - 8, y - 8, 9, 10, 180, 260, 12), 3, WH)]


def house(x, g, s):
    return [rect(x - 48 * s, g - 80 * s, x + 48 * s, g, w=4, f=(238, 228, 214)), L([(x - 62 * s, g - 78 * s), (x, g - 134 * s), (x + 62 * s, g - 78 * s), (x - 62 * s, g - 78 * s)], 4, INK, (190, 197, 208)),
            rect(x - 14 * s, g - 46 * s, x + 14 * s, g, w=3.4, f=WH)]


def snail(x, y):
    sp = [(x - 6 + math.cos(a) * (22 - a * 1.5), y - 24 + math.sin(a) * (22 - a * 1.5)) for a in [k * .3 for k in range(44)]]
    return [L([(x - 34, y - 3), (x + 32, y - 3), (x + 38, y - 24), (x + 28, y - 26), (x + 18, y - 8), (x - 34, y - 3)], 3.6, INK, (206, 226, 190)),
            circ(x - 6, y - 24, 22, w=3.4, f=YEL), L(sp, 3), L([(x + 30, y - 26), (x + 27, y - 38)], 3), L([(x + 37, y - 25), (x + 42, y - 37)], 3)]


def cross(x, y, r, c=RED, w=8): return [L([(x - r, y - r), (x + r, y + r)], w, c), L([(x + r, y - r), (x - r, y + r)], w, c)]
def tick(x, y, r): return [L([(x - r, y), (x - r * .3, y + r * .7), (x + r, y - r * .8)], 8, GREEN)]


BROWN, SKY, GRY = (150, 104, 60), (190, 214, 244), (222, 226, 232)


def coin(x, y, r=17):
    return [circ(x, y, r, w=3.2, f=YEL)] + txt("Rs", x, y - r * .45, r * .9, INK, 2.4, mw=200)


def clock(x, y, r, h, f=WH):
    ticks = [L([(x + math.sin(a) * r * .8, y - math.cos(a) * r * .8), (x + math.sin(a) * r * .93, y - math.cos(a) * r * .93)], 3.4) for a in [q * math.pi / 6 for q in range(12)]]
    return [circ(x, y, r, w=5, f=f)] + ticks + [L([(x, y), (x + math.sin(h) * r * .7, y - math.cos(h) * r * .7)], 5, RED),
                                               L([(x, y), (x + math.sin(h / 12 + 1) * r * .45, y - math.cos(h / 12 + 1) * r * .45)], 6)]


def book(x, y, s):
    o = []
    for d in (-1, 1):
        o.append(L([(x, y - 52 * s), (x + d * 40 * s, y - 66 * s), (x + d * 104 * s, y - 58 * s), (x + d * 104 * s, y + 50 * s), (x + d * 40 * s, y + 42 * s), (x, y + 58 * s), (x, y - 52 * s)], 4.4, INK, SKY if d < 0 else WH))
        o += [L([(x + d * 20 * s, y + (v - 4) * s), (x + d * 86 * s, y + (v - 8) * s)], 3, GR) for v in (-30, -10, 10, 30)]
    return o


def glove(x, y, s):
    """Boxing glove on a spring that comes from the left edge; x is the knuckle side."""
    x0, n = x - 118 * s, 14
    spring = [(-20 + (x0 + 20) * k / n, y + (15 if k % 2 else -15) * s) for k in range(n + 1)]
    fist = [(-78, -34), (-50, -58), (-14, -56), (0, -30), (2, 8), (-10, 40), (-44, 48), (-78, 34), (-78, -34)]
    return [L(spring, 4.4, GR), L([(x0, y - 30 * s), (x - 78 * s, y - 34 * s), (x - 78 * s, y + 34 * s), (x0, y + 30 * s), (x0, y - 30 * s)], 4.4, INK, WH),
            L(sample_organic([(x + a * s, y + b * s) for a, b in fist], density=8, seed=2, wobble=.3), 4.8, INK, (226, 72, 62)),
            L([(x - 62 * s, y - 8 * s), (x - 34 * s, y - 14 * s), (x - 22 * s, y + 4 * s), (x - 40 * s, y + 16 * s), (x - 60 * s, y + 14 * s)], 4.4)]


def jar(x, g, fill, c, t=0):
    top = g - 118; o = [L([(x - 50, top), (x - 50, g), (x + 50, g), (x + 50, top)], 4.2, INK, WH)]
    if fill > .02:
        y = g - 3 - 104 * fill
        o.append(L([(x - 47, y), (x + 47, y), (x + 47, g - 3), (x - 47, g - 3), (x - 47, y)], 2.4, c, c))
    return o + [rect(x - 56, top - 14, x + 56, top, w=4, f=BROWN)]


def plant(x, y, u):
    if u <= .02: return []
    h = 74 * u; o = [L([(x, y), (x + 3, y - h * .5), (x, y - h)], 5, GREEN)]
    for d, v in ((-1, .45), (1, .7), (-1, 1), (1, 1)):
        a, b = x, y - h * v
        o.append(L([(a, b), (a + d * 14 * u, b - 17 * u), (a + d * 32 * u, b - 13 * u), (a + d * 20 * u, b + 1), (a, b)], 3.2, INK, (120, 196, 130)))
    return o


def bubble(x, y, w, h, tx, ty, c=INK, f=WH):
    """Rounded speech bubble centred on x, y with its tail tip at tx, ty."""
    r, d = 20, (1 if ty > y else -1); q = []
    for cx, cy, a in ((x + w / 2 - r, y - h / 2 + r, -90), (x + w / 2 - r, y + h / 2 - r, 0), (x - w / 2 + r, y + h / 2 - r, 90), (x - w / 2 + r, y - h / 2 + r, 180)):
        q += arc_pts(cx, cy, r, r, a, a + 90, 6)
        if a == 0 and d > 0: q += [(x + 16, y + h / 2), (tx, ty), (x - 14, y + h / 2)]
    return [L(q + [q[0]], 4.2, c, f)]


def scribble(x, y, t):
    return [L([(x + 52 * math.sin(k * .83 + t) * math.cos(k * .11), y + 24 * math.sin(k * 1.27 + t * .7)) for k in range(60)], 3.4, RED)]


def briefcase(x, y, s):
    return [L([(x - 16 * s, y - 30 * s), (x - 16 * s, y - 46 * s), (x + 16 * s, y - 46 * s), (x + 16 * s, y - 30 * s)], 4.6), rect(x - 48 * s, y - 30 * s, x + 48 * s, y + 34 * s, w=4.4, f=(214, 170, 120)),
            L([(x - 48 * s, y), (x + 48 * s, y)], 3.4), rect(x - 8 * s, y - 7 * s, x + 8 * s, y + 9 * s, w=3.4, f=YEL)]


def traffic(x, top, on):
    o = [rect(x - 9, top + 280, x + 9, G, w=4, f=GR), rect(x - 52, top, x + 52, top + 280, w=5, f=(70, 74, 82))]
    for k, c in enumerate(((226, 72, 62), YEL, (90, 200, 120))):
        o.append(circ(x, top + 50 + 90 * k, 35, w=4, f=c if k == on else (124, 128, 136)))
    return o


def box(x, y, s, c=(224, 186, 134)):
    return [rect(x - 34 * s, y - 26 * s, x + 34 * s, y + 26 * s, w=4, f=c), L([(x, y - 26 * s), (x, y - 4 * s)], 6 * s, (184, 140, 90))]


def phone(x, y, w, h):
    q = []
    for cx, cy, a in ((x + w / 2 - 18, y - h / 2 + 18, -90), (x + w / 2 - 18, y + h / 2 - 18, 0), (x - w / 2 + 18, y + h / 2 - 18, 90), (x - w / 2 + 18, y - h / 2 + 18, 180)):
        q += arc_pts(cx, cy, 18, 18, a, a + 90, 6)
    return [L(q + [q[0]], 5, INK, WH), L([(x - 18, y - h / 2 + 14), (x + 18, y - h / 2 + 14)], 4, GR)]


def avatar(x, y, c):
    return [L(arc_pts(x, y + 25, 18, 17, 180, 360, 12) + [(x - 18, y + 25)], 3, INK, c), circ(x, y - 4, 10, w=3, f=c)]


def headphones(x, y, s=1):
    return [L(arc_pts(x, y, 37 * s, 38 * s, 190, 350, 18), 5, INK)] + [rect(x + d * 34 * s - 7, y - 8, x + d * 34 * s + 7, y + 18, w=3.6, f=(226, 72, 62)) for d in (-1, 1)]


def note(x, y, c):
    return [circ(x, y, 8, 6, w=3, c=c, f=c), L([(x + 8, y), (x + 8, y - 30), (x + 22, y - 24)], 4, c)]


def signpost(x, g, pick):
    lit = (170, 226, 180)
    left = L([(x + 12, g - 250), (x - 108, g - 250), (x - 134, g - 224), (x - 108, g - 198), (x + 12, g - 198), (x + 12, g - 250)], 4.4, INK, WH)
    right = L([(x - 12, g - 176), (x + 108, g - 176), (x + 134, g - 150), (x + 108, g - 124), (x - 12, g - 124), (x - 12, g - 176)], 4.4, INK, lit if pick else WH)
    return [rect(x - 7, g - 276, x + 7, g, w=4, f=BROWN), left, right]


def chef_hat(x, y, s):
    q = [(-24, 0), (-26, -20), (-42, -34), (-32, -56), (-10, -54), (2, -68), (22, -58), (40, -48), (38, -28), (25, -20), (24, 0), (-24, 0)]
    return [L(sample_organic([(x + a * s, y + b * s) for a, b in q], density=8, seed=5, wobble=.3), 4, INK, WH), L([(x - 25 * s, y - 13 * s), (x + 25 * s, y - 13 * s)], 3)]


def stove(x, g, t):
    o = [rect(x - 92, g - 112, x + 92, g, w=4.4, f=GRY), rect(x - 60, g - 78, x + 60, g - 16, w=3.6, f=WH)]
    o += [circ(x + d, g - 95, 7, w=3, f=RED) for d in (-60, -30, 30, 60)]
    for k in range(5):
        a = x - 40 + 20 * k; h = 14 + 6 * math.sin(t * 14 + k * 2)
        o.append(L([(a - 7, g - 114), (a, g - 114 - h), (a + 7, g - 114)], 3, (232, 120, 40), YEL))
    return o


def pan(x, y):
    return [L([(x - 60, y - 4), (x - 162, y - 24)], 9, BROWN), L([(x - 62, y - 14), (x - 50, y + 12), (x + 50, y + 12), (x + 62, y - 14), (x - 62, y - 14)], 4.4, INK, (96, 100, 110))]


def egg(x, y, rot):
    q = [(-38, 0), (-28, -11), (-6, -9), (14, -13), (34, -6), (38, 4), (16, 10), (-16, 8), (-38, 0)]
    ls = [L(sample_organic(q, density=7, seed=4, wobble=.3), 3.6, INK, (255, 255, 255)), circ(0, -5, 13, 9, w=3, f=(250, 180, 50))]
    return xf(ls, 0, 0, 1, rot, x, y)


def piggy(x, y, s):
    P = (250, 190, 198)
    legs = [rect(x + d * s - 8 * s, y + 34 * s, x + d * s + 8 * s, y + 62 * s, w=4, f=P) for d in (-34, 30)]
    return legs + [L([(x - 72 * s, y - 4 * s), (x - 88 * s, y - 14 * s), (x - 80 * s, y - 24 * s)], 4), circ(x, y, 72 * s, 48 * s, w=4.6, f=P), L([(x + 26 * s, y - 42 * s), (x + 34 * s, y - 68 * s), (x + 50 * s, y - 34 * s)], 4.2, INK, P),
                   circ(x + 72 * s, y + 4 * s, 13 * s, 17 * s, w=4, f=(240, 160, 172)), L([(x + 69 * s, y), (x + 69 * s, y + 8 * s)], 3), L([(x + 76 * s, y), (x + 76 * s, y + 8 * s)], 3),
                   L([(x + 42 * s, y - 14 * s), (x + 42 * s, y - 5 * s)], 5), L([(x - 18 * s, y - 40 * s), (x + 10 * s, y - 41 * s)], 6)]


def brows(m, s=1):
    """Angry eyebrows for a man() figure."""
    return [L([(e[0][0][0] + d * 7 * s, e[0][0][1] - 9 * s), (e[0][0][0] - d * 6 * s, e[0][0][1] - 3 * s)], 4) for e, d in ((m[1], -1), (m[2], 1))]


def steam(m, t):
    x, y = [sum(v) / len(v) for v in zip(*m[0][0])]
    return [circ(x + d * (40 + 34 * u), y - 12 - 24 * u, 5 + 8 * u, w=3, c=GR) for d in (-1, 1) for u in [(t * 1.8 + k / 3) % 1 for k in range(3)]]


def tag(s, x, y, w, c=RED, h=30, rot=-.04):
    return xf([rect(x - w / 2, y - 30, x + w / 2, y + 30, w=4, c=c, f=WH)] + txt(s, x, y - h / 2, h, c, h * .14, mw=w - 20), x, y, 1, rot)


FIRE, STEEL, GOLD, MINT = (240, 128, 44), (206, 214, 226), (255, 200, 60), (170, 226, 180)


def hand(x, g, s, arm):
    """Where the hand of man(x, g, s) ends for a given (upper, lower) arm angle pair."""
    return lim(x, g - 164 * s, [(arm[0], 42 * s), (arm[1], 40 * s)])[-1]


def sword(x, y, rot, s=1):
    ls = [L([(-7, -14), (-7, -104), (0, -122), (7, -104), (7, -14), (-7, -14)], 3.6, INK, STEEL), rect(-22, -15, 22, -6, w=3.6, f=GOLD), rect(-5, -6, 5, 18, w=3.4, f=BROWN)]
    return xf(ls, 0, 0, s, rot, x, y)


def shield(x, y, s=1):
    q = [(-34, -40), (0, -50), (34, -40), (32, 6), (0, 46), (-32, 6), (-34, -40)]
    return [L([(x + a * s, y + b * s) for a, b in q], 4.4, INK, (70, 130, 205)), star(x, y - 4 * s, 16 * s)]


def fire(x, y, s, t):
    def tongue(k, w, h, c):
        q = [(-w, 0), (-w * .9, -h * .45), (-w * .35 + 3 * math.sin(t * 11 + k), -h * .62), (4 * math.sin(t * 9 + k), -h), (w * .4, -h * .55), (w * .95, -h * .4), (w, 0), (0, h * .14), (-w, 0)]
        return L([(x + a * s, y + b * s) for a, b in q], 3.8, INK if k == 0 else c, c)
    return [tongue(0, 30, 82, FIRE), tongue(1, 15, 44, YEL)]


def trophy(x, y, s=1):
    cup = [(-26, -58), (26, -58), (20, -18), (6, -6), (6, 8), (22, 16), (-22, 16), (-6, 8), (-6, -6), (-20, -18), (-26, -58)]
    ears = [L(arc_pts(x + d * 27 * s, y - 40 * s, 14 * s, 14 * s, -90 if d > 0 else 90, 90 if d > 0 else 270, 12), 4) for d in (-1, 1)]
    return ears + [L([(x + a * s, y + b * s) for a, b in cup], 4.4, INK, GOLD)]


def gem(x, y, s=1):
    out = [(-40, -14), (-22, -36), (22, -36), (40, -14), (0, 38), (-40, -14)]
    return [L([(x + a * s, y + b * s) for a, b in out], 4.6, INK, SKY)] + [L([(x + a * s, y + b * s) for a, b in q], 3) for q in ([(-40, -14), (40, -14)], [(-22, -36), (-12, -14), (0, 38)], [(22, -36), (12, -14), (0, 38)])]


def battery(x, y, u):
    c = (120, 196, 130) if u > .6 else YEL if u > .35 else (226, 72, 62)
    return [rect(x - 65, y - 27, x + 65, y + 27, w=4.6, f=WH), rect(x + 67, y - 11, x + 77, y + 11, w=4, f=INK), rect(x - 59, y - 21, x - 59 + 118 * max(.04, u), y + 21, w=2, c=c, f=c)]


def block(x, y, w, h, lab, c, size=30):
    return [rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, w=4.4, f=c)] + txt(lab, x, y - size / 2, size, INK, size * .14, mw=w - 16)


def rays(x, y, r, t, n=12, c=GOLD):
    return [L([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a) * (r + 24), y + math.sin(a) * (r + 24))], 5, c) for a in [t * .5 + k * 2 * math.pi / n for k in range(n)]]


def bulb(x, y):
    return [circ(x, y - 8, 22, w=4, f=YEL), rect(x - 9, y + 14, x + 9, y + 27, w=3.6, f=GRY)]


def lock(x, y, s=1):
    return [L(arc_pts(x, y - 16 * s, 24 * s, 30 * s, 180, 360, 16), 7), rect(x - 38 * s, y - 16 * s, x + 38 * s, y + 42 * s, w=4.6, f=GOLD), circ(x, y + 8 * s, 6 * s, w=3, f=INK), L([(x, y + 10 * s), (x, y + 26 * s)], 5)]


def flag(x, y, h, c=GREEN):
    return [L([(x, y), (x, y - h)], 5), L([(x, y - h), (x + 46, y - h + 14), (x, y - h + 30), (x, y - h)], 3.8, INK, c)]

def face_at(m):
    """Head centre and the point between the eyes of a man() figure."""
    hx, hy = [sum(v) / len(v) for v in zip(*m[0][0])]
    return hx, hy, (m[1][0][0][0] + m[2][0][0][0]) / 2, (m[1][0][0][1] + m[1][0][1][1]) / 2


def cool(m, s=1, cape=True, t=0):
    """The confident one: red cape and sunglasses."""
    hx, hy, ex, ey = face_at(m); q = 5 * math.sin(t * 5)
    top, bot = m[4][0][0], m[4][0][1]
    back_ = [L([(top[0], top[1] + 2 * s), (top[0] - 34 * s + q, bot[1] + 30 * s), (top[0] + 34 * s + q, bot[1] + 30 * s), (top[0], top[1] + 2 * s)], 3.6, INK, (226, 72, 62))] if cape else []
    lens = [L([(ex + d * 3 * s, ey - 7 * s), (ex + d * 20 * s, ey - 7 * s), (ex + d * 17 * s, ey + 6 * s), (ex + d * 6 * s, ey + 6 * s), (ex + d * 3 * s, ey - 7 * s)], 3, INK, INK) for d in (-1, 1)]
    return back_ + m + lens + [L([(ex - 26 * s, ey - 7 * s), (ex + 26 * s, ey - 7 * s)], 3.4)]


def wise(m, s=1):
    """The knowledgeable one: round blue glasses."""
    hx, hy, ex, ey = face_at(m)
    return m + [circ(ex + d * 11 * s, ey, 9.5 * s, w=3, c=BLUE) for d in (-1, 1)] + [L([(ex - 2 * s, ey), (ex + 2 * s, ey)], 3, BLUE)]


def small_book(x, y, s=1, c=SKY):
    return [rect(x - 20 * s, y - 26 * s, x + 20 * s, y + 26 * s, w=4, f=c), L([(x - 12 * s, y - 26 * s), (x - 12 * s, y + 26 * s)], 3), L([(x - 4 * s, y - 10 * s), (x + 12 * s, y - 10 * s)], 3)]


def equation(x, y, h, last, c=INK):
    """2 + 2 = last, centred on x (the letter set has no equals sign)."""
    w = h * .14
    return txt("2 + 2", x - h * .7, y - h / 2, h, c, w, mw=400) + [L([(x + h * 1.12, y + d * h), (x + h * 1.58, y + d * h)], w, c) for d in (-.14, .16)] + txt(last, x + h * 2.05, y - h / 2, h, c, w)


def compass(x, y, r, a):
    n = [(math.sin(a + b) * r * k, -math.cos(a + b) * r * k) for b, k in ((0, .78), (1.57, .16), (3.14, .78), (4.71, .16))]
    P = [(x + p, y + q) for p, q in n]
    return [circ(x, y, r, w=5.4, f=WH), circ(x, y, r * .88, w=2.6, c=GR), L([P[1], P[2], P[3], P[1]], 3, INK, GRY), L([P[3], P[0], P[1], P[3]], 3, INK, (226, 72, 62))]


def magnifier(x, y, r):
    return [L([(x + r * .7, y + r * .7), (x + r * 1.7, y + r * 1.7)], 10, BROWN), circ(x, y, r, w=6)]


def puzzle(x, y, s, side, lab, c):
    """Jigsaw piece; side 1 has its tab on the right, side -1 has the matching slot on the left."""
    a, k = 62 * s, 17 * s
    knob = arc_pts(x + a if side > 0 else x - a, y, k, k, -90, 90, 10)
    if side > 0: q = [(x - a, y - a), (x + a, y - a)] + knob + [(x + a, y + a), (x - a, y + a), (x - a, y - a)]
    else: q = [(x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a)] + knob[::-1] + [(x - a, y - a)]
    return [L(q, 5, INK, c)] + txt(lab, x + (0 if side > 0 else 8 * s), y - 17 * s, 34 * s, INK, 4.8 * s, mw=96 * s)


def rocket(x, y, t, left, right):
    """Rocket with a passenger window and two labelled boosters; left/right switch the flames on."""
    o = []
    for d, on in ((-1, left), (1, right)):
        if on: o += [L([(x + d * 60 - 17, y + 86), (x + d * 60 + 5 * math.sin(t * 17 + d), y + 138 + 14 * math.sin(t * 23)), (x + d * 60 + 17, y + 86), (x + d * 60 - 17, y + 86)], 3.8, INK, FIRE)]
    for d, c in ((-1, SKY), (1, (250, 170, 160))): o.append(rect(x + d * 60 - 24, y - 34, x + d * 60 + 24, y + 86, w=4.6, f=c))
    hull = [(-36, 70), (-36, -60), (-24, -104), (0, -136), (24, -104), (36, -60), (36, 70), (-36, 70)]
    return o + [L([(x + a, y + b) for a, b in hull], 5, INK, WH), L([(x - 25, y - 102), (x, y - 136), (x + 25, y - 102), (x - 25, y - 102)], 4, INK, RED), circ(x, y - 46, 25, w=4.6, f=SKY)]


def scale_beam(x, y, tilt, la, lb):
    """Balance with two labelled pans."""
    o = [L([(x, y), (x, G)], 7, BROWN), L([(x - 50, G), (x + 50, G)], 8, BROWN)]
    ends = [(x + d * 135 * math.cos(tilt), y + d * 135 * math.sin(tilt)) for d in (-1, 1)]
    o += [L(ends, 7, BROWN), circ(x, y, 10, w=4, f=GOLD)]
    for (a, b), lab, c in zip(ends, (la, lb), ((250, 170, 160), SKY)):
        o += [L([(a, b), (a - 48, b + 80)], 3), L([(a, b), (a + 48, b + 80)], 3), L([(a - 58, b + 80), (a + 58, b + 80)], 6)]
        o += block(a, b + 53, 100, 48, lab, c, 27)
    return o

WATER, MUD, LEAF, CORAL = (120, 186, 236), (176, 150, 104), (120, 196, 130), (250, 170, 160)


def dollar(x, y, h, c=INK):
    """Dollar sign centred on x, y (the letter set has none)."""
    return txt("S", x, y - h / 2, h, c, h * .13) + [L([(x, y - h * .68), (x, y + h * .68)], h * .1, c)]


def cash(x, y, r=18):
    return [circ(x, y, r, w=3.4, f=GOLD)] + dollar(x, y, r * .95)


def boss(m, s=1):
    """The entrepreneur: a man() with a red tie."""
    (x, y), _ = m[4][0]
    return m + [L([(x - 5 * s, y + 6 * s), (x + 5 * s, y + 6 * s), (x + 8 * s, y + 44 * s), (x, y + 54 * s), (x - 8 * s, y + 44 * s), (x - 5 * s, y + 6 * s)], 2.8, INK, RED)]


def boulder(x, y, r, rot, lab):
    q = [(r * (1 + .07 * math.sin(k * 2.3) + .05 * math.cos(k * 3.7)) * math.cos(k * math.pi / 8), r * (1 + .07 * math.sin(k * 2.3) + .05 * math.cos(k * 3.7)) * math.sin(k * math.pi / 8)) for k in range(16)]
    ls = [L(q + [q[0]], 5.4, INK, (186, 188, 194)), L([(-r * .7, -r * .45), (-r * .45, -r * .62), (-r * .3, -r * .55)], 3.6, GR), L([(r * .4, r * .6), (r * .62, r * .42)], 3.6, GR)]
    return xf(ls + txt(lab, 0, -r * .24, r * .48, INK, r * .075, mw=r * 1.6), 0, 0, 1, rot, x, y)


def globe(x, y, r, t):
    o = [circ(x, y, r, w=5, f=WATER)]
    for k in range(3):
        u = ((t * .16 + k / 3) % 1) * 2 - 1; c = x + u * r * .72; q = r * .34 * (1 - .75 * abs(u))
        v = y + (-.28, .3, -.05)[k] * r; o.append(L([(c + q * (1 + .22 * math.sin(3 * a + k) + .12 * math.sin(5 * a + 2 * k)) * math.cos(a), v + r * (.34, .24, .42)[k] * (1 + .2 * math.sin(2 * a + k) + .14 * math.sin(5 * a + k)) * math.sin(a)) for a in [j * math.pi / 24 for j in range(49)]], 3, INK, LEAF))
    return o


def red_cross(x, y, r, c=RED):
    a = r * .36
    q = [(-a, -r), (a, -r), (a, -a), (r, -a), (r, a), (a, a), (a, r), (-a, r), (-a, a), (-r, a), (-r, -a), (-a, -a), (-a, -r)]
    return [L([(x + u, y + v) for u, v in q], 3.4, INK, c)]


def hospital(x, g, s=1):
    o = [rect(x - 72 * s, g - 118 * s, x + 72 * s, g, w=4.8, f=WH), rect(x - 84 * s, g - 132 * s, x + 84 * s, g - 118 * s, w=4.4, f=SKY), rect(x - 17 * s, g - 44 * s, x + 17 * s, g, w=4, f=SKY)]
    return o + red_cross(x, g - 84 * s, 23 * s) + [rect(x + d * 47 * s - 13 * s, g - 50 * s, x + d * 47 * s + 13 * s, g - 26 * s, w=3.4, f=YEL) for d in (-1, 1)]


def drop(x, y, s=1, c=WATER):
    return [L([(x, y - 18 * s), (x + 11 * s, y + 1 * s), (x + 7 * s, y + 12 * s), (x, y + 15 * s), (x - 7 * s, y + 12 * s), (x - 11 * s, y + 1 * s), (x, y - 18 * s)], 3, INK, c)]


def tap(x, y):
    """Wall tap whose spout ends at x, y; the pipe runs off to the right."""
    q = [(x - 13, y), (x - 13, y - 34), (x + 4, y - 54), (560, y - 54), (560, y - 28), (x + 18, y - 28), (x + 13, y - 22), (x + 13, y), (x - 13, y)]
    return [L(q, 4.8, INK, GRY), L([(x + 62, y - 54), (x + 62, y - 76)], 6), L([(x + 36, y - 78), (x + 88, y - 78)], 9, RED)]


def glass(x, g, u, c=WATER, s=1):
    a, b, h = 24 * s, 18 * s, 58 * s; o = [L([(x - a, g - h), (x + a, g - h), (x + b, g), (x - b, g), (x - a, g - h)], 4, INK, WH)]
    if u > .04:
        k = b + (a - b) * u * .9; v = g - h * u * .9
        o.append(L([(x - k + 3, v), (x + k - 3, v), (x + b - 3, g - 3), (x - b + 3, g - 3), (x - k + 3, v)], 2.4, c, c))
    return o


def cycle(x, y, r, t, c=GREEN, w=9):
    """Three chasing arrows."""
    o = []
    for k in range(3):
        a = math.degrees(t * 2) + 120 * k; e = math.radians(a + 88); px, py = x + r * math.cos(e), y + r * math.sin(e); d = e + math.pi / 2; z = w * 2
        o += [L(arc_pts(x, y, r, r, a, a + 82, 12), w, c), L([(px + math.cos(d) * z, py + math.sin(d) * z), (px + math.cos(e) * z * .8, py + math.sin(e) * z * .8), (px - math.cos(e) * z * .8, py - math.sin(e) * z * .8), (px + math.cos(d) * z, py + math.sin(d) * z)], 3, c, c)]
    return o


def apple(x, y, s=1, bad=False):
    q = [(0, -13), (13, -19), (24, -6), (18, 16), (6, 22), (0, 19), (-6, 22), (-18, 16), (-24, -6), (-13, -19), (0, -13)]
    return [L(sample_organic([(x + a * s, y + b * s) for a, b in q], density=7, seed=3, wobble=.3), 3.8, INK, MUD if bad else (226, 72, 62)), L([(x, y - 13 * s), (x + 4 * s, y - 27 * s)], 4, BROWN)]


def bread(x, y, s=1, bad=False):
    q = [(-28, 16), (-28, -4), (-32, -14), (-18, -22), (18, -22), (32, -14), (28, -4), (28, 16), (-28, 16)]
    return [L([(x + a * s, y + b * s) for a, b in q], 3.8, INK, MUD if bad else (238, 196, 120))]


def carrot(x, y, s=1, bad=False):
    return [L([(x + 14 * s, y - 14 * s), (x + 26 * s, y - 26 * s)], 5, GREEN), L([(x + 8 * s, y - 20 * s), (x + 20 * s, y - 8 * s), (x - 26 * s, y + 20 * s), (x + 8 * s, y - 20 * s)], 3.8, INK, MUD if bad else (240, 140, 60))]


def bin_(x, g, s=1, c=GRY):
    return [L([(x - 50 * s, g - 92 * s), (x + 50 * s, g - 92 * s), (x + 38 * s, g), (x - 38 * s, g), (x - 50 * s, g - 92 * s)], 4.8, INK, c)] + [L([(x + d * 20 * s, g - 76 * s), (x + d * 16 * s, g - 14 * s)], 3.4) for d in (-1, 0, 1)]


def truck(x, g, t, s=1):
    o = [rect(x - 88 * s, g - 96 * s, x + 28 * s, g - 18 * s, w=4.6, f=YEL), L([(x + 28 * s, g - 70 * s), (x + 62 * s, g - 70 * s), (x + 84 * s, g - 42 * s), (x + 84 * s, g - 18 * s), (x + 28 * s, g - 18 * s), (x + 28 * s, g - 70 * s)], 4.6, INK, (226, 72, 62)), L([(x + 42 * s, g - 60 * s), (x + 58 * s, g - 60 * s), (x + 70 * s, g - 42 * s), (x + 42 * s, g - 42 * s), (x + 42 * s, g - 60 * s)], 3.4, INK, SKY)]
    for a in (-56, 52):
        cx = x + a * s; o += [circ(cx, g - 16 * s, 16 * s, w=4.6, f=GR), L([(cx - 9 * s * math.cos(t * 12), g - 16 * s - 9 * s * math.sin(t * 12)), (cx + 9 * s * math.cos(t * 12), g - 16 * s + 9 * s * math.sin(t * 12))], 3)]
    return o


def fridge(x, g, s=1):
    return [rect(x - 38 * s, g - 124 * s, x + 38 * s, g, w=4.8, f=SKY), L([(x - 38 * s, g - 80 * s), (x + 38 * s, g - 80 * s)], 4), L([(x - 26 * s, g - 108 * s), (x - 26 * s, g - 92 * s)], 5), L([(x - 26 * s, g - 66 * s), (x - 26 * s, g - 38 * s)], 5)]


def laptop(x, g, s=1, f=WH):
    return [rect(x - 98 * s, g - 136 * s, x + 98 * s, g - 12 * s, w=5, f=f), L([(x - 122 * s, g), (x + 122 * s, g), (x + 104 * s, g - 12 * s), (x - 104 * s, g - 12 * s), (x - 122 * s, g)], 4.6, INK, GRY)]


def shop(x, g, s=1, c=RED):
    o = [rect(x - 38 * s, g - 50 * s, x + 38 * s, g, w=4, f=WH), rect(x - 26 * s, g - 34 * s, x - 2 * s, g - 12 * s, w=3, f=SKY), rect(x + 8 * s, g - 36 * s, x + 28 * s, g, w=3, f=BROWN)]
    return o + [L([(x + (-46 + 23 * k) * s, g - 48 * s), (x + (-40 + 20 * k) * s, g - 74 * s), (x + (-20 + 20 * k) * s, g - 74 * s), (x + (-23 + 23 * k) * s, g - 48 * s), (x + (-46 + 23 * k) * s, g - 48 * s)], 3.4, INK, c if k % 2 == 0 else WH) for k in range(4)]


def thief(m, s=1):
    """Masked burglar look for a man() figure."""
    hx, hy, ex, ey = face_at(m)
    mask = [L([(ex - 28 * s, ey - 9 * s), (ex + 28 * s, ey - 9 * s), (ex + 26 * s, ey + 8 * s), (ex - 26 * s, ey + 8 * s), (ex - 28 * s, ey - 9 * s)], 3, INK, INK)] + [circ(ex + d * 10 * s, ey, 4.6 * s, w=2, c=WH, f=WH) for d in (-1, 1)]
    return m + mask + [L(arc_pts(hx, hy - 12 * s, 32 * s, 25 * s, 180, 360, 14) + [(hx - 32 * s, hy - 12 * s)], 4, INK, (70, 74, 82))]


def bottle(x, y, s=1, rot=0):
    ls = [L([(-8, -26), (-8, -18), (-15, -8), (-15, 30), (15, 30), (15, -8), (8, -18), (8, -26), (-8, -26)], 3.6, INK, SKY), rect(-10, -35, 10, -26, w=3.4, f=BLUE), rect(-15, 2, 15, 16, w=2.8, f=WH)]
    return xf(ls, 0, 0, s, rot, x, y)


def fish(x, y, s, d, sad, c=(240, 160, 70)):
    o = [L([(x - d * 34 * s, y), (x - d * 62 * s, y - 22 * s), (x - d * 62 * s, y + 22 * s), (x - d * 34 * s, y)], 4, INK, c), circ(x, y, 42 * s, 26 * s, w=4.4, f=c)]
    o += cross(x + d * 18 * s, y - 6 * s, 6 * s, INK, 3.4) if sad else [circ(x + d * 18 * s, y - 6 * s, 4 * s, w=3, f=INK)]
    return o + [L(arc_pts(x + d * 26 * s, y + (16 if sad else 5) * s, 8 * s, 6 * s, *((200, 340) if sad else (20, 160)), 8), 3)]


def leaf(x, y, s=1, rot=0):
    return xf([L(sample_organic([(0, 26), (-20, 4), (-12, -20), (0, -32), (12, -20), (20, 4), (0, 26)], density=8, seed=2, wobble=.2), 3.8, INK, LEAF), L([(0, 34), (0, -18)], 3.4, GREEN)], 0, 0, s, rot, x, y)


def arrow(x0, y0, x1, y1, w=9, c=GREEN):
    a = math.atan2(y1 - y0, x1 - x0); z = w * 2.6
    return [L([(x0, y0), (x1, y1)], w, c)] + [L([(x1, y1), (x1 - z * math.cos(a + d), y1 - z * math.sin(a + d))], w, c) for d in (-.6, .6)]


DARK, SAND = (92, 96, 108), (226, 206, 176)


def poly(q, x=0, y=0, s=1, w=4.4, c=INK, f=None):
    """Closed outline through q, scaled by s and moved to x, y."""
    p = [(x + a * s, y + b * s) for a, b in q]
    return L(p + [p[0]], w, c, f)


def hero(m, s=1, t=0):
    """The striver of this video: a man() with a red headband."""
    hx, hy, *_ = face_at(m); q = 4 * math.sin(t * 9)
    tails = [L([(hx - 25 * s, hy - 18 * s), (hx - 40 * s, hy - (14 - d) * s + q), (hx - 54 * s, hy - (18 - 2 * d) * s - q)], 4.4, RED) for d in (0, 7)]
    return tails + m + [L([(hx - 25 * s, hy - 18 * s), (hx + 25 * s, hy - 18 * s)], 8 * max(.7, s), RED)]


def sit(x, seat, s=1, **k):
    """A man() sitting with his hips at height seat, facing right."""
    m = man(x, seat + 92 * s, s, **k)
    return m[:7] + [L(lim(x, seat, [(82 - 8 * d, 46 * s), (4 + 5 * d, 47 * s)]), 3.6) for d in (0, 1)]


def sofa(x, g, s=1, c=CORAL):
    o = [rect(x - 78 * s, g - 112 * s, x + 66 * s, g - 30 * s, w=4.6, f=c), rect(x - 78 * s, g - 56 * s, x + 70 * s, g - 14 * s, w=4.6, f=c), rect(x - 98 * s, g - 78 * s, x - 70 * s, g - 14 * s, w=4.6, f=c)]
    return o + [L([(x + d * s, g - 14 * s), (x + d * s, g)], 6) for d in (-84, 56)]


def icecream(x, y, s=1):
    return [poly([(-18, 0), (18, 0), (0, 50)], x, y, s, f=(238, 196, 120)), circ(x, y - 14 * s, 23 * s, 21 * s, w=4.2, f=(250, 190, 206)), circ(x + 3 * s, y - 38 * s, 6 * s, w=3.4, f=RED)]


def burger(x, y, s=1):
    o = [L(arc_pts(x, y - 4 * s, 32 * s, 26 * s, 180, 360, 14) + [(x - 32 * s, y - 4 * s)], 4, INK, (238, 180, 96))]
    return o + [rect(x - 34 * s, y - 4 * s, x + 34 * s, y + 4 * s, w=3.4, f=LEAF), rect(x - 31 * s, y + 4 * s, x + 31 * s, y + 13 * s, w=3.4, f=BROWN), rect(x - 31 * s, y + 13 * s, x + 31 * s, y + 24 * s, w=3.8, f=(238, 180, 96))]


def gamepad(x, y, s=1):
    q = [(-36, -14), (36, -14), (46, 20), (30, 24), (18, 8), (-18, 8), (-30, 24), (-46, 20)]
    return [poly(q, x, y, s, f=SKY), L([(x - 30 * s, y - 3 * s), (x - 14 * s, y - 3 * s)], 4), L([(x - 22 * s, y - 11 * s), (x - 22 * s, y + 5 * s)], 4), circ(x + 22 * s, y - 3 * s, 5 * s, w=3, f=RED)]


def tree(x, g, u):
    """Sprout at u = 0, big tree with golden fruit at u = 1."""
    if u < .12: return plant(x, g, .35 + 3 * u)
    h = 60 + 165 * u; r = .45 + 1.05 * u
    o = [poly([(-7 - 9 * u, 0), (7 + 9 * u, 0), (5 + 5 * u, -h), (-5 - 5 * u, -h)], x, g, f=BROWN)]
    o += xf(cloud(x, g - h, r, LEAF), x, g - h, 1.15)
    if u > .8:
        o += [circ(x + a * r, g - h + b * r, 9 + 6 * (u - .8) * 5, w=3.4, f=GOLD) for a, b in ((-40, 2), (-14, -16), (14, 10), (40, -8), (0, 22))]
    return o


def pot(x, g, s=1):
    return [poly([(-40, -52), (40, -52), (30, 0), (-30, 0)], x, g, s, f=(214, 130, 90)), rect(x - 46 * s, g - 64 * s, x + 46 * s, g - 50 * s, w=4.4, f=(214, 130, 90))]


def can(x, y, t):
    """Tilted watering can held at x, y with water falling from its spout."""
    ls = [poly([(-26, -20), (22, -20), (22, 24), (-26, 24)], f=BLUE), L([(22, 14), (58, -16)], 8, BLUE), L([(50, -24), (66, -8)], 7), L(arc_pts(-26, 2, 18, 18, 90, 270, 10), 5)]
    o = xf(ls, 0, 0, 1, .45, x, y)
    return o + [p for k in range(4) for u in [(t * 1.8 + k / 4) % 1] for p in drop(x + 64 + 9 * (k % 2) + 14 * u, y + 22 + 95 * u, .6)]


def monster(x, y, s, t):
    """The fear ghost."""
    q = [(-70, 70), (-72, -10), (-48, -66), (0, -84), (48, -66), (72, -10), (70, 70), (46, 50 + 6 * math.sin(t * 6)), (22, 72), (0, 50 - 6 * math.sin(t * 6)), (-24, 72), (-46, 50)]
    o = [poly(q, x, y, s, 5, f=DARK)]
    for d in (-1, 1): o += [poly([(d * 44, -34), (d * 12, -18), (d * 18, 0), (d * 40, -4)], x, y, s, 3, f=YEL), circ(x + d * 26 * s, y - 12 * s, 4 * s, w=3, f=INK)]
    return o + [poly([(-34, 18), (-20, 26), (-10, 16), (0, 28), (10, 16), (20, 26), (34, 18), (22, 42), (-22, 42)], x, y, s, 3, f=WH)]


def tv(x, y, w, h):
    return [L([(x - 30, y + h / 2), (x - 52, y + h / 2 + 34)], 6), L([(x + 30, y + h / 2), (x + 52, y + h / 2 + 34)], 6), rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, w=6, f=DARK), rect(x - w / 2 + 12, y - h / 2 + 12, x + w / 2 - 12, y + h / 2 - 12, w=3.4, f=SKY)]


def crown(x, y, s=1):
    return [poly([(-30, 0), (-36, -34), (-16, -16), (0, -42), (16, -16), (36, -34), (30, 0)], x, y, s, f=GOLD)]


def scold(m, s=1):
    """A discouraging person: angry eyebrows and a grey cap."""
    hx, hy, *_ = face_at(m)
    return m + brows(m, s) + [L(arc_pts(hx, hy - 14 * s, 31 * s, 24 * s, 180, 360, 14) + [(hx - 31 * s, hy - 14 * s)], 4, INK, DARK)]


CAP = (60, 160, 100)


def saver(m, s=1):
    """The asset builder of this video: a man() with a green cap whose peak points where he looks."""
    hx, hy, ex, _ = face_at(m); d = -1 if ex < hx - 1 else 1
    dome = L(arc_pts(hx, hy - 13 * s, 31 * s, 25 * s, 180, 360, 14) + [(hx - 31 * s, hy - 13 * s)], 4, INK, CAP)
    return m + [dome, L([(hx + d * 24 * s, hy - 13 * s), (hx + d * 52 * s, hy - 10 * s)], 7 * max(.7, s), CAP)]


def stack(x, g, n, r=27):
    """Pile of n coins standing on g."""
    return [circ(x, g - 7 - 11 * k, r, 8, w=3, f=GOLD) for k in range(int(n))]


def browser(x, y, w, h):
    a, b = x - w / 2, y - h / 2
    o = [rect(a, b, a + w, b + h, w=4.6, f=WH), rect(a, b, a + w, b + 24, w=4, f=SKY)] + [circ(a + 13 + 14 * k, b + 12, 4, w=2.4, f=c) for k, c in enumerate((RED, YEL, GREEN))]
    return o + [rect(a + 12, b + 38, a + w * .45, b + h - 14, w=3, f=CORAL)] + [L([(a + w * .55, b + 46 + 18 * k), (a + w - 12, b + 46 + 18 * k)], 4, GR) for k in range(int((h - 50) / 18))]


def pin(x, y, s=1):
    """Map pin whose tip is at x, y."""
    p = arc_pts(x, y - 42 * s, 21 * s, 21 * s, 150, 390, 18)
    return [L(p + [(x, y), p[0]], 4.2, INK, RED), circ(x, y - 42 * s, 8 * s, w=3, f=WH)]


def warn(x, y, s=1):
    return [poly([(0, -30), (34, 28), (-34, 28)], x, y, s, 4.6, f=YEL)] + txt("!", x, y - 13 * s, 34 * s, INK, 5.4 * s)


def wedge(x, y, r, a0, a1, c):
    return [L([(x, y)] + arc_pts(x, y, r, r, a0, a1, 12) + [(x, y)], 4.6, INK, c)]


def building(x, g, s, floors):
    """A shop with extra floors on top as the business grows."""
    o, w = [], 38 * s
    for n in range(int(floors)):
        y = g - 74 * s - 56 * n
        o += [rect(x - w, y - 56, x + w, y, w=4.6, f=(YEL, SKY, MINT)[n % 3])] + [rect(x + d * w * .55 - 13, y - 42, x + d * w * .55 + 13, y - 14, w=3, f=WH) for d in (-1, 0, 1)]
    return o + shop(x, g, s, RED)


PURPLE, LILAC = (138, 92, 200), (214, 196, 242)


def mix_c(a, b, u):
    return tuple(round(p + (q - p) * clampf(u)) for p, q in zip(a, b))


def ghost(ls, u):
    """Fade strokes and fills towards the board; u = 1 leaves a faint trace."""
    return [(p, w, mix_c(c, WH, .86 * u), mix_c(f, WH, u) if f else None) for p, w, c, f in ls]


def capped(m, s=1, c=PURPLE):
    """A man() with a peaked cap in colour c; purple is the brand owner of this video."""
    hx, hy, ex, _ = face_at(m); d = -1 if ex < hx - 1 else 1
    dome = L(arc_pts(hx, hy - 13 * s, 31 * s, 25 * s, 180, 360, 14) + [(hx - 31 * s, hy - 13 * s)], 4, INK, c)
    return m + [dome, L([(hx + d * 24 * s, hy - 13 * s), (hx + d * 52 * s, hy - 10 * s)], 7 * max(.7, s), c)]


def logo(x, y, r, c=PURPLE, kind='star'):
    k = r * .62
    inner = {'star': lambda: [star(x, y, k * 1.15)], 'heart': lambda: heart(x, y + 1, r / 32),
             'square': lambda: [rect(x - k * .8, y - k * .8, x + k * .8, y + k * .8, w=3.4, f=WH)],
             'triangle': lambda: [poly([(0, -k), (k, k * .75), (-k, k * .75)], x, y, 1, 3.4, f=MINT)]}
    return [circ(x, y, r, w=4.6, f=c)] + inner[kind]()


def brand_shop(x, g, s, c=PURPLE, kind='star'):
    return shop(x, g, s, c) + logo(x, g - 74 * s - 20, 25, c, kind)


def megaphone(x, y, s, t):
    o = [poly([(-22, -10), (34, -34), (34, 34), (-22, 10)], x, y, s, f=RED), rect(x - 34 * s, y - 11 * s, x - 22 * s, y + 11 * s, w=4, f=GRY)]
    return o + [L(arc_pts(x + 34 * s, y, (8 + 24 * u) * s, (8 + 24 * u) * s, -40, 40, 10), 4, RED) for k in range(3) for u in [(t * 1.6 + k / 3) % 1]]


def price(x, y, n, c=YEL, w=130):
    q = [(-w / 2, -30), (w / 2, -30), (w / 2, 30), (-w / 2, 30), (-w / 2 - 24, 0)]
    return [poly(q, x, y, f=c), circ(x - w / 2 - 6, y, 5, w=3, f=WH)] + txt(f"Rs {n}", x, y - 19, 38, INK, 5.4, mw=w - 16)


def pillar(x, top, g, lab, c, w=88):
    mid = (top + g) / 2
    return [rect(x - w / 2, top, x + w / 2, g, w=4.8, f=c)] + xf(txt(lab, x, mid - 16, 32, INK, 4.6, mw=176), x, mid, 1, -math.pi / 2)


def blindfold(m, s=1):
    hx, hy, *_ = face_at(m)
    return m + [L([(hx - 30 * s, hy - 4 * s), (hx + 30 * s, hy - 4 * s)], 15 * s, DARK), L([(hx - 30 * s, hy - 4 * s), (hx - 46 * s, hy + 8 * s)], 5, DARK)]


HAIR = (74, 58, 50)


def pro(m, s=1, c=BLUE):
    """The professional of this video: a man() with neat hair and a blue tie."""
    hx, hy, *_ = face_at(m); (x, y), _ = m[4][0]
    tie = poly([(-5, 6), (5, 6), (8, 42), (0, 52), (-8, 42)], x, y, s, 2.8, f=c)
    fringe = [(hx + a * s, hy + b * s) for a, b in ((24, -15), (8, -19), (-10, -15), (-20, -19), (-31, -8))]
    hair = arc_pts(hx, hy, 32 * s, 35 * s, 194, 346, 18) + fringe
    return m + [tie, L(hair + [hair[0]], 3, INK, HAIR)]


def vase(x, g, s, whole, crack=True):
    """Vase standing on g; whole = 0 lies in two pieces, 1 is repaired."""
    if not crack: return [poly([(-15, -90), (15, -90), (11, -70), (36, -40), (22, 0), (-22, 0), (-36, -40), (-11, -70)], x, g, s, f=SKY)]
    zig, u = [(0, -90), (8, -70), (-6, -50), (8, -28), (0, 0)], 1 - whole
    left = poly([(-15, -90)] + zig + [(-22, 0), (-36, -40), (-11, -70)], f=SKY)
    right = poly([(15, -90)] + zig + [(22, 0), (36, -40), (11, -70)], f=SKY)
    return xf([left], 0, 0, s, -1.1 * u, x - 26 * u, g - 12 * u) + xf([right], 0, 0, s, 1.1 * u, x + 26 * u, g - 12 * u)


def door(x, g, u, c, w=112, h=200):
    """Door that swings open from u = 0 to 1 and shows golden light."""
    a, b = x - w / 2, x + w / 2; e = b - w * (1 - .78 * ease(u)); k = 16 * ease(u)
    o = [rect(a, g - h, b, g, w=5, f=(255, 240, 180))]
    if u > .5: o += [star(x - 14, g - h * .55, 25)]
    return o + [L([(b, g - h), (e, g - h + k), (e, g - k * .3), (b, g), (b, g - h)], 4.6, INK, c), circ(e + 10, g - h * .48, 5, w=3, f=GOLD)]


def calendar(x, y, n, total=12, s=1):
    """Calendar page with the first n of total days ticked."""
    o = [rect(x - 100 * s, y - 90 * s, x + 100 * s, y + 90 * s, w=4.8, f=WH), rect(x - 100 * s, y - 90 * s, x + 100 * s, y - 56 * s, w=4.4, f=RED)]
    for k in range(total):
        a, b = x + (-72 + 48 * (k % 4)) * s, y + (-30 + 44 * (k // 4)) * s
        o.append(rect(a - 18 * s, b - 17 * s, a + 18 * s, b + 17 * s, w=2.6, c=GR, f=MINT if k < n else None))
        if k < n: o += [(p, 5, c, f) for p, _, c, f in tick(a, b, 10 * s)]
    return o

