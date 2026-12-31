# stickman-3d
Makes smooth 3D stickman Shorts (1080x1920, 30 fps) from a written script, free of charge and without a graphics card.

- `stickman/maker/write.py`: a free AI model picks a ready-made scene for every sentence.
- `stickman/maker/voice.py`, `sound.py`: Urdu voice (edge-tts), music and sound effects.
- `stickman/maker/three/`: 35 scenes and 97 pictures in [three.js](https://threejs.org), filmed in headless Chromium.
- `stickman/maker/film.py`: the flat 2D look, used by itself when 3D fails.
- `scripts/stickman-thumb.js`, `stickman-post.js`: thumbnail, and the upload to YouTube.

## Set up
Secrets: `STICKMAN_YT_CLIENT_ID`, `STICKMAN_YT_CLIENT_SECRET`, `STICKMAN_YT_REFRESH_TOKEN` (sign in as the channel; allowed: `youtube.upload`, `youtube.readonly`), `STICKMAN_DRIVE_REFRESH_TOKEN` (same client, but sign in as the Google account that owns the script folder; allowed: only `drive.readonly`) and `GROQ_API_KEY`.
Without `STICKMAN_DRIVE_REFRESH_TOKEN` the YouTube token is used for Drive too.
Variables: `DRIVE_FOLDER` (id of the Google Drive folder with one Google Doc per script), `DAILY_ON` = `1` to switch the daily run on.
Then Actions > **Stickman YouTube** > Run workflow: `check` only looks, `sample` makes a test video without posting (needs only `GROQ_API_KEY`).

The **Test** workflow films a 5 second clip without any key.

GitHub switches scheduled runs off in a public repository after 60 days without a commit. If that happens: Actions > Stickman YouTube > Enable workflow.

Font: Baloo 2 (OFL). Scene ideas in 2D: stickman-video-director (MIT). Licences are next to the files.
