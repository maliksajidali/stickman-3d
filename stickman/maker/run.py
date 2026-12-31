#!/usr/bin/env python3
"""Turns scripts into finished stickman videos, without anybody at the keyboard.

  python run.py --count 2 --out ../out                       next scripts from the Google Drive folder that are not on the channel yet
  python run.py --file samples/namoona.txt --out ../out      a script from a file (a test, nothing is read from Google)
  python run.py --check                                      only show what is in the folder

Writes <id>.mp4 and videos.json (same format as stickman/videos.json) for scripts/stickman-post.js.
Needs ffmpeg, GROQ_API_KEY or GEMINI_API_KEY, and for Drive: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, DRIVE_FOLDER.
DRIVE_REFRESH_TOKEN is a second sign-in, made with the same client, that may read Drive (a channel with its own brand account cannot); without it YT_REFRESH_TOKEN reads Drive.
LOOK=2d gives the flat drawings; the normal look is 3D (three/, needs node and Chromium), and 2D is used by itself when 3D fails.
PUBLISH_AT (ISO times, comma separated, the same as for stickman-post.js) decides the background tune: the first video goes public at the first time.
Ends with an error, after making what it can, when a script has a problem or there are not enough scripts: GitHub then sends the owner an email."""
import argparse, json, os, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import script as source

HERE = Path(__file__).resolve().parent


def tune(times, i):
    """Background tune of video number i: calm piano for a morning video, the motivation tune for an evening video (Pakistan time, UTC+5)."""
    if i >= len(times): return 'motivation'
    at = datetime.fromisoformat(times[i].replace('Z', '+00:00')).astimezone(timezone(timedelta(hours=5)))
    return 'piano' if at.hour < 12 else 'motivation'


def make(s, out, music):
    import scenes, sound, voice, write
    from film import Film
    from film3d import Film3D
    look = (os.getenv('LOOK') or '3d').lower()
    t0 = time.time(); p = write.plan(s); (out / f'{s["id"]}.plan.json').write_text(json.dumps(p, ensure_ascii=False, indent=1)); t1 = time.time()
    scenes.LOOK['fn'] = scenes.LOOKS[p['look']]
    vo, timing = voice.narrate([[u for u, _ in x['phrases']] for x in p['sections']])
    if timing['end'] > 175: raise source.BadScript(f'"{s["name"]}": the video would be {timing["end"]:.0f} seconds; a Short can be at most 3 minutes. Shorten the script.')
    film = Film3D(dict(sections=[dict(x, phrases=[r for _, r in x['phrases']]) for x in p['sections']]), timing); t2 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        wav, mp4 = Path(tmp) / 'mix.wav', out / f'{s["id"]}.mp4'; sound.mix(vo, film.sfx, timing['end'], wav, music)
        try:
            if look != '3d': raise RuntimeError('LOOK=2d')
            film.render(wav, mp4, p['look'])
        except Exception as e:  # a flat video is better than no video
            if look == '3d': print(f'::warning::"{s["name"]}" has the flat look today, 3D did not work: {str(e)[:200]}')
            look = '2d'; Film.render(film, wav, mp4)
    print(f'made {s["id"]} from "{s["name"]}": {timing["end"]:.0f} s long, {look}, tune {music} (writing {t1 - t0:.0f} s, voice {t2 - t1:.0f} s, drawing {time.time() - t2:.0f} s)')
    return dict(id=s['id'], file=f'{s["id"]}.mp4', **{k: p[k] for k in ('title', 'tags', 'description', 'thumb')})


def main():
    a = argparse.ArgumentParser(); a.add_argument('--count', type=int, default=2); a.add_argument('--out', default=str(HERE.parent / 'out')); a.add_argument('--file'); a.add_argument('--check', action='store_true')
    a = a.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); problems = []
    if a.file: todo = [source.parse(x, Path(a.file).stem, 'file') for x in source.split_scripts(Path(a.file).read_text())]
    else:
        env = [os.environ.get(k, '').strip(' \t\r\n"\',') for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN', 'DRIVE_REFRESH_TOKEN')]
        token = source.sign_in(*env[:3]); done = source.posted_tags(token)
        drive = source.sign_in(*env[:2], env[3], 'STICKMAN_DRIVE_REFRESH_TOKEN') if env[3] else token
        try: scripts, problems = source.from_drive(os.environ['DRIVE_FOLDER'], drive)
        except RuntimeError as e: raise SystemExit(f'::error::The Drive folder cannot be read ({e}). The sign-in must also allow Google Drive: see README.md.')
        todo = [s for s in scripts if 'sf-' + s['id'] not in done]
        print(f'Drive folder: {len(scripts)} scripts, {len(todo)} not posted yet')
    for s in todo: print(f'  waiting  {s["id"]}  {s["name"]}: {len([x for x in s["sections"] if x["n"]])} points')
    if a.check:
        for x in problems: print('::warning::' + x)
        return
    made = []; entries = []; times = [x.strip() for x in os.getenv('PUBLISH_AT', '').split(',') if x.strip()]
    for s in todo:
        if len(made) == a.count: break
        try: entries.append(make(s, out, tune(times, len(entries)))); made.append(s['id'])
        except source.BadScript as e: problems.append(str(e))
        except Exception as e: problems.append(f'"{s["name"]}" could not be made today: {str(e)[:300]}')
    listing = json.loads((HERE.parent / 'videos.json').read_text())
    (out / 'videos.json').write_text(json.dumps(dict(listing, videos=entries), ensure_ascii=False, indent=2))
    if len(made) < a.count and not a.file: problems.append(f'Only {len(made)} of {a.count} videos made today. Add more scripts to the Drive folder "Stickman Scripts".')
    if problems:
        (out / 'problems.txt').write_text('\n'.join(problems) + '\n')
        for x in problems: print('::warning::' + x)


if __name__ == '__main__': main()
