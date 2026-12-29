// Home scroll header (Figma 6328:136756 desktop, 6333:157802 mobile): the chips stay above the screen while any part of the hero is
// visible, slide down once the hero has scrolled away, and slide back up when it returns. While hidden the header is inert, so
// keyboard and screen-reader users don't land on invisible links. Without JavaScript it stays hidden (the hero has the same links).
(() => {
  const bar = document.querySelector('.topbar');
  const hero = document.querySelector('.intro');
  if (!bar || !hero || !('IntersectionObserver' in window)) return;
  const set = (shown) => {
    bar.classList.toggle('is-shown', shown);
    bar.inert = !shown;
    if (shown) bar.removeAttribute('aria-hidden'); else bar.setAttribute('aria-hidden', 'true');
  };
  set(false);
  new IntersectionObserver(([e]) => set(!e.isIntersecting && e.boundingClientRect.bottom <= 0)).observe(hero);
  // the name chip goes back to the top
  const home = bar.querySelector('.topbar__name');
  if (home) home.addEventListener('click', (ev) => {
    ev.preventDefault();
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });
})();
