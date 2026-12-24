# PDF Page Extractor

Give it a PDF and tell it which pages to **keep** or which pages to **remove** — it gives you a new PDF.

**Live demo:** https://heijahid.github.io/pdf-page-extractor/

## Browser tool (no install, private)
Open the demo, upload a PDF, choose a mode, type pages, click **Extract & Download**.

- **Keep only these pages** — `1-17` keeps pages 1 to 17; `8,13,9` keeps pages 8, 13 and 9 in exactly that order.
- **Remove these pages** — `2,5-7` drops pages 2 and 5–7 and keeps everything else in the original order.
Processing happens entirely in your browser with [pdf-lib](https://pdf-lib.js.org/) — your file is never uploaded anywhere.

Page spec (1-based):
- `3` — single page
- `1,3,7` — several pages
- `5-8` — inclusive range
- `1,3,5-8` — mixed
- `-3` / `9-` — open ranges (from start / to end)
- Order is preserved and duplicates are allowed (`3,1,3` works).

## Python CLI
```bash
pip install pypdf
# Keep only pages 1-17
python pdf_extract.py input.pdf -p 1-17 -o extracted.pdf
# Keep pages 8, 13, 9 in that order
python pdf_extract.py input.pdf -p 8,13,9 -o extracted.pdf
# Remove pages 2 and 5-7, keep the rest
python pdf_extract.py input.pdf --exclude 2,5-7 -o extracted.pdf
```

## Tests
```bash
pip install pytest pypdf
pytest
```

## Limitations
- Encrypted/password-protected PDFs must be unlocked first.
- Very large PDFs are limited by browser memory in the web version; use the CLI for those.

MIT License.
