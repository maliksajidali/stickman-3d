#!/usr/bin/env node
// Draw the 9:16 thumbnail of a stickman video: node scripts/stickman-thumb.js <id ...> | all
// It reads stickman/videos.json and writes stickman/thumbs/<id>.png (2160x3840, the size YouTube recommends for Shorts).
// LIST=<another list file> and THUMBS=<another output folder> are for videos that are not in stickman/videos.json.
// No packages and no paid service: it only needs Chrome (already on GitHub's runners; CHROME_PATH picks another one).
//
// Optional "thumb" on a video: { "top": "7 TRICKS", "big": "SAB BECHO", "bottom": "", "bg": "yellow", "scene": "money" }
//   Two or three very short lines, Roman letters only. Without "thumb" the lines come from the title.
//   bg: see COLORS. scene: see SCENES ("point" is the general one).
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..', 'stickman');
const INK = '#141414';
const COLORS = { yellow: ['#FFD21F', '#FFC000'], red: ['#F0342B', '#D9211A'], blue: ['#1E9BF0', '#0B84DB'], green: ['#19B35A', '#0C9C49'], purple: ['#7B3FE4', '#6A2BD6'], orange: ['#FF8A1E', '#F57600'] };

const p = (d, w = 26, stroke = INK, fill = 'none') => `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const c = (x, y, r, fill = '#fff', w = 24) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${INK}" stroke-width="${w}"/>`;
const dot = (x, y, r, fill = INK) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
const box = (x, y, w, h, fill, rx = 14, sw = 20) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${INK}" stroke-width="${sw}"/>`;
const say = (x, y, size, text, fill = '#fff', sw = size / 6) => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" text-anchor="middle">${text}</text>`;
const at = (x, y, art, s = 1, rot = 0) => `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})">${art}</g>`;

const FACES = {
  shock: dot(-48, -22, 21) + dot(48, -22, 21) + p('M-78 -78L-28 -92M78 -78L28 -92', 15) + `<ellipse cx="0" cy="62" rx="34" ry="46" fill="#B3121D" stroke="${INK}" stroke-width="14"/>`,
  smile: dot(-46, -18, 19) + dot(46, -18, 19) + p('M-70 34Q0 128 70 34Z', 14, INK, '#fff'),
  angry: dot(-46, -8, 19) + dot(46, -8, 19) + p('M-86 -66L-22 -34M86 -66L22 -34', 20) + p('M-52 74Q0 30 52 74', 16),
  sad: dot(-46, -14, 19) + dot(46, -14, 19) + p('M-82 -52L-28 -72M82 -52L28 -72', 15) + p('M-46 78Q0 34 46 78', 16) + `<path d="M-62 20q-26 42 0 50q26 -8 0 -50" fill="#4CB8FF" stroke="${INK}" stroke-width="8"/>`,
  cool: `<path d="M-104 -46H104L92 14Q56 40 16 6L0 -12L-16 6Q-56 40 -92 14Z" fill="${INK}"/>` + p('M-70 -30L-48 -6', 10, '#fff') + p('M-40 66Q20 94 58 50', 16),
  smart: c(-52, -14, 40, '#fff', 13) + c(52, -14, 40, '#fff', 13) + p('M-12 -14H12', 13) + dot(-46, -12, 14) + dot(46, -12, 14) + p('M-38 68Q0 92 38 68', 15),
};
// Feet are at 0,0 and the head is centred 640 above them. Arms: [elbow x, y, hand x, y] from the shoulders (0,-440).
const HANDS = { up: [150, -60, 190, -240], out: [130, 40, 270, -20], hip: [130, 90, 30, 190], down: [70, 130, 110, 250], head: [170, -40, 120, -190] };
const man = ({ face = 'shock', l = 'down', r = 'out', shirt = '', hat = '' } = {}) => {
  const arm = (h, d) => { const [a, b, x, y] = HANDS[h]; return p(`M0 -440L${d * a} ${-440 + b}L${d * x} ${-440 + y}`, 30) + dot(d * x, -440 + y, 24); };
  return p('M0 -250L-90 0M0 -250L90 0', 30) + p('M0 -500V-250', 30) + shirt + arm(l, -1) + arm(r, 1) + `<g transform="translate(0 -640)">${c(0, 0, 142)}${FACES[face]}${hat}</g>`;
};
const CAPE = p('M-30 -480L-190 -150L-60 -190L0 -130L60 -190L190 -150L30 -480Z', 18, INK, '#E5261F');
const TIE = p('M-24 -478H24L12 -440L34 -330L0 -290L-34 -330L-12 -440Z', 12, INK, '#1E6FE0');

const coin = (x, y, r = 62) => c(x, y, r, '#FFC61A', 14) + say(x, y + r * 0.42, r * 0.95, 'Rs', '#fff', 10);
const stack = (x, n) => Array.from({ length: n }, (_, i) => `<ellipse cx="${x}" cy="${-30 - i * 44}" rx="92" ry="34" fill="#FFC61A" stroke="${INK}" stroke-width="14"/>`).join('');
const bag = p('M-60 -330Q-210 -180 -190 -70Q-180 0 0 0Q180 0 190 -70Q210 -180 60 -330Z', 22, INK, '#2FBF6B') + p('M-84 -400L-60 -330H60L84 -400Q40 -370 0 -400Q-40 -370 -84 -400Z', 20, INK, '#2FBF6B') + say(0, -100, 150, 'Rs', '#FFE14A');
const cross = (r, w = 60) => p(`M${-r} ${-r}L${r} ${r}M${r} ${-r}L${-r} ${r}`, w + 28) + p(`M${-r} ${-r}L${r} ${r}M${r} ${-r}L${-r} ${r}`, w, '#F0231B');
const trophy = p('M-90 -260H90V-190Q90 -90 0 -80Q-90 -90 -90 -190ZM-90 -240Q-170 -250 -150 -180Q-135 -140 -80 -140M90 -240Q170 -250 150 -180Q135 -140 80 -140', 18, INK, '#FFC61A') + p('M0 -80V-30', 26) + box(-70, -34, 140, 34, '#8A5A2B', 6, 14);
const brain = p('M-20 -300C-120 -360 -240 -300 -240 -200C-330 -160 -320 -20 -230 0C-210 90 -80 110 -10 60C60 110 210 100 235 0C330 -30 330 -160 245 -200C250 -300 110 -360 -20 -300Z', 26, INK, '#FF9DB1')
  + p('M-10 -290C10 -250 -20 -230 -6 -190M-190 -190C-150 -230 -110 -200 -120 -160M190 -190C150 -230 110 -210 116 -160M-250 -60C-220 -90 -190 -80 -180 -50M250 -60C220 -90 190 -80 180 -50', 14, '#C63D5F');

// Every scene is drawn on 1080 wide, ground at y=0, up to about 950 high.
const SCENES = {
  point: () => at(400, 0, man({ face: 'shock', l: 'head', r: 'up' }), 1.12) + at(840, -330, say(0, 0, 520, '?', '#fff', 60), 1, 10),
  clock: () => at(300, 0, man({ face: 'smile', l: 'hip', r: 'out' }), 1.08)
    + at(790, -300, p('M-120 190L-160 270M120 190L160 270', 30) + c(-140, -190, 74, '#F0342B', 22) + c(140, -190, 74, '#F0342B', 22) + c(0, 0, 220, '#fff', 30) + `<g transform="scale(1.35)">${FACES.shock}</g>`)
    + at(820, -640, box(-190, -90, 380, 150, '#19B35A', 18) + say(0, 26, 120, 'SOLD!', '#fff', 16), 1, -8),
  brain: () => at(540, -560, brain + `<g transform="translate(0 -60) scale(1.25)">${FACES.cool}</g>`, 1.25)
    + p('M430 -430V-60L370 -30M650 -430V-60L710 -30', 30) + p('M200 -640L90 -760M880 -640L990 -760', 30) + say(130, -170, 230, '?', '#FFE14A', 34) + say(950, -170, 230, '?', '#FFE14A', 34),
  calendar: () => at(310, 0, man({ face: 'shock', l: 'head', r: 'out' }), 1.12)
    + at(790, -200, box(-220, -430, 440, 480, '#fff', 24, 26) + box(-220, -430, 440, 120, '#F0342B', 24, 26) + say(0, -345, 84, 'UMAR', '#fff', 12) + say(0, -50, 290, '25', INK, 0), 1, 5),
  fight: () => at(210, 0, man({ face: 'angry', l: 'hip', r: 'out' }) + c(250, -465, 78, '#F0342B', 20), 1.05) + at(870, 0, `<g transform="scale(-1 1)">${man({ face: 'angry', l: 'hip', r: 'out' })}${c(250, -465, 78, '#1E9BF0', 20)}</g>`, 1.05) + at(540, -760, cross(125, 62)),
  versus: () => at(265, 0, man({ face: 'cool', l: 'hip', r: 'hip', shirt: CAPE }), 1.05) + at(770, 0, man({ face: 'smart', l: 'down', r: 'up' }) + at(200, -720, p('M-80 -60L0 -40L80 -60V60L0 80L-80 60Z', 16, INK, '#fff') + p('M0 -40V80', 12)), 1.05) + say(525, -330, 230, 'VS', '#FFE14A', 34),
  globe: () => at(280, 0, man({ face: 'smile', l: 'up', r: 'out' }), 1.1)
    + at(780, -330, c(0, 0, 240, '#3FA9F5', 28) + p('M-150 -90Q-90 -190 10 -170Q30 -100 -50 -70Q-60 -10 -130 -20ZM40 20Q130 -40 180 20Q160 130 80 150Q30 100 40 20Z', 12, INK, '#3CC46B')) + coin(560, -690) + coin(760, -720, 74) + coin(965, -660),
  mountain: () => p('M150 -10L560 -560L640 -480L700 -540L1040 -10Z', 28, INK, '#BFE6FF') + p('M430 -386L560 -560L640 -480L700 -540L800 -384L700 -420L620 -350L540 -420Z', 18, INK, '#fff') + at(560, -540, man({ face: 'smile', l: 'hip', r: 'up' }), 0.55) + at(690, -870, trophy, 0.7) + at(230, 0, man({ face: 'sad', l: 'head', r: 'head' }), 0.62),
  money: () => at(290, 0, man({ face: 'smile', l: 'up', r: 'out' }), 1.12) + at(800, 0, bag, 1.25) + stack(560, 3) + coin(640, -700) + coin(820, -760, 74) + coin(985, -650),
  shop: () => at(270, 0, man({ face: 'sad', l: 'head', r: 'head' }), 1.1)
    + at(770, 0, box(-230, -400, 460, 400, '#fff', 8, 26) + box(-170, -230, 150, 130, '#BFE6FF', 6, 16) + box(40, -260, 140, 260, '#8A5A2B', 6, 16)
      + [0, 1, 2, 3].map(i => p(`M${-260 + i * 130} -520H${-130 + i * 130}V-390A65 50 0 0 1 ${-260 + i * 130} -390Z`, 18, INK, i % 2 ? '#fff' : '#F0342B')).join('') + p('M20 -390L-40 -290L40 -210L-20 -90L20 0', 22)) + at(800, -640, cross(95, 48)),
  checklist: () => at(290, 0, man({ face: 'smile', l: 'hip', r: 'out', shirt: TIE }), 1.12)
    + at(795, -30, box(-225, -640, 450, 640, '#fff', 24, 26) + box(-90, -690, 180, 90, '#8A8F98', 18, 20) + [0, 1, 2].map(i => box(-165, -520 + i * 165, 110, 110, '#CFF5DC', 14, 14) + p(`M-145 ${-468 + i * 165}L-112 ${-432 + i * 165}L-40 ${-530 + i * 165}`, 28, '#0C9C49') + p(`M10 ${-465 + i * 165}H160`, 22, '#B8BDC6')).join(''), 1, 4),
};

const clean = s => String(s || '').toUpperCase().replace(/&/g, '&amp;').replace(/</g, '&lt;').trim();

// Title "Yeh 10 laraiyan kabhi mat larna #Shorts" -> lines, when nobody wrote a "thumb".
function linesFrom(title) {
  const words = title.replace(/#\S+/g, '').replace(/\|.*$/, '').trim().split(/\s+/);
  const n = words.findIndex(w => /^\d+$/.test(w));
  if (n < 0) return { top: words.slice(0, 2).join(' '), big: words.slice(2, 4).join(' '), bottom: words.slice(4, 7).join(' ') };
  return { top: words.slice(Math.max(0, n - 2), n).join(' '), big: words.slice(n, n + 2).join(' '), bottom: words.slice(n + 2, n + 5).join(' ') };
}

// The channel page on a computer cuts thumbnails to 2:3, so keep everything between y=150 and y=1770.
function page(v, i = 0) {
  const names = Object.keys(COLORS);
  const t = { ...(v.thumb || linesFrom(v.title)) };
  const [light, dark] = COLORS[t.bg] || COLORS[names[i % names.length]];
  const scene = SCENES[t.scene] || SCENES.point;
  const rays = Array.from({ length: 12 }, (_, k) => `<path d="M540 1250L${540 + 2600 * Math.cos(k * Math.PI / 6)} ${1250 + 2600 * Math.sin(k * Math.PI / 6)}L${540 + 2600 * Math.cos((k + 0.5) * Math.PI / 6)} ${1250 + 2600 * Math.sin((k + 0.5) * Math.PI / 6)}Z" fill="${dark}"/>`).join('');
  const font = fs.readFileSync(path.join(ROOT, 'fonts', 'luckiest-guy.woff2')).toString('base64');
  const lines = [[t.top, '#fff', 175], [t.big, t.bg === 'yellow' ? '#FF3B2F' : '#FFE14A', 290], [t.bottom, '#fff', 175]].filter(l => l[0]);
  return `<!doctype html><meta charset="utf-8"><style>@font-face{font-family:T;src:url(data:font/woff2;base64,${font})}*{margin:0}svg{display:block}text{font-family:T;paint-order:stroke;stroke-linejoin:round}</style>
<svg width="1080" height="1920" viewBox="0 0 1080 1920"><rect width="1080" height="1920" fill="${light}"/>${rays}
<g transform="translate(0 1715)"><ellipse cx="540" cy="6" rx="500" ry="42" fill="#000" opacity=".18"/>${scene()}</g>
<g id="t">${lines.map(l => `<text x="540" data-max="${l[2]}" font-size="100" fill="${l[1]}" stroke="${INK}" text-anchor="middle">${clean(l[0])}</text>`).join('')}</g></svg>
<script>document.fonts.load('100px T').then(()=>{let y=205;for(const e of document.querySelectorAll('#t text')){
const s=Math.min(+e.dataset.max,960/e.getComputedTextLength()*100);e.setAttribute('font-size',s);e.setAttribute('stroke-width',s*.17);y+=s*.74;e.setAttribute('y',y);y+=s*.17+20}})</script>`;
}

function chrome() {
  const found = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/opt/pw-browsers/chromium', 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'].find(f => f && fs.existsSync(f));
  if (!found) throw new Error('Chrome not found. Set CHROME_PATH.');
  return found;
}

function draw(v, i) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'thumb-'));
  const out = path.resolve(process.env.THUMBS || path.join(ROOT, 'thumbs'), `${v.id}.png`);
  try {
    const html = path.join(dir, 'thumb.html');
    fs.writeFileSync(html, page(v, i));
    fs.mkdirSync(path.dirname(out), { recursive: true });
    execFileSync(chrome(), ['--headless', '--no-sandbox', '--hide-scrollbars', '--force-device-scale-factor=2', '--window-size=1080,1920', '--virtual-time-budget=3000', `--user-data-dir=${dir}`, `--screenshot=${out}`, `file://${html}`], { stdio: 'ignore', timeout: 60_000 });
  } finally {
    fs.rmSync(dir, { recursive: true, force: true, maxRetries: 3 });
  }
  return out;
}

module.exports = { draw, linesFrom, COLORS, SCENES };

if (require.main === module) {
  const { videos } = JSON.parse(fs.readFileSync(process.env.LIST || path.join(ROOT, 'videos.json'), 'utf8'));
  const want = process.argv.slice(2);
  const pick = want[0] === 'all' ? videos : videos.filter(v => want.includes(v.id));
  if (!pick.length) { console.error(`Which video? all or: ${videos.map(v => v.id).join(', ')}`); process.exit(1); }
  for (const v of pick) console.log(draw(v, videos.indexOf(v)));
}
