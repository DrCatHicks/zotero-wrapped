# Zotero Wrapped

Your year in research, pulled from your own Zotero library: topics, obsessions, collections, your power hour, the pile of PDFs, and your Zotero personality. Every card has a Methods section on the back explaining exactly how it was measured.

**Try it:** https://zotero-wrapped.pages.dev

Made by [Cat Hicks](https://www.drcathicks.com/) with Claude. On Bluesky: [@grimalkina.bsky.social](https://bsky.app/profile/grimalkina.bsky.social)

## Your library stays on your computer

Zotero Wrapped reads your `zotero.sqlite` file entirely in your browser, using [sql.js](https://github.com/sql-js/sql.js) (SQLite compiled to JavaScript). The file is never uploaded, and the site has no server, database or account. You can check this in the source: `src/analyze.js` holds all of the analysis, and the page makes no network requests with your data.

## The demo library

The demo is built from the real reference list of [*The Psychology of Software Teams*](https://www.drcathicks.com/#book). Only bibliographic fields are copied (type, title, creators, date, venue, DOI). Everything about behavior, such as when items were saved, opened or highlighted, is invented. It ships as plain SQL in `site/demo.json`.

## How the repository is laid out

- `site/` is the finished site. Cloudflare Pages serves this folder as is; there is no build step on deploy.
- `src/template.html` is the page: cards, copy, Methods text, styles and animations.
- `src/analyze.js` is all of the analysis (reading the Zotero database and computing each card's numbers).
- `src/stopwords.csv` is a list of words we will not be considering for counting and other analysis, e.g. "and, so, research". It incorporates multiple languages, marked with ISO 639-1 (e.g. en, fr, de). it is utf8-encoded
- `src/connectors.csv` is a list of words we use for trigram connects, e.g. philosophy of society. This was previously only covered for English. File is also utf8-encoded.
- `src/generics.csv` holds another list of words that are true for many scientific libraries. These generic words are included, but never identified as terms themselves. Also utf8-encoded
- `tools/og/og.html` is the source of the link preview image `site/og.png` (render it at 1200 × 630).
- `tools/build.py` puts the two together into `site/index.html`. Run it after editing either file:

  ```
  python3 tools/build.py
  ```

- `tools/make_book_demo.py`, `tools/add_ghost.py` and `tools/demo_to_json.py` rebuild the demo library. They need a Zotero library with the book's reference collection and Zotero's own schema file (`userdata.sql` from the [zotero/zotero](https://github.com/zotero/zotero) repository), so most people won't need them.

To try changes locally, serve the `site` folder (for example `python3 -m http.server --directory site`) and open http://localhost:8000.

## Thank you, Zotero

[Zotero](https://www.zotero.org/) is a free, open source research tool from the nonprofit [Digital Scholar](http://digitalscholar.org/), developed by a [global community](https://www.zotero.org/support/credits_and_acknowledgments). Zotero Wrapped is a fan project, not an official Zotero product. [Get involved with Zotero](https://www.zotero.org/getinvolved).

## License

MIT, see [`LICENSE`](LICENSE). The bundled libraries keep their own licenses: [sql.js](https://github.com/sql-js/sql.js) (MIT, see [`site/vendor/LICENSE-sql.js.txt`](site/vendor/LICENSE-sql.js.txt)) and [html2canvas](https://github.com/niklasvh/html2canvas) (MIT, see [`site/vendor/LICENSE-html2canvas.txt`](site/vendor/LICENSE-html2canvas.txt)). The demo library uses Zotero's database schema, from [zotero/zotero](https://github.com/zotero/zotero), see [`site/vendor/LICENSE-zotero.txt`](site/vendor/LICENSE-zotero.txt).
