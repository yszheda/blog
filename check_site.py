"""Check local links, embedded media, math and code after either Pelican build."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from PIL import Image

import legacy_images
from legacy_redirects import destinations

root = Path(sys.argv[1] if len(sys.argv)>1 else "output").resolve()
# Pages replaces the entire tree. Assets may have external links even if no post links to them.
for source in (Path("static/images"), Path("content/samples")):
    for file in source.rglob("*"):
        if file.is_file() and not any(part.startswith(".") for part in file.parts):
            target = root / file.relative_to(source.parent)
            if not target.is_file():
                raise SystemExit(f"Missing published asset: {target}")
legacy_images.check(root)
redirects = dict(destinations(root))
assert len(redirects) == 490 and set((root / "en").rglob("*.html")) == redirects.keys(), "Unexpected /en/ URLs"
posts = list(root.glob("20*/*/*/*.html"))
errors = []
seen = set()
threads = []
review_ids = set()
counts = dict(images=0, frames=0, formulas=0, blocks=0)
for page in root.rglob("*.html"):
    doc = BeautifulSoup(page.read_text(), "html.parser")
    if page in redirects:
        url = doc.select_one('link[rel="canonical"]')["href"]
        assert (page.parent / url).resolve() == redirects[page], page
        assert doc.select_one("a")["href"] == url, page
        assert doc.select_one("noscript meta[http-equiv=refresh]")["content"] == f"0;url={url}", page
        assert "location.replace" in doc.script.get_text() and not doc.select("link[rel=stylesheet]"), page
    for node in doc.select("a[href], link[href], img[src], script[src], iframe[src]"):
        url = node.get("href", node.get("src"))
        if not url or url.startswith("#") or url in seen:
            continue
        parts = urlsplit(url)
        if parts.netloc == "yszheda.github.io" and parts.path.startswith("/blog/"):
            path = root / unquote(parts.path[6:])
        elif parts.scheme or parts.netloc:
            continue
        else:
            path = page.parent / unquote(parts.path)
        if not path.is_file():
            errors.append(f"{page.name}: {url}")
        elif node.name == "img" and path.suffix != ".svg":
            with Image.open(path) as image:
                image.verify()
        if parts.scheme:
            seen.add(url)
    if page in posts:
        threads.append(doc.select_one("#disqus_thread")["data-id"])
        body = doc.select_one(".prose")
        cover = doc.select_one(".cover img")
        if cover:
            name = Path(cover["src"]).stem
            assert (root / "images/covers" / f"{name}-thumb.webp").is_file()
        if page.stem.startswith("douban-"):
            _, kind, rid = page.stem.split("-")
            if not cover or name != rid:
                errors.append(f"{page.name}: incorrect or missing cover")
            expected = f"https://{kind}.douban.com/review/{rid}/"
            if rid in review_ids or not doc.select_one(f'.review-info a[href="{expected}"]'):
                errors.append(f"{page.name}: duplicate or missing Douban source")
            review_ids.add(rid)
            if body.select('img[src*="doubanio.com"]') or not body.get_text(strip=True):
                errors.append(f"{page.name}: missing text or remote image")
        for marker in ("[Code: ", "--8<--", "{filename}", "{static}", "```"):
            if marker in body.get_text():
                errors.append(f"{page.name}: {marker}")
        counts["images"] += len(body.select("img"))
        counts["frames"] += len(body.select("iframe"))
        counts["formulas"] += len(body.select(".katex"))
        counts["blocks"] += len(body.select(".highlight"))
        if body.select(".arithmatex:not(:has(.katex)), .katex-error, iframe[src^='http:']"):
            errors.append(f"{page.name}: math or insecure media")
print(len(posts), "posts", counts)
if len(posts) < 117 or len(review_ids) < 31 or min(counts.values()) == 0 or errors:
    raise SystemExit("Site validation failed\n" + "\n".join(errors[:25]))
assert len(set(threads)) == len(posts), "Duplicate Disqus identifiers"
assert sum("gitcafe." in identifier for identifier in threads) >= 10

# Keep the first visit independent of remote scripts, fonts and comment providers.
home = BeautifulSoup((root / "index.html").read_text(), "html.parser")
assert not home.select("script, link[rel=preload]"), "Unexpected homepage dependencies"
# SVG path interpolation needs matching commands, including the closing segment.
clef = home.select_one(".monogram .clef")["d"]
letter = home.select_one(".monogram .letter")["d"]
assert re.findall("[a-zA-Z]", clef) == re.findall("[a-zA-Z]", letter)
assert f'path("{letter}")' in (root / "theme/folio.css").read_text(), "G outline differs from fallback"
assets = ["index.html", "theme/folio.css", "theme/mark.svg"]
shared = sum((root / name).stat().st_size for name in assets)
# Count all ten lazy-loaded thumbnails, even those below the fold.
thumbnails = sum((root / "images/covers" / Path(el["src"]).name).stat().st_size
                 for el in home.select("img.thumb"))
assert thumbnails <= 20_000, "Homepage thumbnail budget exceeded"
for image, limit in [("violin.webp", 90_000), ("violin-small.webp", 35_000)]:
    total = shared + (root / "theme" / image).stat().st_size
    print(image, total + thumbnails, "homepage bytes including", thumbnails, "thumbnail bytes")
    assert total <= limit, f"Homepage exceeds {limit} bytes with {image}"
