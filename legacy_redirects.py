"""Keep only the /en/ URLs published before the Folio migration."""
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup


def destinations(root):
    # The second column identifies a middle article from an old listing.
    # Follow it as new posts push the listing onto later pages.
    listings = {}
    for prefix in ("index", "author/galoisplusplus"):
        for file in root.glob(prefix + "*.html"):
            page = BeautifulSoup(file.read_text(), "html.parser")
            for link in page.select("a.story"):
                slug = Path(urlsplit(link["href"]).path).name
                listings[prefix, slug] = file

    for row in Path("legacy-en.txt").read_text().splitlines():
        name, _, slug = row.partition(" ")
        if not re.fullmatch(r"(?:[\w-]+/)*[\w.-]+\.html", name) or name.startswith("en/"):
            raise ValueError(f"Invalid legacy path: {name}")
        target = root / name
        if slug:
            prefix = re.sub(r"\d+\.html$", "", name)
            target = listings[prefix, slug]
        if not target.is_file():
            raise FileNotFoundError(f"Missing target for en/{name}: {target}")
        yield root / "en" / name, target


def generate(root):
    for page, target in destinations(root):
        url = Path(os.path.relpath(target, page.parent)).as_posix()
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>页面已迁移</title>
<link rel="canonical" href="{url}">
<noscript><meta http-equiv="refresh" content="0;url={url}"></noscript>
<a href="{url}">前往新页面</a>
<script>location.replace(document.links[0].href + location.search + location.hash)</script>
</html>
''')


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
