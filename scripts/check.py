#!/usr/bin/env python3
"""Pre-push / post-deploy check: open every page like a real visitor and fail if something is wrong.

    python3 scripts/check.py            # local copy (starts its own server)
    python3 scripts/check.py --live     # https://viavdeev.com (run after every push, once the deploy is up)

For every page and a set of screen widths it:
  - loads the page with the entrance animations ON (nothing is switched off, nothing is forced to finish),
  - scrolls down the way a person does, and also jumps straight to the bottom (home page),
  - waits for the animations, and then requires that
      * there are no JavaScript errors, failed requests or HTTP errors,
      * every piece of visible text is really visible (not stuck at opacity 0 - this is what hid the footer),
      * the footer (links, clock, (c)) is fully inside the screen at the bottom of the page,
      * nothing sticks out sideways (no horizontal scroll),
      * every visible image has loaded,
      * the clock (desktop) shows the real GMT-6 time.
Exit code 1 on any failure, so it can block a push.
"""
import sys, os, glob, time, threading, http.server, socketserver, functools, datetime
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = '--live' in sys.argv
BASE = 'https://viavdeev.com'
WIDTHS_HOME = [(390, 844), (744, 1024), (1165, 700), (1280, 720), (1600, 900), (1920, 1080)]
WIDTHS_CASE = [(390, 844), (1165, 700), (1600, 900)]

# Text that is allowed to be invisible (state labels that only show on click, screen-reader text ...).
IGNORE = ".sr-only, [hidden], .copy, script, style, noscript"

JS_HIDDEN = """([ignore, onlyView]) => {
  const bad = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (!el || el.closest(ignore)) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (onlyView && (r.bottom < 0 || r.top > innerHeight)) continue;
    let op = 1, e = el, off = false;
    while (e) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden') { off = true; break; } op *= parseFloat(c.opacity); e = e.parentElement; }
    if (!off && op < 0.95) bad.push((el.className || el.tagName) + ' "' + n.textContent.trim().slice(0, 30) + '" opacity ' + op.toFixed(2));
  }
  return bad;
}"""

JS_FOOTER = """() => {
  const f = document.querySelector('.footer'); if (!f) return ['no footer'];
  const vh = innerHeight, out = [];
  const kids = [...f.querySelectorAll('.footer__links > *, .footer__clock, .footer__copy')].filter(e => getComputedStyle(e).display !== 'none');
  if (!kids.length) return ['footer has no content'];
  for (const e of kids) {
    const r = e.getBoundingClientRect();
    if (r.bottom > vh + 1 || r.top < -1) out.push((e.className || e.textContent.trim().slice(0, 12)) + ' outside the screen (' + Math.round(r.top) + '..' + Math.round(r.bottom) + ' of ' + vh + ')');
  }
  return out;
}"""

JS_IMAGES = """() => [...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.width > 2 && r.height > 2 && getComputedStyle(i).display !== 'none'; })
  .filter(i => i.complete && i.naturalWidth === 0).map(i => i.currentSrc || i.src)"""


def noise(url):
    # Vercel's analytics script only exists on Vercel; videos are cancelled by the browser when they scroll out (not errors).
    return '/_vercel/' in url or url.split('?')[0].endswith(('.mp4', '.webm', '.mov'))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    class S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True
        def handle_error(self, request, client_address):
            pass   # the browser cancels requests (videos that scroll away) - not an error
    srv = S(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def settle(pg, timeout=7.0, only_view=False):
    """Wait until nothing is hidden any more (or time runs out); return what is still hidden."""
    end = time.time() + timeout
    while True:
        bad = pg.evaluate(JS_HIDDEN, [IGNORE, only_view])
        if not bad or time.time() > end:
            return bad
        pg.wait_for_timeout(250)


def run():
    sys.stdout.reconfigure(line_buffering=True)
    srv = None if LIVE else serve()
    base = BASE if LIVE else f'http://127.0.0.1:{srv.server_address[1]}'
    SKIP = {'diag.html'}   # old video-diagnostic page, not part of the site
    pages = ['index.html'] + sorted(p for p in map(os.path.basename, glob.glob(os.path.join(ROOT, '*.html'))) if p != 'index.html' and p not in SKIP)
    fails, checks = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for page in pages:
            home = page == 'index.html'
            for (w, h) in (WIDTHS_HOME if home else WIDTHS_CASE):
                for mode in (('scroll', 'jump') if home else ('scroll',)):
                    tag = f'{page} @{w}x{h} [{mode}]'
                    ctx = b.new_context(viewport={'width': w, 'height': h})
                    pg = ctx.new_page(); errs = []
                    pg.on('pageerror', lambda e, errs=errs: errs.append('JS error: ' + str(e)))
                    pg.on('console', lambda m, errs=errs: errs.append('console error: ' + m.text) if m.type == 'error' and not noise(m.location.get('url', '')) else None)
                    pg.on('requestfailed', lambda r, errs=errs: errs.append('request failed: ' + r.url) if not noise(r.url) else None)
                    url = f'{base}/{"" if (home and LIVE) else page}' + (f'?chk={int(time.time())}' if LIVE else '')
                    pg.goto(url, wait_until='load'); pg.wait_for_timeout(1200)
                    H = pg.evaluate('document.documentElement.scrollHeight')
                    if mode == 'scroll':
                        y = 0
                        while y < H:
                            y += max(200, h // 3); pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(90)
                    pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                    bad = settle(pg, only_view=(mode == 'jump'))
                    # content (images, videos) may have changed the page height while we waited: go to the real bottom again
                    pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                    pg.wait_for_timeout(500)
                    pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                    pg.wait_for_timeout(300)
                    problems = list(errs)
                    problems += ['hidden text: ' + s for s in bad[:6]]
                    problems += ['footer: ' + s for s in pg.evaluate(JS_FOOTER)]
                    if pg.evaluate('document.documentElement.scrollWidth > innerWidth + 1'):
                        problems.append('horizontal overflow: the page is wider than the screen')
                    problems += ['image not loaded: ' + s for s in pg.evaluate(JS_IMAGES)]
                    clock = pg.query_selector('.footer__clock')
                    if clock and clock.is_visible():
                        shown = clock.inner_text().strip()
                        now = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)
                        want = [(now + datetime.timedelta(seconds=d)).strftime('%H:%M:%S') for d in (-3, -2, -1, 0, 1)]
                        if shown not in want:
                            problems.append(f'clock shows {shown}, GMT-6 is {want[3]}')
                    if mode == 'jump':
                        # a visitor who jumped to the bottom now scrolls back up: everything they pass must appear
                        y = H
                        while y > 0:
                            y -= max(200, h // 3); pg.evaluate(f'window.scrollTo(0,{max(y, 0)})'); pg.wait_for_timeout(90)
                        bad_up = settle(pg)
                        problems += ['hidden text after scrolling back up: ' + s for s in bad_up[:6]]
                    checks += 1
                    if problems:
                        fails.append((tag, problems))
                        print('FAIL', tag)
                        for s in problems:
                            print('   -', s)
                    else:
                        print('ok  ', tag)
                    ctx.close()
        b.close()
    print(f'\n{checks - len(fails)}/{checks} checks passed' + (' - NOT OK, do not push / publish.' if fails else ' - all good.'))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    run()
