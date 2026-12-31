"""The 3D look: gives a finished plan to three/render.js, which films it. Same input, captions and sounds as film.py."""
import hashlib, json, os, subprocess
from pathlib import Path
from film import Film, clean

HERE = Path(__file__).resolve().parent / 'three'
LOOKS = ['pro', 'hero', 'saver', 'capped', 'boss', 'wise']  # the order of scenes.LOOKS


class Film3D(Film):
    def __init__(self, plan, timing):
        self.shots, self.heads = [], []
        super().__init__(plan, timing)

    def head(self, a, b, n, title):
        self.heads.append(dict(n=n, title=title, start=a, end=b)); super().head(a, b, n, title)

    def beat(self, q, a, b, first, has_head):
        self.shots.append(dict(scene=q['scene'], args=q.get('args') or {}, label=clean(q.get('label') or '').upper(), tone=q.get('tone', 'info'), start=round(a, 3), end=round(b, 3), sec=len(self.cams) - 1, n=len(self.shots)))
        super().beat(q, a, b, first, has_head)

    def job(self, look, seed): return dict(end=self.end, look=LOOKS[look], seed=seed, beats=self.shots, heads=self.heads, caps=self.caps)

    def render(self, wav, out, look=1):
        """Raises when the video cannot be made; run.py then uses the flat drawings."""
        path = Path(out).with_suffix('.job.json')
        path.write_text(json.dumps(self.job(look, int(hashlib.sha1(Path(out).stem.encode()).hexdigest(), 16) % 8), ensure_ascii=False))
        minutes = float(os.getenv('MINUTES_3D') or 60)
        try: subprocess.run(['node', str(HERE / 'render.js'), str(path), str(wav), str(out)], check=True, timeout=minutes * 60)
        finally: path.unlink(missing_ok=True)
