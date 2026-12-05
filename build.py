#!/usr/bin/env python3
"""Build site/ from an artifact HTML file: replace the CDN and Google Fonts
references with the local copies in vendor-dl/, so the page contacts no other host.

Usage:
  python3 -I build.py source.html           build site/ from the page in the repository
  python3 -I build.py --import <file.html>  first write source.html from a file downloaded from the artifact, then build

The Artifact tool of Claude Code wraps a page that it publishes in a document skeleton of its own:
one line before the page and "</body></html>" after it. A file downloaded from the artifact after
such a publish holds a document inside a document. --import removes that skeleton, so source.html
is always the page alone. This matters twice: publishing a wrapped file would wrap it again, and a
build from a wrapped file would put the link preview tags into the outer <body>, where Facebook
does not read them.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent
VENDOR = ROOT / "vendor-dl"
SITE = ROOT / "site"

FONT_LINK = (
    '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800'
    '&family=JetBrains+Mono:wght@400;600;700&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400'
    '&display=swap" rel="stylesheet">'
)
REPLACE = [
    ('<link rel="preconnect" href="https://fonts.googleapis.com">\n', ""),
    (FONT_LINK, '<link href="fonts.css" rel="stylesheet">'),
    ("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "vendor/three.min.js"),
    ("https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js", "vendor/OrbitControls.js"),
]

# Link preview. Crawlers accept only absolute URLs. Facebook and LinkedIn cache the image by its
# address, so a changed image gets a new file name (the date it was made) in share/.
PUBLIC_URL = "https://klauseduard.duckdns.org/auvere/"
SHARE_IMAGE = "share-2026-12-05.jpg"
SHARE_TITLE = "Auvere läheb katki: katse mõista, miks jaam seisab (õppemäng)"
SHARE_DESCRIPTION = ("Tehisintellektilt tellitud õppemäng Auvere elektrijaama riketest, millest meedias ikka ja "
                     "jälle kirjutatakse. Sisu ei ole erialaselt üle vaadatud.")
SHARE_IMAGE_ALT = "Auvere elektrijaama lihtsustatud 3D-mudel ja pealkiri „Auvere läheb katki: katse mõista, miks jaam seisab”"
TITLE_TAG = "<title>Auvere läheb katki</title>"


def share_tags():
    from html import escape
    e = lambda s: escape(s, quote=True)
    tags = [
        f'<meta name="description" content="{e(SHARE_DESCRIPTION)}">',
        f'<link rel="canonical" href="{PUBLIC_URL}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="et_EE">',
        f'<meta property="og:url" content="{PUBLIC_URL}">',
        f'<meta property="og:title" content="{e(SHARE_TITLE)}">',
        f'<meta property="og:description" content="{e(SHARE_DESCRIPTION)}">',
        f'<meta property="og:image" content="{PUBLIC_URL}{SHARE_IMAGE}">',
        '<meta property="og:image:type" content="image/jpeg">',
        '<meta property="og:image:width" content="2400">',
        '<meta property="og:image:height" content="1260">',
        f'<meta property="og:image:alt" content="{e(SHARE_IMAGE_ALT)}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    return "\n".join(tags)


WRAP_HEAD = re.compile(r"\A\s*<!doctype html>\s*<html[^>]*>\s*<head>.*?</head>\s*<body[^>]*>\s*(?=<!doctype html>)", re.I | re.S)
WRAP_TAIL = re.compile(r"\n?</body>\s*</html>\s*\Z", re.I)


def unwrap(html):
    """Return the page without the publish skeleton around it. A page that has none comes back unchanged."""
    while True:
        m = WRAP_HEAD.match(html)
        if not m:
            return html
        inner, n = WRAP_TAIL.subn("", html[m.end():], count=1)
        if n != 1 or not inner.rstrip().lower().endswith("</html>"):
            sys.exit("the file starts with a publish skeleton, but its end does not match one; inspect the file by hand")
        html = inner


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--import":
        html = unwrap(pathlib.Path(args[1]).read_text(encoding="utf-8"))
        (ROOT / "source.html").write_text(html, encoding="utf-8")
        print(f"wrote {ROOT / 'source.html'} from {args[1]}")
    elif len(args) == 1 and not args[0].startswith("-"):
        html = pathlib.Path(args[0]).read_text(encoding="utf-8")
        if unwrap(html) != html:
            sys.exit(f"{args[0]} has the publish skeleton around the page; import it with: python3 -I build.py --import {args[0]}")
    else:
        sys.exit(__doc__)
    for old, new in REPLACE:
        if html.count(old) != 1:
            sys.exit(f"expected exactly one occurrence of {old[:80]!r}; the artifact changed its external resources, "
                     "so download the new ones into vendor-dl/ and update REPLACE")
        html = html.replace(old, new)
    if html.count(TITLE_TAG) != 1:
        sys.exit(f"expected exactly one {TITLE_TAG!r}; the share tags are inserted after it")
    html = html.replace(TITLE_TAG, TITLE_TAG + "\n" + share_tags())
    for marker in ("fonts.googleapis.com", "fonts.gstatic.com", "cdnjs.cloudflare.com", "cdn.jsdelivr.net", "unpkg.com"):
        if marker in html:
            sys.exit(f"the page still references {marker}")

    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "vendor").mkdir(parents=True)
    shutil.copy(VENDOR / "three.min.js", SITE / "vendor")
    shutil.copy(VENDOR / "OrbitControls.js", SITE / "vendor")
    shutil.copytree(VENDOR / "fonts", SITE / "fonts")
    shutil.copy(VENDOR / "fonts.local.css", SITE / "fonts.css")
    shutil.copy(ROOT / "share" / SHARE_IMAGE, SITE / SHARE_IMAGE)
    # The MIT licence (Three.js) and the SIL Open Font License (fonts) require their texts to travel with the files.
    shutil.copytree(VENDOR / "licenses", SITE / "licenses")
    shutil.copytree(ROOT / "img", SITE / "img")   # photographs that the page shows, each credited in its caption
    (SITE / "index.html").write_text(html, encoding="utf-8")
    print(f"built {SITE}")


if __name__ == "__main__":
    main()
