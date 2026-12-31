"""Writes the two background tunes, piano.mp3 and motivation.mp3. The notes are our own; the instruments are the FluidR3 GM
sound font (MIT licence), so no recording of anybody else is used. The videos only use the finished mp3 files: run this again
only to change a tune. Needs mido, fluidsynth, fluid-soundfont-gm and ffmpeg."""
import random, subprocess
from pathlib import Path
import mido

SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'


class Tune:
    def __init__(self, bpm, seed): self.bpm, self.ev, self.r, self.prog = bpm, [], random.Random(seed), {}
    def inst(self, ch, prog, vol, pan=64, rev=50): self.prog[ch] = (prog, vol, pan, rev)
    def n(self, ch, beat, note, dur, vel, loose=.012):
        beat = max(0, beat + self.r.uniform(-loose, loose)); vel = max(1, min(127, int(vel + self.r.uniform(-5, 5))))
        self.ev += [(beat, 1, ch, note, vel), (beat + dur, 0, ch, note, 0)]
    def save(self, path):
        mid = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mid.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(self.bpm)))
        for ch, (p, v, pan, rev) in self.prog.items():
            if ch != 9: tr.append(mido.Message('program_change', channel=ch, program=p))
            for c, x in ((7, v), (10, pan), (91, rev), (93, 10)): tr.append(mido.Message('control_change', channel=ch, control=c, value=x))
        now = 0
        for b, on, ch, note, vel in sorted(self.ev):
            t = int(b * 480); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=note, velocity=vel, time=t - now)); now = t
        mid.save(path)


def piano(bars):
    """Calm piano with quiet strings."""
    t = Tune(70, 2); t.inst(0, 0, 100, 60, 70); t.inst(1, 48, 46, 70, 80)
    ch = [(48, [55, 60, 64]), (47, [55, 59, 62]), (45, [52, 57, 60]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62]), (41, [53, 57, 60]), (43, [55, 60, 62])]
    mel = [[(0, 67, 2), (2, 64, 2)], [(0, 62, 3)], [(0, 64, 2), (2, 60, 2)], [(0, 65, 1.5), (1.5, 64, .5), (2, 60, 2)], [(0, 67, 2), (2, 72, 2)], [(0, 71, 3)], [(0, 69, 2), (2, 65, 2)], [(0, 67, 4)]]
    for b in range(bars):
        o = b * 4; root, c = ch[b % 8]; t.n(0, o, root, 3.9, 50)
        for k, x in enumerate([c[0], c[1], c[2], c[1], c[0], c[1], c[2], c[1]]):
            if k: t.n(0, o + k * .5, x, 1.1, 36 + (4 if k % 4 == 0 else 0))
        if b >= 2:
            for x in c: t.n(1, o, x, 4, 44)
        if b >= 4 and b % 16 < 12:
            for at, x, d in mel[b % 8]: t.n(0, o + at, x, d, 56)
    return t


def hope(bars):
    """Steady hopeful build: muted guitar pulse, piano, strings, soft kick."""
    t = Tune(96, 4); t.inst(0, 28, 60, 48, 40); t.inst(1, 0, 84, 70, 60); t.inst(2, 48, 56, 64, 80); t.inst(3, 33, 78, 64, 15); t.inst(9, 0, 60, 64, 30)
    ch = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    for b in range(bars):
        o = b * 4; root, c = ch[b % 4]
        for k in range(8): t.n(0, o + k * .5, c[(0, 1, 2, 1)[k % 4]], .35, 58 if k % 4 == 0 else 44)
        for i, x in enumerate(c): t.n(1, o + i * .015, x, 3.6, 50)
        t.n(1, o + 2.5, c[2], 1.4, 40)
        if b >= 2: t.n(3, o, root, 3.6, 62)
        if b >= 4:
            for x in c: t.n(2, o, x, 4, 50)
        if b >= 4:
            for k in range(4): t.n(9, o + k, 36, .2, 50 if k % 2 == 0 else 34)
    return t


# name: (tune, tone, first second to keep: from there all instruments play)
TUNES = {'piano': (piano, 'lowpass=f=7500', 13.71), 'motivation': (hope, 'lowpass=f=7500', 10)}
LONG = 180  # a Short is at most 175 seconds long, see run.py

if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    for name, (fn, tone, skip) in TUNES.items():
        total = LONG + skip; t = fn(int(total * fn(1).bpm / 240) + 1); mid, wav = here / f'{name}.mid', here / f'{name}.wav'; t.save(mid)
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.6', '-r', '44100', '-F', str(wav), SF, str(mid)], check=True)
        # small dip where the voice has its consonants, then both tunes at the same loudness
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(wav), '-af', f'highpass=f=45,{tone},equalizer=f=2500:t=q:w=1:g=-4,loudnorm=I=-18:TP=-2:LRA=9,atrim={skip}:{total},asetpts=PTS-STARTPTS', '-ac', '1', '-ar', '44100', '-b:a', '128k', str(here / f'{name}.mp3')], check=True)
        mid.unlink(); wav.unlink()
