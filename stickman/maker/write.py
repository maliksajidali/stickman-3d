"""Asks the free AI (Groq, then Gemini) for the spoken Urdu, the Roman captions, the scenes and the YouTube title of one script.
Every answer is checked; a bad one is asked again."""
import json, os, re, sys, time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent

from icons import ICONS
from scenes import SPECS, LOOKS
from film import clean

COUNTING = [None, ('ایک', 'aik'), ('دو', 'do'), ('تین', 'teen'), ('چار', 'chaar'), ('پانچ', 'paanch'), ('چھ', 'chhay'), ('سات', 'saat'), ('آٹھ', 'aath'), ('نو', 'nau'), ('دس', 'das'),
            ('گیارہ', 'gyarah'), ('بارہ', 'baarah'), ('تیرہ', 'terah'), ('چودہ', 'chaudah'), ('پندرہ', 'pandrah'), ('سولہ', 'solah'), ('سترہ', 'satrah'), ('اٹھارہ', 'atharah'), ('انیس', 'unnees'), ('بیس', 'bees')]


def llm_call(url, body, headers):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json', 'User-Agent': 'stickman-3d', **headers}), timeout=240))


def ask(prompt, accept):
    """Asks until accept(answer, try number) takes the answer; the reason of a refusal goes into the next question."""
    groq, gem = os.getenv('GROQ_API_KEY'), os.getenv('GEMINI_API_KEY'); big = os.getenv('GROQ_MODEL') or 'openai/gpt-oss-120b'
    tries, why, answers = [big, big, 'gemini', big, 'openai/gpt-oss-20b', big, 'gemini', big, big], '', 0
    for m in tries:
        text = prompt + (f'\n\nYour last answer was refused: {why}. Correct exactly that and answer again.' if why else '')
        try:
            if m == 'gemini':
                if not gem: continue
                model = os.getenv('GEMINI_MODEL') or 'gemini-3.5-flash'
                raw = llm_call(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', {'contents': [{'parts': [{'text': text}]}], 'generationConfig': {'responseMimeType': 'application/json'}}, {'x-goog-api-key': gem})['candidates'][0]['content']['parts'][0]['text']
            else:
                if not groq: continue
                raw = llm_call('https://api.groq.com/openai/v1/chat/completions', {'model': m, 'messages': [{'role': 'user', 'content': text}], 'response_format': {'type': 'json_object'}, 'temperature': .5, 'max_completion_tokens': 6000,
                               **({'reasoning_effort': 'low'} if 'gpt-oss' in m else {})}, {'Authorization': 'Bearer ' + groq})['choices'][0]['message']['content']
        except Exception as e:
            code = getattr(e, 'code', 0); print(f'{m} did not answer: {str(e)[:200]}', file=sys.stderr)
            if m != 'gemini': time.sleep(30 if code in (413, 429) else 5)
            continue
        answers += 1
        try: return accept(raw.strip().removeprefix('```json').removeprefix('```').removesuffix('```'), answers)
        except (AssertionError, KeyError, ValueError, TypeError, AttributeError, IndexError) as e:
            why = str(e)[:300] or type(e).__name__; print(f'{m} answer {answers} refused: {why}', file=sys.stderr)
    raise RuntimeError(f'the free AI gave no usable answer ({why or "no reply; check GROQ_API_KEY and its daily limit"})')


WEAK = set('ka ki ke kay ko ne se mein main par pe tak hai hain ho hota hoti hote tha thi the liye bhi hi wala wali wale walay walon gaya gayi raha rahi rahe sakta sakti sakte karo karna karne chahiye aur'.split())


def phrases(tokens):
    """Cuts [(urdu word, roman word)] into captions of at most 28 letters: at punctuation, and never before a word that belongs to the one before it."""
    n = len(tokens); best = [(0, 0)] + [(1e9, 0)] * n
    text = lambda a, b: ' '.join(r for _, r in tokens[a:b])
    for b in range(1, n + 1):
        for a in range(max(0, b - 7), b):
            size, cost = len(text(a, b)), best[a][0]
            if size > 28 and b - a > 1: continue
            cost += abs(size - 20) / 10 + (2 if b - a == 1 else 0)
            cost += 20 * sum(u[-1] in '۔؟!:' for u, _ in tokens[a:b - 1]) + 1.5 * sum(u[-1] in '،,' for u, _ in tokens[a:b - 1])
            cost += 1.5 * sum(r.lower() in ('kyunke', 'lekin', 'magar', 'balke', 'jab', 'agar') for _, r in tokens[a + 1:b])  # a new thought starts a new caption
            if b < n and tokens[b - 1][0][-1] not in '۔؟!:،,':
                cost += 1 + (3 if tokens[b][1].lower().strip('.,!?') in WEAK - {'aur'} else 0) + (1.5 if tokens[b - 1][1].lower() == 'aur' else 0)
            if cost < best[b][0]: best[b] = (cost, a)
    out, b = [], n
    while b: a = best[b][1]; out.append((' '.join(u for u, _ in tokens[a:b]), text(a, b))); b = a
    return out[::-1]


def words(part):
    """[{title, phrases: [(urdu, roman)]}] for a few sections. The AI spells every single word, so captions always match the voice."""
    rows = []
    for i, s in enumerate(part):
        title = s['title'].split()
        if title: title[-1] = title[-1].rstrip('۔.:،,!؟?') + ('؟' if title[-1][-1] in '؟?' else '۔')
        rows.append(dict(i=i, n=len(title), all=[w for w in title + s['text'].split() if re.search(r'\w', w)]))
    english = sorted({x for r in rows for w in r['all'] for x in re.findall(r"[A-Za-z][A-Za-z'-]*", w)}); sounds = {}
    show = [{f'{k}:{w}': '' for k, w in enumerate(r['all'])} for r in rows]
    prompt = f"""Below are the words of an Urdu narration, numbered. Fill in every empty value: the same word in simple Roman Urdu as Pakistanis type it in chats (woh, kyunke, zaroori, mehnat, khauf, ghaltiyon, nahi, hain, tumhein).
Look at the whole sentence to read a word right (کم = kam, کے = ke, میں = mein, کیا = kya or kiya). One Urdu word gives one Roman word. English words that are written in Urdu letters get their English spelling (نیٹ ورک = network). English words and digits stay as they are. No punctuation. Keep all keys exactly.
"sounds": how each of these English words is written in Urdu letters (network = نیٹ ورک): {json.dumps(english)}
WORDS:
{json.dumps(show, ensure_ascii=False, indent=0)}
Return JSON only: {{"sections": [the {len(show)} objects above with the values filled in], "sounds": {{}}}}"""

    def urdu(w): return re.sub(r"[A-Za-z][A-Za-z'-]*", lambda m: sounds.get(m[0].lower(), m[0]), w)

    def ok(raw, tries):
        raw = json.loads(raw); got = raw['sections']; out = []
        assert len(got) == len(rows), f'wrong number of sections, {len(rows)} are needed'
        for k, v in (raw.get('sounds') or {}).items():
            if v and not re.search('[A-Za-z]', str(v)): sounds[str(k).lower()] = str(v).strip()
        for g, r in zip(got, rows):
            given = {int(k.split(':')[0]): (k.split(':', 1)[1].strip(), str(v)) for k, v in g.items()}; tokens = []
            for k, w in enumerate(r['all']):
                assert k in given and given[k][0] == w, f'section {r["i"]}: the key {k}:{w} is missing'
                roman = clean(w if re.fullmatch(r"[A-Za-z0-9'%.,-]+", w) else given[k][1]).strip(' .,!?')
                assert roman, f'section {r["i"]}: {k}:{w} is empty'
                tokens.append((w, roman + {'۔': '.', '،': ',', ',': ',', '؟': '?', '?': '?', '!': '!'}.get(w[-1], '')))
            title = ' '.join(x for _, x in tokens[:r['n']]).rstrip('.')
            while len(title) > 34: title = title.rsplit(' ', 1)[0]
            done = (phrases(tokens[:r['n']]) if r['n'] else []) + phrases(tokens[r['n']:])
            out.append(dict(i=r['i'], title=title[:1].upper() + title[1:], phrases=[(urdu(u), x[:1].upper() + x[1:] if not j or done[j - 1][0][-1] in '۔؟!' else x) for j, (u, x) in enumerate(done)]))
        left = [w for w in english if w.lower() not in sounds]
        assert not left or tries > 2, f'"sounds" lacks {", ".join(left)}'  # the voice can also say them in English letters, only less well
        return out
    return ask(prompt, ok)


def fix_args(scene, args):
    """The arguments a scene needs, cleaned; raises on a wrong picture or a missing word."""
    out = {}
    for k, kind in SPECS[scene][1].items():
        name = k.rstrip('?'); v = args.get(name)
        if not v and k.endswith('?'): continue
        if kind == 'picture': assert v in ICONS, f'unknown picture {v}'
        elif kind == 'pictures':
            v = [x for x in (v if isinstance(v, list) else [v]) if x in ICONS][:3]; assert v, 'no known pictures'
        elif kind == 'word': v = clean(str(v or '')).upper(); assert 0 < len(v) <= 16, f'word "{v}" missing or too long'
        elif kind == 'words':
            if isinstance(v, str): v = v.split(',')
            v = [clean(str(x)).upper() for x in v or []][:4]; assert len(v) >= 2 and all(2 <= len(x) <= 18 for x in v), 'bad words'
        else: v = v if v in kind else kind[0]
        out[name] = v
    if scene == 'talk': assert out, 'talk needs a text or a picture'
    return out


def visuals(sections, count):
    """Scenes for every section: [[{at, scene, args, label, tone}]]."""
    rows = [dict(i=i, title=s['title'], phrases={k: r for k, (_, r) in enumerate(s['phrases'])}) for i, s in enumerate(sections)]
    menu = '\n'.join(f'- {n}: {what}. args: {json.dumps(a) if a else "none"}' for n, (what, a) in SPECS.items())
    prompt = f"""You are the director of a whiteboard stickman video. The narration is Roman Urdu. Choose animated scenes that SHOW what is being said.
SCENES (use only these names; an argument ending in ? is optional):
{menu}
PICTURES (use only these names for "picture"/"pictures", "bad" and "good"): {', '.join(ICONS)}
Rules:
- Each section gets 2 scenes, or 3 when it has 7 or more phrases, or 1 when it has 2 phrases or fewer. "at" is the number of the phrase where the scene starts; the first scene has at 0, scenes are at least 2 phrases apart.
- The scene must fit the meaning of exactly those phrases. Prefer a scene that tells a small story over "show". Never use the same scene twice in a row, and at most twice in the whole video.
- Words in args are Roman Urdu or common English, at most 12 characters, from the narration.
- "label" is the message of the scene in 2 or 3 strong Roman Urdu words (at most 18 characters), like BAHAR NIKLO, WAQT ZAYA, SABR KARO, DAR KO HATAO. Never a single vague word, never the section title or its number. "tone": good, bad or info.
- Use a picture name only if it is in the list above, letter by letter.
NARRATION:
{json.dumps(rows, ensure_ascii=False)}
Return JSON only: {{"sections": [{{"i": 0, "beats": [{{"at": 0, "scene": "...", "args": {{}}, "label": "...", "tone": "good"}}]}}]}}"""

    def ok(raw, tries):
        got = {int(g['i']): g['beats'] for g in json.loads(raw)['sections']}; plan, used, before = [], {}, None
        for i, s in enumerate(sections):
            beats, n = [], len(s['phrases'])
            for q in sorted(got.get(i) or [], key=lambda q: int(q.get('at', 0))):
                at, scene = int(q.get('at', 0)) if beats else 0, q.get('scene')
                try:
                    assert scene in SPECS, f'unknown scene {scene}'
                    args = fix_args(scene, q.get('args') or {})
                except AssertionError as e: print(f'section {i}: scene skipped, {e}', file=sys.stderr); continue
                if at >= n or (beats and at < beats[-1]['at'] + 2) or scene == before or used.get(scene, 0) >= 3: continue
                label = clean(str(q.get('label') or ''))
                beats.append(dict(at=at, scene=scene, args=args, label=label if ' ' in label and len(label) <= 22 and 'number' not in label.lower() else '', tone=q.get('tone') if q.get('tone') in ('good', 'bad', 'info') else 'info'))
                before = scene; used[scene] = used.get(scene, 0) + 1
            assert beats, f'section {i} has no usable scene'
            plan.append(beats)
        full = [len(b) for b, s in zip(plan, sections) if len(s['phrases']) >= 5]
        assert not full or sum(x >= 2 for x in full) >= .6 * len(full), 'too few scenes'
        if count >= 3:  # the opening counts the points
            plan[0] = [dict(at=0, scene='boxes', args=dict(count=count), label='', tone='info')] + [q for q in plan[0] if q['at'] >= 2][-1:]
        return plan
    return ask(prompt, ok)


def listing(script, sections):
    """Title, thumbnail words and tags."""
    roman = ' '.join(r for s in sections for _, r in s['phrases'])
    prompt = f"""Write the YouTube Shorts title of this Roman Urdu video for a Pakistani audience.
NARRATION: {roman[:1500]}
"hook": a curious, honest Roman Urdu title, 25 to 50 characters{f', with the number {script["count"]}' if script['count'] >= 3 else ''}. No clickbait that the video does not deliver.
"search": the English phrase people would search for this topic, 1 to 3 words, e.g. "psychology facts".
"thumb": words for the picture, Roman Urdu capitals: "top" (at most 16 characters), "big" (at most 12, the strongest words), "bottom" (at most 16, may be empty).
"scene": the one that fits best of point, brain, fight, versus, globe, mountain, money, shop, checklist.
"summary": one or two Urdu (Urdu script) sentences for the description.
Return JSON only: {{"hook": "", "search": "", "thumb": {{"top": "", "big": "", "bottom": ""}}, "scene": "", "summary": ""}}"""

    def ok(raw, tries):
        g = json.loads(raw); hook, search = clean(str(g['hook'])), clean(str(g['search']))
        assert 12 <= len(hook) <= 70 and 0 < len(search) <= 32, 'bad title'
        th = {k: clean(str(g['thumb'].get(k) or '')).upper() for k in ('top', 'big', 'bottom')}
        assert 0 < len(th['big']) <= 16 and len(th['top']) <= 22 and len(th['bottom']) <= 22, 'bad thumbnail words'
        return hook, search, th, g.get('scene'), str(g.get('summary') or '')
    hook, search, thumb, scene, summary = ask(prompt, ok)
    full = f'{hook} | {search[0].upper() + search[1:]} in Urdu #Shorts'
    kw = json.loads((HERE.parent / 'keywords.json').read_text()); text = set(re.findall(r'[a-z]+', (roman + ' ' + hook + ' ' + search).lower())); tags = []
    hits = sorted(((sum(w in text for w in t['match']), t['tags']) for t in kw['topics'].values()), key=lambda x: -x[0])
    for t in [search.lower(), search.lower() + ' in urdu'] + [x for n, ts in hits[:2] if n for x in ts] + kw['always']:
        if t not in tags and sum(len(x) + 3 for x in tags) + len(t) < 440: tags.append(t)
    seed = int(script['id'][-6:], 16)
    return dict(title=full if len(full) <= 100 else f'{hook} #Shorts', tags=tags, description=(script['caption'] or summary)[:4800],
                thumb=dict(thumb, scene=scene or 'point', bg=('yellow', 'red', 'blue', 'green', 'purple', 'orange')[seed % 6]))


def plan(script):
    secs, out = script['sections'], []
    for k in range(0, len(secs), 3): out += words(secs[k:k + 3])
    for g, s in zip(out, secs):
        g['n'] = s['n']
        if s['n'] and s['n'] < len(COUNTING): u, r = COUNTING[s['n']]; g['phrases'].insert(0, (f'نمبر {u}۔', f'Number {r}.'))
    ends = bool(secs[-1].get('outro'))
    show = visuals(out[:-1] if ends else out, script['count'])
    if ends: show.append([dict(at=0, scene='outro_caption', args=dict(numbers=script['extra'] or ['']), label='')])
    for g, b in zip(out, show): g['beats'] = b
    info = listing(script, out)
    if show[0][0]['scene'] == 'boxes': show[0][0]['label'] = info['thumb']['big']
    return dict(look=int(script['id'][-4:], 16) % len(LOOKS), sections=[{k: g[k] for k in ('n', 'title', 'phrases', 'beats')} for g in out], **info)
