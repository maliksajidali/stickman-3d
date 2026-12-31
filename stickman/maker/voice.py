"""Urdu voice (free Microsoft online voice through edge-tts) and the start time of every phrase."""
import asyncio, re, subprocess
import edge_tts
import numpy as np

SR, VOICE, RATE = 44100, 'ur-PK-AsadNeural', '+8%'
KEEP_AFTER, KEEP_BEFORE, GAP, LEAD, TAIL = .22, .14, .16, .12, 2.2


async def speak(text, tries=6):
    for n in range(tries):
        try:
            audio, words = b'', []
            async for k in edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary').stream():
                if k['type'] == 'audio': audio += k['data']
                elif k['type'] == 'WordBoundary': words.append((k['text'], k['offset'] / 1e7, k['duration'] / 1e7))
            if audio and words: return audio, words
            problem = 'no sound came back'
        except Exception as e: problem = str(e)[:200]
        print(f'voice attempt {n + 1} failed: {problem}'); await asyncio.sleep(3 * 2 ** n)
    raise RuntimeError(f'The voice service did not answer: {problem}')


def letters(s): return len(re.sub(r'[\W_]', '', s))


def starts(phrases, words):
    """Index of the first spoken word of each phrase, matched by letter count (the service joins or splits some words)."""
    total, spoken = sum(map(letters, phrases)), [0]
    for w, *_ in words: spoken.append(spoken[-1] + letters(w))
    k, out, done = spoken[-1] / total, [], 0
    for p in phrases:
        out.append(min(range(len(words)), key=lambda i: abs(spoken[i] - done * k))); done += letters(p)
    return out


async def _all(texts): return [await speak(x) for x in texts]


def narrate(sections):
    """sections: lists of Urdu phrases. Returns (voice samples, timing) with long pauses made shorter."""
    out, pos, times = [np.zeros(int(LEAD * SR), np.float32)], LEAD, []
    for i, (phrases, (mp3, w)) in enumerate(zip(sections, asyncio.run(_all([' '.join(s) for s in sections])))):
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=mp3, capture_output=True, check=True).stdout, np.float32)
        cuts, s = [], max(0, w[0][1] - .06)
        for x, y in zip(w, w[1:]):
            e = x[1] + x[2]
            if y[1] - e > .45: cuts.append((s, e + KEEP_AFTER)); s = y[1] - KEEP_BEFORE
        cuts.append((s, min(len(a) / SR, w[-1][1] + w[-1][2] + .3)))
        start, at = pos, []
        for b, e in cuts:
            at += [pos + x[1] - b for x in w if b - .01 <= x[1] < e]
            c = a[int(b * SR):int(e * SR)].copy(); c[:220] *= np.linspace(0, 1, 220); c[-220:] *= np.linspace(1, 0, 220)
            out.append(c); pos += len(c) / SR
        times.append(dict(start=start, end=pos, phrases=[at[k] for k in starts(phrases, w)]))
        if i < len(sections) - 1: out.append(np.zeros(int(GAP * SR), np.float32)); pos += int(GAP * SR) / SR
    v = np.concatenate(out + [np.zeros(int(TAIL * SR), np.float32)])
    return v / np.abs(v).max() * .8, dict(end=pos + TAIL, sections=times)
