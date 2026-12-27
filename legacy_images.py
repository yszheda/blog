"""Serve historical image URLs as real files, including for embedded images."""
import shutil
import sys
import unicodedata
from pathlib import Path

SOURCE = Path(__file__).with_name("static") / "images"


def manifest():
    names = Path(__file__).with_name("legacy-images.txt").read_text(encoding="utf-8").splitlines()
    if len(names) != 133 or len(set(names)) != len(names):
        raise ValueError("Expected 133 distinct legacy image paths")
    for name in names:
        path = Path(name)
        if not name or path.is_absolute() or ".." in path.parts or path.as_posix() != name:
            raise ValueError(f"Invalid legacy image path: {name!r}")
    return set(names)


def generate(root):
    for name in sorted(manifest()):
        source = SOURCE / name
        if not source.is_file():
            raise FileNotFoundError(f"Missing legacy image source: {source}")
        dest = root / "static/images" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / "images" / name, dest)


def check(root):
    legacy = root / "static/images"
    expected = manifest()
    # macOS may return decomposed accents for names stored in Git as NFC.
    actual = {unicodedata.normalize("NFC", p.relative_to(legacy).as_posix())
              for p in legacy.rglob("*") if p.is_file()}
    if actual != expected:
        raise ValueError(f"Legacy images missing: {sorted(expected - actual)}; "
                         f"unexpected: {sorted(actual - expected)}")
    for name in sorted(expected):
        original = (SOURCE / name).read_bytes()
        for file in (root / "images" / name, legacy / name):
            if file.is_symlink() or file.read_bytes() != original:
                raise ValueError(f"Image must be a regular copy of static/images/{name}: {file}")
    print(f"Verified {len(expected)} legacy image URLs against sources and /images/")


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
