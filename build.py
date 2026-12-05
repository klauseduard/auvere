#!/usr/bin/env python3
"""Build site/ from an artifact HTML file: replace the CDN and Google Fonts
references with the local copies in vendor-dl/, so the page contacts no other host.

Usage: python3 -I build.py <artifact.html>
"""
import pathlib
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


def main():
    html = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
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
    (SITE / "index.html").write_text(html, encoding="utf-8")
    print(f"built {SITE}")


if __name__ == "__main__":
    main()
