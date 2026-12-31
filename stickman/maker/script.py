"""Reads the scripts: from the Google Drive folder, or from a text file. A script has a spoken part and, after a line that says
کیپشن (caption), the text for the YouTube description. Points start with a number: 1۔ title, then the text under it."""
import hashlib, json, re, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
JUNK = re.compile(r'<[^>]+>|\*\*|__|`|\\(?=[#*_\-.])|[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]')
NUM = re.compile(r'^\s*[#(]*\s*(?:نمبر|point|number)?\s*(\d{1,2})\s*[۔.):\-–]+\s*(\S.*)$', re.I)
CAPTION_HEAD = re.compile(r'^\W*(?:کیپشن|کیپشنز|caption|description)\W*$', re.I)
SCRIPT_HEAD = re.compile(r'^\W*(?:(?:ویڈیو|video)\s*)?(?:اسکرپٹ|سکرپٹ|script)\W*$', re.I)
CAPTION_LINE = re.compile(r'کیپشن|caption', re.I)


class BadScript(Exception):
    """The script itself needs a change by its writer; the message says what."""


def no_emoji(s): return ''.join(c for c in s if unicodedata.category(c) not in ('So', 'Sk', 'Cs') and c != '\ufe0f').strip()


def lines_of(text): return [re.sub(r'^\s*#{1,6}\s+', '', JUNK.sub('', x)).strip().translate(DIGITS) for x in text.replace('\r', '').split('\n')]


def split_scripts(text):
    """One document can hold several scripts, each under its own "ویڈیو اسکرپٹ" heading."""
    parts, now = [], []
    for x in lines_of(text):
        if SCRIPT_HEAD.match(x):
            if any(re.search(r'\w', q) for q in now): parts.append(now)
            now = []
        else: now.append(x)
    return [p for p in parts + [now] if any(re.search(r'\w', q) for q in p)]


def parse(lines, name='script', key=''):
    cut = next((i for i, x in enumerate(lines) if CAPTION_HEAD.match(x)), len(lines))
    spoken = [x for x in lines[:cut] if re.search(r'\w', x) and not re.fullmatch(r'(#\S+\s*)+', x)]
    caption = re.sub(r'\n{3,}', '\n\n', '\n'.join(x for x in lines[cut + 1:] if not re.fullmatch(r'[-_*=]{3,}', x))).strip()
    sections, last = [], None
    for x in spoken:
        m = NUM.match(x)
        if m: last = dict(n=int(m[1]), title=no_emoji(m[2]).strip(' :۔'), text=''); sections.append(last)
        elif CAPTION_LINE.search(x) and sections and sections[-1]['n']: last = dict(n=None, title='', text=no_emoji(x), outro=True); sections.append(last)
        elif last is None or last.get('outro') or (not last['n']): last = dict(n=None, title='', text=no_emoji(x)); sections.append(last)
        else: last['text'] = (last['text'] + ' ' + no_emoji(x)).strip()
    # the opening is one section, however many lines it has
    lead = [s for s in sections if not s['n'] and not s.get('outro')] if any(s['n'] for s in sections) else []
    if len(lead) > 1 and lead == sections[:len(lead)]: sections = [dict(n=None, title='', text=' '.join(s['text'] for s in lead))] + sections[len(lead):]
    words = sum(len((s['title'] + ' ' + s['text']).split()) for s in sections)
    if words < 25: raise BadScript(f'"{name}": the spoken part is too short ({words} words).')
    if words > 420: raise BadScript(f'"{name}": the spoken part is too long for a Short ({words} words, at most 420).')
    points = [s['n'] for s in sections if s['n']]
    extra = [int(m[1]) for m in map(NUM.match, caption.split('\n')) if m]
    first = re.sub(r'\W+', '', sections[0]['text'] or sections[0]['title'])[:80]
    return dict(id='g-' + hashlib.sha1((key + first).encode()).hexdigest()[:12], name=name, sections=sections, caption=caption, count=max(points + extra, default=0), extra=[n for n in extra if n not in points])


# ---------------------------------------------------------------- Google
def google(url, token):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token}), timeout=60) as r: return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'Google {e.code}: ' + (json.loads(e.read() or b'{}').get('error') or {}).get('message', 'request failed')[:300]) from None


def sign_in(client_id, client_secret, refresh, secret='STICKMAN_YT_REFRESH_TOKEN'):
    body = urllib.parse.urlencode(dict(client_id=client_id, client_secret=client_secret, refresh_token=refresh, grant_type='refresh_token')).encode()
    try:
        with urllib.request.urlopen('https://oauth2.googleapis.com/token', body, timeout=60) as r: return json.load(r)['access_token']
    except urllib.error.HTTPError as e:
        raise RuntimeError('Google sign-in failed: ' + json.loads(e.read() or b'{}').get('error', str(e.code)) + f'. Make a new {secret}.') from None


def posted_tags(token):
    """The "sf-..." tags of everything on the channel, so nothing is made twice."""
    api = 'https://www.googleapis.com/youtube/v3/'; tags, page = set(), ''
    ch = json.loads(google(api + 'channels?part=contentDetails&mine=true', token))['items'][0]
    while True:
        try: d = json.loads(google(api + 'playlistItems?part=contentDetails&maxResults=50&playlistId=' + ch['contentDetails']['relatedPlaylists']['uploads'] + (f'&pageToken={page}' if page else ''), token))
        except RuntimeError as e:
            if str(e).startswith('Google 404'): return tags  # a new channel has no uploads list yet
            raise
        ids = ','.join(i['contentDetails']['videoId'] for i in d['items'])
        if ids:
            for v in json.loads(google(api + f'videos?part=snippet&id={ids}', token))['items']: tags |= {x for x in v['snippet'].get('tags', []) if x.startswith('sf-')}
        page = d.get('nextPageToken')
        if not page: return tags


def from_drive(folder, token, rest_minutes=15):
    """All scripts in the folder, oldest file first. Returns (scripts, problems)."""
    api, files, page = 'https://www.googleapis.com/drive/v3/files', [], ''
    while True:
        q = dict(q=f"'{folder}' in parents and trashed = false", orderBy='createdTime', pageSize=200, fields='nextPageToken,files(id,name,mimeType,modifiedTime)', **({'pageToken': page} if page else {}))
        d = json.loads(google(api + '?' + urllib.parse.urlencode(q), token)); files += d['files']; page = d.get('nextPageToken')
        if not page: break
    scripts, problems = [], []
    for f in files:
        if f['mimeType'] == 'application/vnd.google-apps.folder' or re.match(r'\W*(namoona|yahan)', f['name'], re.I): continue
        if datetime.fromisoformat(f['modifiedTime'].replace('Z', '+00:00')) > datetime.now(timezone.utc) - timedelta(minutes=rest_minutes):
            print(f'"{f["name"]}" was changed just now; it waits for the next run.'); continue
        if f['mimeType'] == 'application/vnd.google-apps.document': raw = google(f'{api}/{f["id"]}/export?mimeType=text/plain', token)
        elif f['mimeType'].startswith('text/'): raw = google(f'{api}/{f["id"]}?alt=media', token)
        else: problems.append(f'"{f["name"]}" is not a Google Doc or a text file.'); continue
        for part in split_scripts(raw.decode('utf-8-sig', 'replace')):
            try: scripts.append(parse(part, f['name'], f['id']))
            except BadScript as e: problems.append(str(e))
    return scripts, problems
