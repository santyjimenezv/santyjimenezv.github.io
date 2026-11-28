# Santiago Jiménez Villarraga · personal website

Static academic homepage, served with GitHub Pages. No build step is needed to publish.

## Structure
- `index.html`: the page.
- `assets/`: stylesheet, script (theme toggle, publication filters, starfield) and photo.
- `data/publications.json`: publication list, sourced from Google Scholar and Crossref.
- `tools/build.py`: regenerates the publication list in `index.html` from the JSON, and stamps version tags on the stylesheet and script links so browsers load changed files immediately. Run it after editing the JSON, `style.css` or `main.js`.

## Updating publications
1. Add or edit an entry in `data/publications.json`. Its `type` is `article`, `preprint` or `other`. Give a `doi` or a `url`.
2. Run `python3 tools/build.py`.
3. Update the citation numbers in the "Citation metrics" card of `index.html` if they changed. The card is currently hidden: remove the `hidden` attribute on its `<aside>` tag to show it again.
4. Commit and push.

## Local preview
    python3 -m http.server 8000   # then open http://localhost:8000
