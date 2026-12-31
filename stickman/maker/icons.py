"""Named pictures for the scenes. icon(name, x, y, size, t) draws one centred on x, y and fitted into a size x size square."""
import math
from functools import lru_cache
from draw import *

SKIN, PAPER = (255, 226, 196), (255, 255, 255)


def _hands(t):
    return [poly([(-60, -12), (-14, -16), (18, -4), (30, 10), (14, 20), (-16, 14), (-60, 16)], f=SKIN), poly([(60, -12), (16, -18), (-14, -8), (-22, 4), (-6, 8), (12, 0), (34, 14), (60, 16)], f=SKIN),
            rect(-84, -18, -58, 22, f=BLUE), rect(58, -18, 84, 22, f=RED)]


def _people(t, n=3):
    return [p for k in range(n) for p in man((k - (n - 1) / 2) * 62, 100, .8)]


def _target(t):
    return [circ(0, 0, 60, f=PAPER), circ(0, 0, 44, f=RED), circ(0, 0, 28, f=PAPER), circ(0, 0, 12, f=RED)] + arrow(74, -66, 6, -5, 6, INK)


def _money(t):
    return [rect(-62, -34 - 9 * k, 62, 30 - 9 * k, f=MINT) for k in range(3)] + [circ(0, -20, 18, f=PAPER)] + dollar(0, -20, 24) + [L([(-46, -20), (-34, -20)], 4), L([(34, -20), (46, -20)], 4)]


def _heart(t): return heart(0, 0, 3.2 + .16 * math.sin(t * 6))
def _broken_heart(t): return heart(0, 0, 3.2) + [L([(2, -30), (-10, -12), (10, 2), (-6, 18), (0, 50)], 6, WH)]


def _hourglass(t):
    return [poly([(-34, -52), (34, -52), (5, 0), (34, 52), (-34, 52), (-5, 0)], f=PAPER), poly([(-18, -26), (18, -26), (0, -2)], w=2, c=GOLD, f=GOLD), poly([(-26, 50), (26, 50), (0, 22)], w=2, c=GOLD, f=GOLD),
            L([(0, 0), (0, 26)], 3, GOLD), L([(-42, -54), (42, -54)], 9, BROWN), L([(-42, 54), (42, 54)], 9, BROWN)]


def _mail(t): return [rect(-56, -36, 56, 36, f=PAPER), L([(-56, -36), (0, 10), (56, -36)], 4.4), circ(52, -36, 14, f=RED)] + txt("1", 52, -45, 18, WH, 3, mw=30)
def _key(t): return [circ(-34, 0, 24, f=GOLD), circ(-34, 0, 9, f=WH), poly([(-11, -6), (60, -6), (60, 22), (48, 22), (48, 7), (36, 7), (36, 18), (24, 18), (24, 7), (-11, 7)], f=GOLD)]
def _pen(t): return xf([rect(-10, -56, 10, 32, f=YEL), poly([(-10, 32), (10, 32), (0, 56)], f=SAND), rect(-10, -66, 10, -54, f=CORAL)], 0, 0, 1, .6)
def _cap(t): return [poly([(0, -36), (74, -8), (0, 20), (-74, -8)], f=DARK), poly([(-38, 6), (0, 20), (38, 6), (38, 34), (0, 46), (-38, 34)], f=DARK), L([(60, -12), (62, 30)], 4, GOLD), circ(62, 36, 7, f=GOLD)]


def _dumbbell(t):
    return [L([(-40, 0), (40, 0)], 9, GR)] + [rect(d * 44 - 9, -32, d * 44 + 9, 32, f=DARK) for d in (-1, 1)] + [rect(d * 62 - 8, -20, d * 62 + 8, 20, f=DARK) for d in (-1, 1)]


def _tea(t):
    o = [poly([(-34, -20), (34, -20), (26, 36), (-26, 36)], f=CORAL), L(arc_pts(34, 4, 17, 16, -90, 90, 10), 5), L([(-48, 42), (48, 42)], 6)]
    return o + [L([(d + 5 * math.sin(k * .9 + t * 5 + d), -30 - 7 * k) for k in range(6)], 3.4, GR) for d in (-14, 4, 20)]


def _gift(t): return [rect(-44, -16, 44, 48, f=CORAL), rect(-52, -36, 52, -14, f=CORAL), rect(-8, -36, 8, 48, f=YEL), L(arc_pts(-18, -48, 18, 13, 0, 360, 16), 4.4, RED), L(arc_pts(18, -48, 18, 13, 180, 540, 16), 4.4, RED)]
def _camera(t): return [rect(-26, -44, 14, -28, f=DARK), rect(-58, -30, 58, 40, f=GRY), circ(0, 5, 27, f=DARK), circ(0, 5, 14, f=SKY), circ(43, -16, 6, f=RED)]
def _mic(t): return [L(arc_pts(0, 0, 32, 36, 0, 180, 14), 5), L([(0, 36), (0, 58)], 5), L([(-24, 58), (24, 58)], 6), poly(arc_pts(0, -34, 19, 20, 180, 360, 10) + arc_pts(0, 6, 19, 20, 0, 180, 10), f=GR)]
def _moon(t): return [poly(arc_pts(0, 0, 46, 46, 60, 300, 24) + arc_pts(22, 0, 40, 40, 285, 75, 20)[::1], f=YEL), star(44, -26, 13), star(58, 16, 9)]
def _bomb(t): return [circ(0, 14, 42, f=DARK), rect(-11, -40, 11, -25, f=GR), L([(0, -40), (8, -56), (28, -58)], 4.4, BROWN)] + rays(32, -60, 6, t * 5, 7, FIRE)
def _magnet(t): return [L(arc_pts(0, 0, 36, 38, 180, 360, 18), 25, INK), L(arc_pts(0, 0, 36, 38, 180, 360, 18), 18, RED), rect(-46, 0, -26, 32, f=RED), rect(26, 0, 46, 32, f=RED), rect(-46, 32, -26, 48, f=GRY), rect(26, 32, 46, 48, f=GRY)]
def _chain(t): return [L(arc_pts(k * 34, 0, 23, 14 if k % 2 else 18, 0, 360, 20), 8, DARK if k % 2 else GR) for k in (-2, -1, 0, 1, 2)]
def _cage(t): return man(0, 62, .62, face='sad') + [L([(d, -78), (d, 66)], 5) for d in (-50, -25, 0, 25, 50)] + [L([(-60, -78), (60, -78)], 8), L([(-60, 66), (60, 66)], 8)]
def _mirror(t): return [circ(0, -14, 42, 54, w=8, c=BROWN, f=SKY), L([(-18, -24), (8, -46)], 5, WH), L([(-14, -2), (20, -30)], 5, WH), rect(-8, 42, 8, 72, f=BROWN)]
def _mask(t): return [poly(arc_pts(0, -10, 48, 34, 180, 360, 16) + [(40, 26), (0, 54), (-40, 26)], f=PAPER), L(arc_pts(0, 12, 22, 20, 15, 165, 10), 5), L(arc_pts(-19, -8, 9, 7, 180, 360, 8), 5), L(arc_pts(19, -8, 9, 7, 180, 360, 8), 5)]
def _ladder(t): return [L([(-28, 64), (-20, -64)], 7, BROWN), L([(28, 64), (20, -64)], 7, BROWN)] + [L([(-27 + k, 50 - 25 * k), (27 - k, 50 - 25 * k)], 6, BROWN) for k in range(5)]
def _mountain(t): return [poly([(-80, 50), (-28, -34), (-4, 2), (22, -58), (82, 50)], f=GRY), poly([(22, -58), (38, -28), (24, -34), (10, -26)], w=3.4, f=WH)] + flag(22, -58, 44, RED)
def _car(t): return [poly([(-74, 24), (-74, -4), (-44, -10), (-24, -36), (26, -36), (46, -10), (74, -2), (74, 24)], f=CORAL), poly([(-34, -10), (-18, -29), (0, -29), (0, -10)], w=3.4, f=SKY), poly([(8, -10), (8, -29), (22, -29), (36, -10)], w=3.4, f=SKY)] + [circ(d, 26, 16, f=GR) for d in (-42, 42)]
def _plane(t): return [poly([(-66, -6), (40, -14), (70, 2), (40, 14), (-62, 10)], f=PAPER), poly([(-64, -6), (-80, -36), (-62, -36), (-42, -8)], f=RED), poly([(6, 4), (-24, 44), (-8, 44), (30, 4)], f=SKY)] + [circ(d, -2, 4, w=3, f=SKY) for d in (-10, 8, 26)]
def _pills(t): return [xf([poly(arc_pts(0, -20, 15, 15, 180, 360, 10) + [(15, 0), (-15, 0)], f=RED), poly(arc_pts(0, 20, 15, 15, 0, 180, 10) + [(-15, 0), (15, 0)], f=PAPER)], 0, 0, 1.25, .7)[k] for k in (0, 1)] + [circ(38, 26, 17, f=SKY), L([(28, 26), (48, 26)], 3.4)]
def _brain(t): return brain(0, 0, 1.1)
def _news(t): return [rect(-46, -56, 46, 56, f=PAPER), rect(-34, -20, 0, 14, w=3.4, f=SKY)] + txt("NEWS", 0, -46, 20, INK, 3.4, mw=80) + [L([(8, -14 + 12 * k), (36, -14 + 12 * k)], 3.4, GR) for k in range(3)] + [L([(-34, 26 + 12 * k), (36, 26 + 12 * k)], 3.4, GR) for k in range(2)]
def _list(t): return [rect(-46, -58, 46, 58, f=PAPER), rect(-18, -66, 18, -50, f=GR)] + [q for k in range(3) for q in [L([(-10, -26 + 30 * k), (34, -26 + 30 * k)], 5, GR)] + [(p, 5, c, f) for p, _, c, f in tick(-27, -26 + 30 * k, 9)]]
def _food(t): return [circ(0, 20, 58, 22, f=PAPER), circ(-16, 8, 25, 16, f=(238, 180, 96)), circ(22, 10, 16, 13, f=LEAF), L([(-74, -14), (-74, 44)], 4.4), L([(74, -14), (74, 44)], 4.4)]
def _football(t): return xf([circ(0, 0, 44, f=PAPER), poly([(0, -17), (16, -5), (10, 14), (-10, 14), (-16, -5)], f=INK)] + [L([(17 * math.sin(a), -17 * math.cos(a)), (42 * math.sin(a), -42 * math.cos(a))], 4) for a in [k * 1.2566 for k in range(5)]], 0, 0, 1, t)
def _question(t): return txt("?", 0, -60, 120, RED, 14, mw=400)
def _graph(t, up=True):
    p = [(-56, 32), (-24, 4), (0, 16), (52, -46)] if up else [(-56, -40), (-24, -10), (0, -22), (52, 36)]
    return [L([(-66, -60), (-66, 50), (66, 50)], 5), L(p[:-1], 8, GREEN if up else RED)] + arrow(*p[-2], *p[-1], 8, GREEN if up else RED)


ICONS = {
    # money and work
    'money': _money, 'coin': lambda t: cash(0, 0, 40), 'coins': lambda t: stack(-30, 40, 4) + stack(30, 40, 7), 'piggy_bank': lambda t: piggy(0, 0, 1), 'gem': lambda t: gem(0, 0, 1.4),
    'briefcase': lambda t: briefcase(0, 0, 1.3), 'shop': lambda t: shop(0, 0, 1.5), 'building': lambda t: building(0, 0, 1.2, 2), 'laptop': lambda t: laptop(0, 0, .7, SKY), 'website': lambda t: browser(0, 0, 150, 120),
    'chart_up': _graph, 'chart_down': lambda t: _graph(t, False), 'box': lambda t: box(0, 0, 1.6), 'truck': lambda t: truck(0, 0, t), 'price_tag': lambda t: price(0, 0, 99), 'handshake': _hands,
    'megaphone': lambda t: megaphone(0, 0, 1.4, t), 'mail': _mail, 'checklist': _list, 'contract': _news, 'target': _target, 'calendar': lambda t: calendar(0, 0, 7),
    # people, feelings and mind
    'heart': _heart, 'broken_heart': _broken_heart, 'brain': _brain, 'bulb': lambda t: bulb(0, 0), 'people': _people, 'family': lambda t: man(-60, 100, .85) + man(60, 100, .8) + man(0, 100, .5), 'friends': lambda t: man(-34, 100, .8, ra=(70, 100)) + man(34, 100, .8, la=(-70, -100)),
    'question': _question, 'mask': _mask, 'mirror': _mirror, 'cage': _cage, 'monster': lambda t: monster(0, 0, 1, t), 'fire': lambda t: fire(0, 0, 1.4, t), 'bomb': _bomb, 'star': lambda t: [star(0, 0, 40)],
    # learning and goals
    'book': lambda t: book(0, 0, 1), 'small_book': lambda t: small_book(0, 0, 2, CORAL), 'pen': _pen, 'graduation_cap': _cap, 'trophy': lambda t: trophy(0, 0, 1.5), 'crown': lambda t: crown(0, 0, 1.4), 'flag': lambda t: flag(0, 0, 100, RED), 'mountain': _mountain,
    'ladder': _ladder, 'rocket': lambda t: rocket(0, 0, t, True, True), 'compass': lambda t: compass(0, 0, 50, .5 * math.sin(t * 3)), 'key': _key, 'lock': lambda t: lock(0, 0, 1.4), 'shield': lambda t: shield(0, 0, 1.3), 'magnifier': lambda t: magnifier(0, 0, 34),
    'puzzle': lambda t: puzzle(0, 0, 1, 1, "", MINT), 'magnet': _magnet, 'chain': _chain, 'warning': lambda t: warn(0, 0, 1.5), 'gift': _gift, 'balloon': lambda t: balloon(0, 0, 40, 0), 'news': _news,
    # time and daily life
    'clock': lambda t: clock(0, 0, 52, t * 2), 'hourglass': _hourglass, 'sun': lambda t: sun(0, 0, 36, t), 'moon': _moon, 'phone': lambda t: phone(0, 0, 70, 116) + [circ(0, -4, 22, f=BLUE), L([(-6, -14), (12, -4), (-6, 7), (-6, -14)], 3, WH, WH)], 'tv': lambda t: tv(0, 0, 130, 90) + scribble(0, 0, t * 9),
    'gamepad': lambda t: gamepad(0, 0, 1.4), 'headphones': lambda t: headphones(0, 0, 1.3), 'music': lambda t: note(-20, 10, INK) + note(20, -4, BLUE), 'camera': _camera, 'mic': _mic, 'house': lambda t: house(0, 0, 1), 'car': _car, 'plane': _plane, 'globe': lambda t: globe(0, 0, 50, t),
    'tea': _tea, 'food': _food, 'burger': lambda t: burger(0, 0, 1.6), 'icecream': lambda t: icecream(0, 0, 1.3), 'apple': lambda t: apple(0, 0, 2), 'carrot': lambda t: carrot(0, 0, 2), 'water': lambda t: glass(0, 0, .8, s=1.6), 'bottle': lambda t: bottle(0, 0, 1.5),
    'dumbbell': _dumbbell, 'football': _football, 'pills': _pills, 'hospital': lambda t: hospital(0, 0, .8), 'battery_full': lambda t: battery(0, 0, 1), 'battery_low': lambda t: battery(0, 0, .15), 'sofa': lambda t: sofa(0, 0, .8), 'trash': lambda t: bin_(0, 0, 1),
    'plant': lambda t: pot(0, 0, .8) + plant(0, -50, 1), 'tree': lambda t: tree(0, 0, 1), 'leaf': lambda t: leaf(0, 0, 1.6), 'cloud': lambda t: cloud(0, 0, 1, SKY), 'umbrella': lambda t: umbrella(0, 0, .9), 'fish': lambda t: fish(0, 0, 1, 1, False), 'snail': lambda t: snail(0, 0),
}


@lru_cache(maxsize=None)
def _fit(name):
    xs, ys = zip(*(q for p, *_ in ICONS[name](0) for q in p))
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys))


def icon(name, x, y, size, t=0, rot=0):
    cx, cy, span = _fit(name)
    return xf(ICONS[name](t), cx, cy, size / span, rot, x - cx, y - cy)
