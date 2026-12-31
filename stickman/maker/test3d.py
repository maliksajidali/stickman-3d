"""Checks that every scene, picture and outfit the script writer can choose also exists in 3D: python test3d.py"""
import re
from pathlib import Path
import film3d, icons, scenes

T = Path(__file__).resolve().parent / 'three'
js = (T / 'scenes.js').read_text(); have = set(re.findall(r'^X\.(\w+)=', js, re.M))
assert not set(scenes.SCENES) - have, f'scenes missing in 3D: {set(scenes.SCENES) - have}'
pic = (T / 'icons.js').read_text(); pic = pic[pic.index('const M={'):]
missing = [n for n in icons.ICONS if not re.search(rf'(?<![\w.]){n}(?=[:,}}])', pic)]
assert not missing, f'pictures missing in 3D: {missing}'
assert [f.__name__ for f in scenes.LOOKS] == film3d.LOOKS
print(f'{len(scenes.SCENES)} scenes, {len(icons.ICONS)} pictures and {len(film3d.LOOKS)} outfits are there in 3D')
