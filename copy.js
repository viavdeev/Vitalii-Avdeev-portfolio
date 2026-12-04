// "Copy e-mail" buttons (home menu and every footer). One click copies the address, the button turns into the "✓ Copied"
// pill (the label grows out of the button, the check icon fades in over the copy icon) and goes back after 2 seconds.
// Without JavaScript the "E-Mail" link beside the button still opens the mail app; the button simply does nothing.
(() => {
  const RESET_MS = 2000;

  const fallbackCopy = (text) => {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;pointer-events:none';
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, text.length);
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { /* ignore */ }
    ta.remove();
    return ok;
  };
  const copyText = async (text) => {
    try {
      if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; }
    } catch (e) { /* denied or unavailable: try the old way */ }
    return fallbackCopy(text);
  };

  document.querySelectorAll('.copy[data-copy]').forEach((btn) => {
    const row = btn.closest('.mailrow');
    const host = row && row.parentElement;
    const link = row && row.querySelector('a');
    const lbl = btn.querySelector('.copy__lbl > span');
    const live = row && row.querySelector('[role="status"]');
    const idleLabel = btn.getAttribute('aria-label');
    let timer = 0;

    const reset = () => {
      btn.classList.remove('is-copied');
      if (row) row.classList.remove('is-copied');
      btn.setAttribute('aria-label', idleLabel);
      if (live) live.textContent = '';
    };

    btn.addEventListener('click', async () => {
      if (!(await copyText(btn.dataset.copy))) return;
      // the label's natural width (the font may have loaded since the page was built) and, where the menu hugs the right edge
      // (tablet, mobile), how far the row has to slide left so the wider pill still fits
      const lw = lbl ? lbl.offsetWidth : 49;
      btn.style.setProperty('--lw', lw + 'px');
      if (row && host && link) {
        const gap = parseFloat(getComputedStyle(row).columnGap) || 0;
        const need = link.offsetWidth + gap + 8 + 16 + lw + 8;
        row.style.setProperty('--shift', Math.max(0, Math.round((need - host.clientWidth) * 10) / 10));
      }
      btn.classList.add('is-copied');
      if (row) row.classList.add('is-copied');
      btn.setAttribute('aria-label', 'E-mail address copied');
      if (live) live.textContent = 'E-mail address copied';
      clearTimeout(timer);
      timer = setTimeout(reset, RESET_MS);
    });
  });
})();
