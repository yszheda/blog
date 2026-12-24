"""Enrich rendered Markdown without running scripts in the reader's browser."""
import json
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from PIL import Image


def typeset(html):
    doc = BeautifulSoup(html, "html.parser")
    equations = doc.select(".arithmatex")
    if equations:
        data = [(el.get_text().strip()[2:-2], el.name == "div") for el in equations]
        result = subprocess.check_output(
            ["node", "render-math.cjs"], input=json.dumps(data), text=True
        )
        for el, formula in zip(equations, json.loads(result), strict=True):
            el.clear()
            el.append(BeautifulSoup(formula, "html.parser"))

    for img in doc.find_all("img", src=True):
        img["loading"] = "lazy"
        img["decoding"] = "async"
        path = unquote(urlsplit(img["src"]).path)
        if "/images/" in path:
            local = Path("static/images") / path.split("/images/", 1)[1]
            if local.is_file():
                with Image.open(local) as source:
                    img["width"], img["height"] = source.size
        if img.get("alt") not in (None, "", "image") and img.parent.name == "p":
            caption = doc.new_tag("span", attrs={"class": "caption"})
            caption.string = img["alt"]
            img.insert_after(caption)

    for frame in doc.find_all(["iframe", "object"]):
        if frame.name == "object":
            frame.name = "iframe"
            frame["src"] = frame.attrs.pop("data")
            frame.attrs.pop("style", None)
            frame.attrs.pop("type", None)
        frame["title"] = frame.get_text(strip=True) or urlsplit(frame["src"]).hostname
        frame["loading"] = "lazy"
        link = doc.new_tag("a", href=frame["src"], attrs={"class": "caption"})
        link.string = "单独打开 · " + frame["title"]
        frame.insert_after(link)
    return str(doc)
