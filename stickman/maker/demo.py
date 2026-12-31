"""Films a short clip in 3D without any key, voice or Google: python demo.py out.mp4. It shows that the drawing tools work on this computer."""
import sys, tempfile
from pathlib import Path
import numpy as np
import sound, write  # write: only to see that it loads
from film3d import Film3D

plan = dict(sections=[
    dict(n=None, title='', phrases=['Ye sirf aik test hai'], beats=[dict(at=0, scene='growth', args={}, label='test', tone='good')]),
    dict(n=1, title='Test', phrases=['Sab theek chal raha hai'], beats=[dict(at=0, scene='push', args=dict(text='TEST'))])])
timing = dict(end=5.0, sections=[dict(start=0, end=2.4, phrases=[0]), dict(start=2.6, end=4.8, phrases=[2.7])])
film = Film3D(plan, timing)
with tempfile.TemporaryDirectory() as tmp:
    wav = Path(tmp) / 'mix.wav'
    hum = .2 * np.sin(6.283 * 220 * np.arange(int(4.8 * sound.SR)) / sound.SR)  # stands in for the voice
    sound.mix(hum, film.sfx, timing['end'], wav, 'piano')
    film.render(wav, sys.argv[1])
