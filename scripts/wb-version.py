#!/usr/bin/env python3
"""Switch which version of the WB Club case is live at /wb-club.

Two complete sources are kept in the repo (both noindex, viewable at their own URLs):
  wb-club-metrics.html     /wb-club-metrics     the case with the numbers (+31%, +16%, ~37% ...)
  wb-club-nometrics.html   /wb-club-nometrics   the case without them

The live page wb-club.html is generated from one of them:
  python3 scripts/wb-version.py nometrics     make the no-metrics version live
  python3 scripts/wb-version.py metrics       make the metrics version live
  python3 scripts/wb-version.py status        show which one is live now
Add --push to also commit and push to main (Vercel then deploys in about a minute).

IMPORTANT: edit the two source files, never wb-club.html (it is overwritten by this script).
A change to shared copy or layout has to be made in both sources."""
import re, sys, pathlib, subprocess

root = pathlib.Path(__file__).resolve().parent.parent
SRC = {"metrics": "wb-club-metrics.html", "nometrics": "wb-club-nometrics.html"}
LIVE = root / "wb-club.html"
MARK = re.compile(r"<!-- wb-version: (\w+) -->\n?")


def current():
    m = MARK.search(LIVE.read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def build(version):
    h = (root / SRC[version]).read_text(encoding="utf-8")
    # preview head -> live head
    h = re.sub(r"<title>[^<]*</title>", "<title>WB Club — Vitalii Avdeev</title>", h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', r"\1WB Club — Vitalii Avdeev\2", h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', r"\1https://viavdeev.com/wb-club\2", h, count=1)
    h, n = re.subn(r'<meta name="robots" content="noindex">', '<link rel="canonical" href="https://viavdeev.com/wb-club">', h, count=1)
    assert n == 1, "source has no noindex tag to turn into the canonical link"
    h = h.replace("<!doctype html>", f"<!doctype html>\n<!-- wb-version: {version} -->", 1)
    LIVE.write_text(h, encoding="utf-8")


def sh(*a):
    subprocess.run(a, cwd=root, check=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    push = "--push" in sys.argv
    if len(args) != 1 or args[0] not in (*SRC, "status"):
        sys.exit(__doc__)
    if args[0] == "status":
        print("live /wb-club =", current())
        return
    v = args[0]
    build(v)
    sh("python3", "scripts/version-assets.py")
    print(f"/wb-club is now the {v} version (local files)")
    if push:
        sh("git", "add", "-A")
        sh("git", "commit", "-m", f"WB Club case: make the {v} version live\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01SbkHgwWg6yRy31W2XJ14tJ")
        sh("git", "fetch", "-q")
        sh("git", "rebase", "origin/main")
        sh("git", "push", "origin", "main")
        print("pushed: Vercel deploys in about a minute")


main()
