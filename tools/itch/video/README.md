# Trailer and clip capture

Frame-by-frame capture, so videos are smooth even in the slow software renderer.

1. Build the itch folder (`tools/itch/build_itch.py`), copy it to a local server as `/html/cap/`, set `DEV=true`, and add the `window.__rf` hook plus `window.__camHook` before `renderMain()` in `gameFrame` (see the Dec 11 HANDOFF notes).
2. `vt.js` is injected first: it freezes `performance.now`, `Date.now` and `requestAnimationFrame` so `__step(ms)` advances exactly one frame.
3. `node cap.js <shots.js> <outdir> <w> <h> <dsf>` renders each shot (setup, optional free camera via `cam`, timed events via `at`). About 1 frame per second at 1080x1920.
   - `shots_v.js` / `shots_v2.js` / `shots_s.js`: vertical clips. `shots_t.js` / `shots_t2.js`: trailer.
4. `node aud.js <island> <seconds> out.webm` records the game's music in real time. It stops the render loop first, otherwise the music scheduler starves.
5. `compose.sh` (vertical clips) and `trailer.sh` add captions (Pixelify with GSUB removed, the fi ligature is broken in the subset), music and the end card, and encode with ffmpeg.
