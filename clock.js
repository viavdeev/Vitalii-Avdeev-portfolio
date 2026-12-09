// Footer clock: the live time in GMT−6 (Mexico City, no daylight saving), ticking on the second.
// Without JavaScript it simply shows nothing useful, so the element stays aria-hidden and decorative.
(() => {
  const OFFSET_H = -6;
  const els = document.querySelectorAll('[data-clock]');
  if (!els.length) return;
  const pad = (n) => (n < 10 ? '0' : '') + n;
  let last = '';
  const tick = () => {
    const t = new Date(Date.now() + OFFSET_H * 3600000);
    const s = pad(t.getUTCHours()) + ':' + pad(t.getUTCMinutes()) + ':' + pad(t.getUTCSeconds());
    if (s === last) return;
    last = s;
    els.forEach((el) => { el.textContent = s; });
  };
  const loop = () => { tick(); setTimeout(loop, 1000 - (Date.now() % 1000) + 5); };
  loop();
})();
