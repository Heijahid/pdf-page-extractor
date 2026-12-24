# PDF Toolkit

A free, private, **no-limit** PDF toolkit that runs entirely in your browser — files are never uploaded and never leave your device. (Repository name kept as `pdf-page-extractor`; it grew into a toolkit.)

**Live demo:** https://heijahid.github.io/pdf-page-extractor/

## Tools (browser, no install)
1. **Extract / Delete / Reorder pages** — keep only `1-17`, keep `8,13,9` in exactly that order (reorder), or remove `2,5-7` and keep the rest.
2. **Merge PDFs** — combine multiple PDFs in the order selected.
3. **Split PDF** — every page as its own PDF, or by ranges (`1-3; 4-6; 7-`), downloaded as a zip.
4. **Rotate pages** — 90°/180°/270°, all pages or selected pages.
5. **Images → PDF** — JPG/PNG images, one page each.
6. **PDF pages → Images** — render pages to PNGs (zip), adjustable quality.
7. **Crop pages** — cut margins (points) from all or selected pages.
8. **Add page numbers** — start number and position.
9. **Watermark** — diagonal text with adjustable opacity.
10. **Compress PDF** — re-renders pages as JPEGs at a chosen quality. Best for scanned/photo PDFs; text becomes image-only, so keep the original.
11. **Extract text (PDF → text)** — downloads a `.txt` with page markers, plus an on-page preview.
12. **Edit metadata** — title, author, subject, keywords (prefilled from the file).
13. **Flatten form fields** — makes fillable fields permanent (only if the PDF has form fields).

Built with [pdf-lib](https://pdf-lib.js.org/), [pdf.js](https://mozilla.github.io/pdf.js/) and JSZip via CDN.

**No artificial limit:** no MB or page cap anywhere. A 500-page or 200 MB PDF is accepted; the only real limit is your device's memory. Pages are processed in batches with progress, and memory failures produce a clear message instead of a silent crash.

Page spec (1-based): `3` · `1,3,7` · `5-8` · `1,3,5-8` · `-3` / `9-` (open ranges). Order preserved, duplicates allowed in keep mode.

## Honest limitations
- **Password protect / unlock:** not included — pdf-lib/pdf.js cannot encrypt a PDF or remove a password. Unlock protected PDFs with their password in a desktop reader first.
- **PDF → Word/Excel/PowerPoint:** not included and not faked; real conversion needs layout analysis/OCR. Use Extract text for the text content.
- **OCR** for scanned PDFs is not included; Extract text needs an existing text layer.
- **Compress** turns text into images (not selectable/searchable).
- Encrypted PDFs must be unlocked before other tools can read them.

## Python core / CLI
```bash
pip install pypdf Pillow
python pdf_extract.py input.pdf -p 1-17 -o extracted.pdf   # keep
python pdf_extract.py input.pdf -p 8,13,9 -o extracted.pdf # keep/reorder
python pdf_extract.py input.pdf --exclude 2,5-7 -o out.pdf # delete
```
Importable core functions: `parse_pages`, `parse_ranges`, `resolve_pages`, `extract`, `reorder`, `merge`, `split`, `rotate`, `crop`, `extract_text`, `set_metadata`, `images_to_pdf`.

## Tests
```bash
pip install pytest pypdf Pillow
pytest
```

MIT License.
