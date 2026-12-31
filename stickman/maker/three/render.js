#!/usr/bin/env node
// node render.js job.json sound.wav out.mp4            the whole video
// node render.js job.json --stills folder 1.5 4 9.2    single pictures, to look at
// job.json comes from ../film3d.py. Needs Chromium (playwright, or CHROME = path of a Chrome) and ffmpeg. No graphics card is needed.
const fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const { chromium } = (() => { for (const m of process.env.CHROME ? ['playwright-core', 'playwright'] : ['playwright', 'playwright-core']) try { return require(m); } catch {} throw new Error('playwright is missing: npm install in stickman/maker/three'); })();
const [jobFile, second, third, ...times] = process.argv.slice(2), FPS = 30, W = +(process.env.WIDTH || 1080), LIMIT = +(process.env.MINUTES_3D || 60);
(async () => {
  const job = JSON.parse(fs.readFileSync(jobFile)), bundle = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'stick-')), 'film.js');
  await require('./build.js')(path.join(__dirname, 'film.js'), bundle);
  const browser = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const font = fs.readFileSync(path.join(__dirname, 'baloo2-800.ttf')).toString('base64');
  const open = async () => {
    const p = await browser.newPage();
    await p.setContent('<canvas id=k width=1080 height=1920></canvas>'); await p.addScriptTag({ path: bundle });
    await p.evaluate(([w, f, j]) => init(w, k, f, j), [W, font, job]); return p;
  };
  const shot = (p, t) => p.evaluate(t => { frame(t); return k.toDataURL('image/jpeg', .94).slice(23); }, t).then(s => Buffer.from(s, 'base64'));
  if (second === '--stills') {
    const p = await open(); fs.mkdirSync(third, { recursive: true });
    for (const t of times) fs.writeFileSync(path.join(third, (+t).toFixed(2).padStart(6, '0') + '.jpg'), await shot(p, +t));
  } else {
    const total = Math.floor(job.end * FPS), n = Math.min(total, +(process.env.PAGES || Math.max(1, os.cpus().length >> 1))), pages = await Promise.all(Array.from({ length: n }, open)), CHUNK = 60, t0 = Date.now();
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', second, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
      '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', third], { stdio: ['pipe', 1, 2] });
    const closed = new Promise(r => ff.on('close', r)); ff.stdin.on('error', () => {}); ff.setMaxListeners(0);
    const done = new Map(); let next = 0, out = 0, said = 0;
    // each page takes blocks of frames, so it keeps the scene it has built
    await Promise.all(pages.map(async p => {
      while (next < total) {
        const a = next; next = Math.min(total, a + CHUNK);
        for (let i = a, e = next; i < e; i++) {
          done.set(i, await shot(p, i / FPS));
          if (out >= said + 300) {
            said = out; const all = (Date.now() - t0) / out * total / 60000; console.log(`3D: ${out} of ${total} frames, the whole video needs ${all.toFixed(1)} minutes`);
            if (all > LIMIT) throw new Error(`filming would take ${all.toFixed(0)} minutes, the limit is ${LIMIT}`); // known early, so no minutes are wasted
          }
          while (done.has(out)) { const b = done.get(out); done.delete(out++); if (!ff.stdin.write(b)) await new Promise(r => { ff.stdin.once('drain', r); ff.once('close', r); }); }
        }
      }
    }));
    ff.stdin.end(); if (await closed) throw new Error('ffmpeg could not write the video');
    console.log(`3D: ${total} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await browser.close();
})().catch(e => { console.error(String(e.stack || e).slice(0, 1500)); process.exit(1); });
