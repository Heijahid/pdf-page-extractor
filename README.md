# PDF Page Extractor

Give it a PDF and the pages you want — it gives you a new PDF with only those pages.

**Live demo:** https://heijahid.github.io/pdf-page-extractor/

## Browser tool (no install, private)
Open the demo, upload a PDF, type pages like `1,3,5-8`, click **Extract & Download**.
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
python pdf_extract.py input.pdf -p 1,3,5-8 -o extracted.pdf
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
