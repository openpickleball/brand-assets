"""Build self-contained HTML files: embeds fonts, logo and images as data URIs.

Run: python3 drafts/build.py
"""
import re, base64, os

here = os.path.dirname(os.path.abspath(__file__))
PAIRS = [
    ("index.html", "open-promo-drafts.html"),
    ("youtube.html", "open-promo-youtube.html"),
    ("youtube-logo.html", "open-promo-youtube-logo.html"),
    ("youtube-banner.html", "open-promo-youtube-banner.html"),
    ("youtube-thumbnail.html", "open-promo-youtube-thumbnail.html"),
    ("walkthrough.html", "open-promo-walkthrough.html"),
]
MIME = {"woff2": "font/woff2", "svg": "image/svg+xml", "jpg": "image/jpeg"}


def uri(rel):
    p = os.path.normpath(os.path.join(here, rel))
    mt = MIME[p.rsplit(".", 1)[1]]
    return f"data:{mt};base64," + base64.b64encode(open(p, "rb").read()).decode()


for src, dst in PAIRS:
    s = open(os.path.join(here, src)).read()
    s = re.sub(r"url\((\.\./[^)]+)\)", lambda m: f"url({uri(m.group(1))})", s)
    s = re.sub(r'src="(\.\./[^"]+)"', lambda m: f'src="{uri(m.group(1))}"', s)
    open(os.path.join(here, dst), "w").write(s)
    print(dst, len(s) // 1024, "KB; remaining ../ refs:", s.count("../"))
