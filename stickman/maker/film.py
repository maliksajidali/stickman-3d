"""Turns a finished plan (see write.py) plus word times into frames. Drawn with cairo, 1080 x 1920, 30 frames a second."""
import math, subprocess
from functools import lru_cache
import cairo
from draw import *
import scenes

W, H, FPS, S = 1080, 1920, 30, 2
SOUND_LEAD = .05
organic = lru_cache(maxsize=60000)(lambda p, seed: sample_organic(p, density=14, seed=seed, wobble=.9))


def clean(s, extra=''):
    """Only letters that exist in the handwriting."""
    s = s.translate(str.maketrans('‘’“”–—', "''''--"))
    return ''.join(ch for ch in s if ch in A).strip()


class Film:
    def __init__(self, plan, timing):
        """plan: {'topic', 'count', 'sections': [{'n', 'title', 'phrases': [roman], 'beats': [{'at', 'scene', 'args', 'label', 'tone'}]}]}
        timing: {'end', 'sections': [{'start', 'end', 'phrases': [start time of each phrase]}]}"""
        self.end, self.items, self.caps, self.sfx, self.cams = timing['end'], [], [], [], []
        secs = plan['sections']
        for i, (s, tm) in enumerate(zip(secs, timing['sections'])):
            a = tm['start'] - .09 if i else 0
            b = timing['sections'][i + 1]['start'] - .09 if i + 1 < len(secs) else self.end
            self.cams.append((a, b, bool(i)))
            if i: self.fx(a, 'whoosh')
            if s.get('n'): self.head(a, b, s['n'], clean(s['title']))
            ats = [a if k == 0 else tm['phrases'][q['at']] - .07 for k, q in enumerate(s['beats'])] + [b]
            for k, q in enumerate(s['beats']):
                self.beat(q, ats[k], ats[k + 1], first=(k == 0 and i > 0), has_head=bool(s.get('n')))
            for k, x in enumerate(s['phrases']):
                e = tm['phrases'][k + 1] if k + 1 < len(s['phrases']) else tm['end'] + .12
                self.caps.append((tm['phrases'][k] - .04 if i or k else 0, e - .04, clean(x)))
        self.caps[-1] = (self.caps[-1][0], self.end + 1, self.caps[-1][2])

    def fx(self, t, name): self.sfx.append((round(max(0, t), 3), name))

    def add(self, fn, a, b, draw=0, pop=None):
        self.items.append((fn, a, b, draw, pop))

    def head(self, a, b, n, title):
        self.add(lambda t: [circ(270, 145, 30, w=4, c=RED, f=WH)] + txt(str(n), 270, 128, 34, RED, 4.4, mw=48), a + .05, b, pop=(270, 145)); self.fx(a + .08, 'pop')
        self.add(lambda t: txt(title, 270, 192, 34, INK, 3.8), a + .1, b, draw=.42)

    def beat(self, q, a, b, first, has_head):
        T = b - a; fn = scenes.SCENES[q['scene']]
        self.add(lambda t: fn(t - a, T, q['args']), a, b, draw=.6 if first else 0)
        if not first and a > 0: self.fx(a, 'whoosh')
        for at, name in scenes.SOUNDS.get(q['scene'], ()): self.fx(a + max(.6 if first else 0, at * T), name)
        words = clean(q.get('label', '')).upper()
        if words:
            y, at = (285 if has_head else 262), a + max(.65 if first else .25, .16 * T)
            c = dict(good=GREEN, bad=RED, info=BLUE)[q.get('tone', 'info')]
            w = min(440, 60 + 30 * sum(A[ch][1] + .015 for ch in words) * 1.4)
            self.add(lambda t: tag(words, 270, y, w, c, 42), at, b, pop=(270, y)); self.fx(at, dict(good='ding', bad='buzz', info='pop')[q.get('tone', 'info')])

    def strokes(self, t):
        a, b, zoom = [c for c in self.cams if c[0] <= t][-1]
        z = 1 + (.05 * (1 - ease((t - a) / .35)) if zoom else 0) + .03 * (t - a) / (b - a)
        for fn, s, e, dr, pop in self.items:
            if s <= t < e:
                ls = fn(t)
                if pop: ls = xf(ls, *pop, max(.05, back((t - s) / .22)))
                yield ls, z, (clampf((t - s) / dr) if dr else 1)
        for s, e, x in self.caps:
            if s <= t < e and x:
                h = min(30, 470 / sum(A[ch][1] + .015 for ch in x))
                yield txt(x, 270, 742, h, (40, 40, 40), h * .125), 1, 1

    def frame(self, cr, t):
        cr.identity_matrix(); cr.set_source_rgb(*(v / 255 for v in WH)); cr.paint()
        boil = int(t * 6) % 2
        for ls, z, frac in self.strokes(t):
            cr.set_matrix(cairo.Matrix(z * S, 0, 0, z * S, (270 - 270 * z) * S, (430 - 430 * z) * S))
            paint(cr, ls, frac, boil)

    def surface(self):
        im = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(im)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        return im, cr

    def still(self, t, path):
        im, cr = self.surface(); self.frame(cr, t); im.flush(); im.write_to_png(str(path))

    def render(self, wav, out):
        im, cr = self.surface()
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
                               '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2',
                               '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
        for f in range(math.floor(self.end * FPS)):
            self.frame(cr, f / FPS); im.flush(); ff.stdin.write(im.get_data())
        ff.stdin.close()
        if ff.wait(): raise RuntimeError('ffmpeg could not write the video')


def paint(cr, ls, frac, boil):
    if frac < 1:
        lens = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p, *_ in ls]; left = sum(lens) * frac
    for n, (p, w, c, f) in enumerate(ls):
        if frac < 1:
            if left <= 0: return
            if left < lens[n]:
                q, r = [p[0]], left
                for a, b in zip(p, p[1:]):
                    d = math.dist(a, b)
                    if r <= d: q.append((a[0] + (b[0] - a[0]) * r / max(d, 1e-6), a[1] + (b[1] - a[1]) * r / max(d, 1e-6))); break
                    q.append(b); r -= d
                p, f = q, None
            left -= lens[n]
        if len(p) < 2: continue
        if len(p) < 12: p = organic(tuple((round(x, 1), round(y, 1)) for x, y in p), n % 7 + 1 + boil)
        cr.move_to(*p[0])
        for q in p[1:]: cr.line_to(*q)
        if f:
            cr.set_source_rgb(f[0] / 255, f[1] / 255, f[2] / 255); cr.fill_preserve()
        cr.set_source_rgb(c[0] / 255, c[1] / 255, c[2] / 255); cr.set_line_width(max(1, w)); cr.stroke()
