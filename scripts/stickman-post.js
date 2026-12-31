#!/usr/bin/env node
// Post the stickman videos listed in stickman/videos.json to the StickmanAdvisor YouTube channel.
// Used by .github/workflows/stickman-youtube.yml.
// The channel itself is the record of what is posted (each upload carries a "sf-<id>" tag), so reruns do not double post.
// Env: YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN, DIR (folder with the mp4 files),
//      THUMBS (folder with the thumbnails, <id>.png, default stickman/thumbs),
//      MODE=check (default: only show the channel and what is left) | post | thumbs (put the thumbnails on again, nothing posted),
//      LIST (the video list, default stickman/videos.json),
//      VIDEO=next (default) | all | <id from the list>, COUNT (how many videos "next" posts, default 1), YT_PRIVACY=public (default) | unlisted | private,
//      SLOTS="14:00,23:00" (UTC): upload now, and let YouTube make each video public at the next time that has no video yet.
//      The channel shows which times are taken. DAYS=1: only today's times (a missed one means public at once); more days: only future times.
//      PUBLISH_AT="<ISO time>,<ISO time>": exactly these times instead of SLOTS.
//      SCHEDULED=1: do nothing, without an error, while the channel is not connected.
//      Writes posted=N and free=<times still without a video> to GITHUB_OUTPUT.
const fs = require('node:fs');
const path = require('node:path');

const PRIVACY = ['public', 'unlisted', 'private'];
const marker = v => `sf-${v.id}`;

function choose(videos, posted, want, count = 1) {
  const left = videos.filter(v => !posted.has(v.id));
  if (want === 'next') return left.slice(0, count);
  if (want === 'all') return left;
  const one = videos.find(v => v.id === want);
  if (!one) throw new Error(`No video "${want}". Use next, all or one of: ${videos.map(v => v.id).join(', ')}`);
  return posted.has(one.id) ? [] : [one];
}

// GitHub can start a scheduled run hours late, so YouTube does the exact timing. A time that has (almost) passed means: public at once.
function publishTime(iso, now = new Date()) {
  if (!iso) return null;
  const at = new Date(iso);
  if (Number.isNaN(at.getTime())) throw new Error(`"${iso}" is not a time`);
  return at - now > 5 * 60_000 ? at.toISOString() : null;
}

// The posting times (ISO) without a video. uses: when the stickman videos on the channel went or will go public.
function freeSlots(slots, uses, days, now = new Date()) {
  const midnight = Date.parse(`${now.toISOString().slice(0, 10)}T00:00:00Z`);
  const all = [];
  for (let d = -1; d <= days; d++) {
    for (const x of slots) {
      const m = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(x);
      if (!m) throw new Error('SLOTS must look like 14:00,23:00');
      all.push(midnight + d * 86_400_000 + (m[1] * 60 + +m[2]) * 60_000);
    }
  }
  all.sort((x, y) => x - y);
  // a video belongs to the last time before it, because a late run posts late
  const taken = new Set(uses.map(u => all.filter(t => t <= Date.parse(u) + 5 * 60_000).pop()));
  const end = midnight + days * 86_400_000;
  return all.filter(t => t >= midnight && t < end && !taken.has(t) && (days === 1 || t - now > 15 * 60_000)).map(t => new Date(t).toISOString());
}

async function getToken(env) {
  const r = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    body: new URLSearchParams({ client_id: env.YT_CLIENT_ID, client_secret: env.YT_CLIENT_SECRET, refresh_token: env.YT_REFRESH_TOKEN, grant_type: 'refresh_token' }),
  });
  const d = await r.json().catch(() => ({}));
  if (!d.access_token) throw new Error(`YouTube sign-in failed: ${d.error_description || d.error || r.status}. Make a new STICKMAN_YT_REFRESH_TOKEN.`);
  return d.access_token;
}

async function call(url, token, opts = {}) {
  const r = await fetch(url.startsWith('https://') ? url : `https://www.googleapis.com/${url}`, { ...opts, headers: { Authorization: `Bearer ${token}`, ...opts.headers } });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`YouTube ${r.status}: ${d.error?.message || 'request failed'}`);
  return { data: d, headers: r.headers };
}

// The sign-in must belong to the stickman channel: one Google account can own several channels.
async function openChannel(token, list) {
  const { data } = await call('youtube/v3/channels?part=snippet,contentDetails&mine=true', token);
  const ch = data.items?.[0];
  if (ch?.id !== list.channelId) {
    throw new Error(`This sign-in is for "${ch?.snippet?.title || 'no channel'}", not ${list.channel}. Nothing was posted. Make the refresh token again and pick ${list.channel}.`);
  }
  return { title: ch.snippet.title, uploads: ch.contentDetails.relatedPlaylists.uploads };
}

async function postedIds(token, uploads, videos) {
  const posted = new Map(), uses = [];
  let page = '';
  do {
    let data;
    try {
      ({ data } = await call(`youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=${uploads}${page && `&pageToken=${page}`}`, token));
    } catch (e) {
      if (/^YouTube 404/.test(e.message)) return { posted, uses }; // a channel with no uploads yet has no uploads list
      throw e;
    }
    const ids = (data.items || []).map(i => i.contentDetails.videoId);
    if (ids.length) {
      const { data: details } = await call(`youtube/v3/videos?part=snippet,status&id=${ids.join(',')}`, token);
      for (const y of details.items || []) {
        const v = videos.find(x => (y.snippet.tags || []).includes(marker(x)) || y.snippet.title === x.title);
        const at = y.status?.publishAt || (y.status?.privacyStatus === 'private' ? null : y.snippet.publishedAt);
        if (v) posted.set(v.id, { videoId: y.id, at, privacy: y.status?.privacyStatus });
        if (at && (v || (y.snippet.tags || []).some(t => t.startsWith('sf-')))) uses.push(at);
      }
    }
    page = data.nextPageToken || '';
  } while (page);
  return { posted, uses };
}

async function upload(token, v, bytes, privacyStatus, publishAt) {
  const meta = {
    snippet: { title: v.title, description: v.description, tags: [...v.tags, marker(v)], categoryId: '27', defaultLanguage: 'ur', defaultAudioLanguage: 'ur' },
    status: { ...(publishAt ? { privacyStatus: 'private', publishAt } : { privacyStatus }), selfDeclaredMadeForKids: false },
  };
  const { headers } = await call('upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', token, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': String(bytes.length) },
    body: JSON.stringify(meta),
  });
  const { data } = await call(headers.get('location'), token, { method: 'PUT', headers: { 'Content-Type': 'video/mp4' }, body: bytes });
  return { videoId: data.id, url: `https://www.youtube.com/shorts/${data.id}`, privacy: data.status?.privacyStatus, publishAt: data.status?.publishAt };
}

const wait = ms => new Promise(done => setTimeout(done, ms));

// Put the video's own thumbnail (from scripts/stickman-thumb.js) on it. For a Short, YouTube only takes one after it has
// finished processing the video. The video is already up by now, so a thumbnail problem is a warning, never a failure.
async function addThumbnail(token, v, videoId, dir, { every = 15_000, tries = 40 } = {}) {
  const file = ['png', 'jpg'].map(x => path.join(dir, `${v.id}.${x}`)).find(f => fs.existsSync(f));
  if (!file) { console.log(`No thumbnail for ${v.id} in ${dir}; YouTube picks a frame.`); return false; }
  let problem = 'YouTube was still processing the video';
  for (let i = 0; i < tries; i++) {
    if (i) await wait(every);
    try {
      const { data } = await call(`youtube/v3/videos?part=processingDetails&id=${videoId}`, token);
      const state = data.items?.[0]?.processingDetails?.processingStatus;
      if (state === 'failed' || state === 'terminated') { problem = `YouTube could not process the video (${state})`; break; }
      if (state !== 'succeeded') continue;
      await call(`upload/youtube/v3/thumbnails/set?uploadType=media&videoId=${videoId}`, token, {
        method: 'POST', headers: { 'Content-Type': file.endsWith('png') ? 'image/png' : 'image/jpeg' }, body: fs.readFileSync(file),
      });
      console.log(`Thumbnail set for ${v.id}`);
      return true;
    } catch (e) {
      problem = e.message;
      if (/^YouTube 4(?!04|08|09|29)/.test(problem)) break; // asking again will not help
    }
  }
  console.log(`::warning::${v.id} is posted, but without its own thumbnail: ${problem}. Add ${path.basename(file)} by hand in YouTube Studio.`);
  return false;
}

async function main(rawEnv, list) {
  const env = { ...rawEnv };
  // Secrets are pasted by hand: ignore spaces, line breaks, quotes and commas around them.
  for (const k of ['YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN']) env[k] = (env[k] || '').replace(/^[\s"',]+|[\s"',]+$/g, '');
  const { videos } = list;
  const privacy = env.YT_PRIVACY || 'public';
  if (!PRIVACY.includes(privacy)) throw new Error(`YT_PRIVACY must be one of: ${PRIVACY.join(', ')}`);
  const missing = ['YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN'].filter(k => !env[k]);
  if (missing.length && env.SCHEDULED === '1') { console.log(`::warning::Channel not connected yet (missing ${missing.join(', ')}). Skipped.`); return []; }
  if (missing.length) throw new Error(`Not connected yet. Missing: ${missing.join(', ')} (see README.md)`);

  const token = await getToken(env);
  const ch = await openChannel(token, list);
  const { posted, uses } = await postedIds(token, ch.uploads, videos);
  console.log(`Connected to: ${ch.title} (${list.channel})`);
  for (const v of videos) {
    const p = posted.get(v.id);
    console.log(p ? `${p.privacy === 'private' ? 'scheduled' : 'posted'}  ${p.at || 'no time'}  https://www.youtube.com/shorts/${p.videoId}  ${v.id}` : `waiting  ${v.id}: ${v.title}`);
  }
  if (env.MODE === 'thumbs') {
    let failed = 0;
    for (const v of videos.filter(x => posted.has(x.id))) if (!await addThumbnail(token, v, posted.get(v.id).videoId, env.THUMBS || 'stickman/thumbs')) failed++;
    if (failed) throw new Error(`${failed} thumbnails were not set (see above)`);
    return [];
  }
  const times_ = x => (x || '').split(',').map(t => t.trim()).filter(Boolean);
  const slots = times_(env.SLOTS), fixed = times_(env.PUBLISH_AT);
  const timed = privacy === 'public' && (slots.length || fixed.length);
  const times = !timed ? [] : fixed.length ? fixed : freeSlots(slots, uses, Number(env.DAYS) || 1);
  times.forEach(x => publishTime(x)); // a wrong time must stop the run before the first upload
  const report = n => env.GITHUB_OUTPUT && fs.appendFileSync(env.GITHUB_OUTPUT, `posted=${n}\nfree=${times.slice(n).join(',')}\n`);
  report(0);
  if (timed) console.log(`Times without a video: ${times.slice(0, 20).join(', ') || 'none'}`);

  const wanted = choose(videos, posted, env.VIDEO || 'next', timed ? times.length : Number(env.COUNT) || 1);
  const todo = timed ? wanted.slice(0, times.length) : wanted; // never two videos at one time
  if (!todo.length) { console.log('Nothing to post.'); return []; }
  if (env.MODE !== 'post') { console.log(`CHECK ONLY, nothing posted. Would post: ${todo.map(v => v.id).join(', ')}`); return []; }

  const files = todo.map(v => fs.readFileSync(path.join(env.DIR || '.', v.file))); // all files must exist before the first upload
  const done = [];
  for (const [i, v] of todo.entries()) {
    const publishAt = timed ? publishTime(times[i]) : null;
    const r = await upload(token, v, files[i], privacy, publishAt);
    console.log(`Posted ${v.id}: ${r.url} (${publishAt ? `goes public at ${r.publishAt || publishAt}` : r.privacy})`);
    done.push({ id: v.id, ...r });
    report(done.length); // also right when a later upload fails
  }
  // after all uploads, so YouTube processes the videos at the same time
  for (const r of done) await addThumbnail(token, todo.find(v => v.id === r.id), r.videoId, env.THUMBS || 'stickman/thumbs');
  return done;
}

module.exports = { main, choose, publishTime, freeSlots, addThumbnail };

if (require.main === module) {
  main(process.env, JSON.parse(fs.readFileSync(process.env.LIST || path.join(__dirname, '../stickman/videos.json'), 'utf8'))).catch(e => { console.error(e.message || e); process.exit(1); });
}
