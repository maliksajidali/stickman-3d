"""Voice + self-made sound effects + an original background tune (music/). Nothing here is taken from somebody's recording."""
import subprocess, wave
from pathlib import Path
import numpy as np

SR, RND = 44100, np.random.default_rng(3)


def tt(d): return np.arange(int(d * SR)) / SR
def pl(f, d, k=6): t = tt(d); return (np.sin(6.283 * f * t) + .35 * np.sin(12.566 * f * t) + .12 * np.sin(18.85 * f * t)) * np.exp(-k * t) * np.minimum(1, t * 300)
def sweep(a, b, d): t = tt(d); return np.sin(6.283 * (a * t + (b - a) * t * t / (2 * d)))
def noise(d, sm): x = RND.standard_normal(int(d * SR) + sm); return np.convolve(x, np.ones(sm) / sm ** .5, 'valid')[:int(d * SR)]
def env(d): return np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 2


def steps(parts, total):
    o = np.zeros(int(total * SR))
    for at, c in parts: i = int(at * SR); o[i:i + len(c)] += c
    return o


thump = lambda a, b, g: sweep(a, b, .16) * np.exp(-20 * tt(.16)) * g
F = {'thud': sweep(150, 50, .28) * np.exp(-11 * tt(.28)) * 1.1, 'pop': sweep(380, 900, .09) * env(.09) * .7, 'whoosh': noise(.34, 14) * env(.34) * .28,
     'ding': pl(1318, .7, 6) * .5, 'buzz': np.sign(np.sin(6.283 * 130 * tt(.3))) * env(.3) * .22, 'tick': pl(1800, .05, 60) * .5,
     'sting': (pl(155, .7, 4) + pl(164, .7, 4) + pl(233, .7, 4)) * .45, 'boing': sweep(180, 620, .35) * np.exp(-5 * tt(.35)) * .7,
     'run': steps([(k * .095, pl(520 if k % 2 else 430, .07, 45)) for k in range(9)], .95) * .5,
     'beat': steps([(0, thump(95, 55, 1.3)), (.2, thump(80, 48, .9))], .4)}


def smooth(x, n):
    """Average over n samples around each sample."""
    c = np.cumsum(np.concatenate([np.zeros(1), x])); ix = np.arange(len(x)); lo, hi = np.maximum(0, ix - n // 2), np.minimum(len(x), ix + n // 2 + 1)
    return (c[hi] - c[lo]) / (hi - lo)


def loud(x): return np.sqrt((x ** 2).mean())


def mix(voice, sounds, end, path, music):
    """music: name of a tune in music/. It stays about 17 dB under the voice and rises slowly, a little, where nobody speaks."""
    N = int(end * SR); vo = np.pad(voice, (0, max(0, N - len(voice))))[:N]
    fx = np.zeros(N)
    for t, n in sounds:
        i = int(t * SR); c = F[n][:max(0, N - i)]; fx[i:i + len(c)] += c
    tune = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(Path(__file__).resolve().parent / 'music' / f'{music}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    mu = np.frombuffer(tune, np.float32)[:N]
    if len(mu) < N: raise RuntimeError(f'the tune {music} is shorter than the video')
    e = np.sqrt(np.maximum(0, smooth(vo ** 2, 4410))); talk = e > .03
    duck = 1.5 - .5 * smooth(np.clip(e / .05, 0, 1), int(.7 * SR))
    fade = np.ones(N); fade[:2200] = np.linspace(0, 1, 2200); n = int(1.2 * SR); fade[-n:] = np.linspace(1, 0, n)
    x = vo + fx * .28 + mu * loud(vo[talk]) / loud(mu) * 10 ** (-17 / 20) * duck * fade; x = np.tanh(x * 1.05) * .9
    with wave.open(str(path), 'wb') as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((x * 32767).astype('<i2').tobytes())
