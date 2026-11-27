// Tap / click a video to pause it, tap again to resume (like Instagram stories). Works for every video on the site:
// the carousel slides on the home page and the figures and covers on the case pages.
// The whole box around the video is the target (the slide, the figure plate, the cover), so a paired loop (two phones
// on one slide) pauses and resumes together. A small play mark stays on a paused box so it never looks like a broken video.
// A paused video stays paused while you scroll away and back: main.js and case.js check `v._tapPaused` before they play.
(() => {
  const BOX = '.slide, .fig__media, .hero';
  const style = document.createElement('style');
  style.textContent =
    '.tp-mark{position:absolute;left:50%;top:50%;width:56px;height:56px;margin:-28px 0 0 -28px;border-radius:50%;' +
    'background:rgba(24,24,28,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);pointer-events:none;z-index:5;' +
    'opacity:0;transform:scale(.9);transition:opacity .18s ease,transform .18s ease}' +
    '.tp-mark::after{content:"";position:absolute;left:23px;top:18px;border-style:solid;border-width:10px 0 10px 16px;' +
    'border-color:transparent transparent transparent #fff}' +
    '.tp-on>.tp-mark{opacity:1;transform:none}' +
    '@media (prefers-reduced-motion:reduce){.tp-mark{transition:none}}';
  document.head.appendChild(style);

  const boxOf = (t) => (t && t.closest ? t.closest(BOX) : null);
  const vidsOf = (box) => [...box.querySelectorAll('video')];
  const mark = (box, on) => {
    let m = box.querySelector(':scope > .tp-mark');
    if (!m) { m = document.createElement('i'); m.className = 'tp-mark'; m.setAttribute('aria-hidden', 'true'); box.appendChild(m); }
    box.classList.toggle('tp-on', on);
  };

  // Looked at on pointerdown, before any other handler can start a refused autoplay (iOS Low Power Mode): a tap that
  // starts a video that could not autoplay must not pause it again on the same tap.
  let down = null;
  addEventListener('pointerdown', (e) => {
    const box = boxOf(e.target);
    down = box ? { box, x: e.clientX, y: e.clientY, playing: vidsOf(box).some((v) => !v.paused && !v.ended) } : null;
  }, true);

  addEventListener('click', (e) => {
    const d = down; down = null;
    const box = boxOf(e.target);
    if (!box || !d || d.box !== box) return;
    if (e.target.closest('a, button, input, select, textarea, label, summary')) return;
    if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 6) return;       // a drag or swipe, not a tap
    const vids = vidsOf(box);
    if (!vids.length) return;
    if (d.playing) {
      vids.forEach((v) => { v._tapPaused = true; v.pause(); });
      mark(box, true);
    } else {
      vids.forEach((v) => { v._tapPaused = false; const p = v.play(); if (p && p.catch) p.catch(() => {}); });
      mark(box, false);
    }
  });
})();
