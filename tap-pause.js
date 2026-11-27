// Press and hold a video to pause it, let go and it plays again (like Instagram stories). Works for every video on the
// site: the carousel slides on the home page and the figures and covers on the case pages.
// The whole box around the video is the target (the slide, the figure plate, the cover), so a paired loop (two phones on
// one slide) pauses and resumes together. A quick tap does nothing, and neither does a drag or swipe: the pause starts
// after a short hold and is released the moment the pointer moves away, lifts or is cancelled (e.g. the page starts scrolling).
// While held, main.js and case.js see `v._tapPaused` and don't restart the video (scroll observers, autoplay retries).
(() => {
  const BOX = '.slide, .fig__media, .hero';
  const HOLD = 120;        // ms before a press counts as a hold
  const SLOP = 6;          // px of movement that turns a press into a drag / swipe
  const style = document.createElement('style');
  style.textContent = BOX.split(', ').map((s) => s + ' video').join(',') + '{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}';
  document.head.appendChild(style);

  let timer = 0, box = null, sx = 0, sy = 0;
  let flagged = [], held = [];       // flagged: every video of the held box; held: the ones that were playing and got paused

  const release = () => {
    clearTimeout(timer); timer = 0; box = null;
    flagged.forEach((v) => { v._tapPaused = false; });
    const resume = held; flagged = []; held = [];
    resume.forEach((v) => { const p = v.play(); if (p && p.catch) p.catch(() => {}); });
  };

  addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    release();
    const b = e.target && e.target.closest ? e.target.closest(BOX) : null;
    if (!b || e.target.closest('a, button, input, select, textarea, label, summary')) return;
    const vids = [...b.querySelectorAll('video')];
    if (!vids.length) return;
    box = b; sx = e.clientX; sy = e.clientY;
    timer = setTimeout(() => {
      timer = 0;
      const playing = vids.filter((v) => !v.paused && !v.ended);
      if (!playing.length) return;
      flagged = vids; held = playing;
      vids.forEach((v) => { v._tapPaused = true; });         // the whole box is held, so nothing restarts a sibling
      playing.forEach((v) => v.pause());
    }, HOLD);
  }, true);

  addEventListener('pointermove', (e) => {
    if (box && Math.hypot(e.clientX - sx, e.clientY - sy) > SLOP) release();     // a drag or swipe, not a hold
  }, { passive: true });

  ['pointerup', 'pointercancel', 'dragstart'].forEach((t) => addEventListener(t, release, true));
  addEventListener('blur', release);
  document.addEventListener('visibilitychange', () => { if (document.hidden) release(); });
  addEventListener('contextmenu', (e) => { if (held.length && e.target.closest && e.target.closest(BOX)) e.preventDefault(); });   // long-press menu on touch
})();
