#!/usr/bin/env python3
"""Regenerate the publication list inside index.html from data/publications.json.

Usage:  python3 tools/build.py
Edit data/publications.json (add a paper, update citations), then run this script.
"""
import html, json, re, pathlib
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
    (ROOT / "index.html").write_text(new, encoding="utf-8")
    print(f"Rendered {len(pubs)} publications across {len(by_year)} years.")

if __name__ == "__main__":
    main()
