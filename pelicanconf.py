import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from typeset import typeset
from bs4 import BeautifulSoup

AUTHOR = SITENAME = "GaloisPlusPlus"
SITEURL = ""
PATH = "content"
TIMEZONE = "Asia/Shanghai"
DEFAULT_LANG = "zh"
THEME = "themes/folio"
DEFAULT_PAGINATION = 10
BRAND_MARK = (Path(__file__).parent / THEME / "static/mark.svg").read_text()
RELATIVE_URLS = True
ARTICLE_URL = ARTICLE_SAVE_AS = "{date:%Y}/{date:%m}/{date:%d}/{slug}.html"
STATIC_PATHS = ["images", "samples"]
FEED_ALL_ATOM = CATEGORY_FEED_ATOM = TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = AUTHOR_FEED_RSS = None
DIRECT_TEMPLATES = ["index", "archives", "tags", "categories", "authors", "about"]
PLUGINS = []
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.meta": {},
        "markdown.extensions.extra": {},
        "markdown.extensions.toc": {},
        "pymdownx.highlight": {"css_class": "highlight", "guess_lang": True},
        "pymdownx.superfences": {},
        "pymdownx.arithmatex": {"generic": True},
        "pymdownx.snippets": {"base_path": ["content/samples"], "check_paths": True},
    },
    "output_format": "html5",
}
SECTIONS = {"tech": "技术", "music": "音乐", "reading": "阅读", "film": "影评"}


def excerpt(html):
    doc = BeautifulSoup(html, "html.parser")
    for p in doc.find_all("p"):
        if not p.find_parent(["pre", "blockquote", "object"]) and p.get_text(strip=True):
            return p.get_text().strip().replace("\\(\\LaTeX\\)", "LaTeX")
    return ""


JINJA_FILTERS = {"excerpt": excerpt, "typeset": typeset}

CANONICAL_ROOT = "https://yszheda.github.io/blog"
DISQUS_SHORTNAME = "galoisplusplus-blog"
