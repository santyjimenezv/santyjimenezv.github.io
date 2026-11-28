#!/usr/bin/env python3
"""Update index.html: regenerate the publication list and stamp asset versions.

Usage:  python3 tools/build.py
Run it after editing data/publications.json, assets/style.css or assets/main.js.

1. Rebuilds the list between the PUBS markers from data/publications.json.
2. Adds a version tag (?v=...) to the style.css and main.js links. The tag is a
   short fingerprint of each file, so browsers load a changed file right away
   instead of reusing an old saved copy.
"""
import hashlib, html, json, re, pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
ME = re.compile(r"(S\. Jim[eé]nez(?:[- ]Villarraga)?)")
LABEL = {"article": "Refereed", "preprint": "Preprint", "other": "Abstract / thesis"}

def esc(s): return html.escape(s, quote=True)

def render(p):
    url = p.get("url") or (f"https://doi.org/{p['doi']}" if p.get("doi") else None)
    first = bool(ME.match(p["authors"]))
    tags = [p["type"]] + (["first"] if first else [])
    title = esc(p["title"])
    title = f'<a href="{esc(url)}" target="_blank" rel="noopener">{title}</a>' if url else title
    authors = ME.sub(r'<span class="me">\1</span>', esc(p["authors"]))
    badges = f'<span class="badge">{LABEL[p["type"]]}</span>'
    if first: badges += '<span class="badge first">First author</span>'
    cites = f'<span class="cites">{p["cites"]} citation{"s" if p["cites"] != 1 else ""}</span>' if p.get("cites") else ""
    doi = f' · <a href="https://doi.org/{esc(p["doi"])}" target="_blank" rel="noopener">doi:{esc(p["doi"])}</a>' if p.get("doi") else ""
    return (f'        <li class="pub" data-tags="{" ".join(tags)}">\n'
            f'          <div class="t">{title}</div>\n'
            f'          <div class="a">{authors}</div>\n'
            f'          <div class="v">{esc(p["venue"])}, {p["year"]}{doi}</div>\n'
            f'          <div class="meta">{badges}{cites}</div>\n'
            f'        </li>')

def main():
    pubs = json.loads((ROOT / "data/publications.json").read_text(encoding="utf-8"))
    by_year = defaultdict(list)
    for p in pubs: by_year[p["year"]].append(p)
    blocks = []
    for y in sorted(by_year, reverse=True):
        items = "\n".join(render(p) for p in by_year[y])
        blocks.append(f'    <div class="year-group">\n      <h3>{y}</h3>\n      <ul class="pubs">\n{items}\n      </ul>\n    </div>')
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    new, n = re.subn(r"(<!-- PUBS:START -->).*?(\n[ \t]*<!-- PUBS:END -->)",
                     lambda m: m.group(1) + "\n" + "\n".join(blocks) + m.group(2), page, flags=re.S)
    if n != 1: raise SystemExit("PUBS markers not found in index.html")
    new = stamp_assets(new)
    (ROOT / "index.html").write_text(new, encoding="utf-8")
    print(f"Rendered {len(pubs)} publications across {len(by_year)} years.")

ASSETS = ("assets/style.css", "assets/main.js")

def fingerprint(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:10]

def stamp_assets(page):
    for rel in ASSETS:
        page, n = re.subn(r'(["\'])' + re.escape(rel) + r'(?:\?v=[0-9a-f]*)?\1',
                          lambda m: f"{m.group(1)}{rel}?v={fingerprint(rel)}{m.group(1)}", page)
        if n != 1: raise SystemExit(f"Expected exactly one link to {rel} in index.html, found {n}")
    return page

if __name__ == "__main__":
    main()
