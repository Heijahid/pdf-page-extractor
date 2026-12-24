#!/usr/bin/env python3
"""Extract selected pages from a PDF into a new PDF.

Two modes:
  Keep   --pages 1-17      keep only pages 1 to 17
         --pages 8,13,9    keep pages 8, 13, 9 in exactly that order
  Remove --exclude 2,5-7   drop those pages, keep the rest in original order

Page spec: 1-based, inclusive ranges, order preserved, duplicates allowed
in keep mode. Open ranges supported: 5-  and  -3.
"""
import argparse, sys

def parse_pages(spec, total):
    if total < 1: raise ValueError("PDF has no pages")
    pages=[]
    for part in str(spec).replace(" ","").split(","):
        if not part: continue
        if "-" in part:
            a,b=part.split("-",1)
            start=int(a) if a else 1
            end=int(b) if b else total
            if start>end: raise ValueError(f"Invalid range {part}: start > end")
            pages.extend(range(start,end+1))
        else:
            pages.append(int(part))
    if not pages: raise ValueError("No pages specified")
    bad=[p for p in pages if p<1 or p>total]
    if bad: raise ValueError(f"Page(s) out of range 1-{total}: {bad}")
    return pages

def resolve_pages(spec, total, exclude=False):
    """Return final 1-based page list. Keep: spec order. Remove: all except spec, original order."""
    chosen=parse_pages(spec,total)
    if not exclude: return chosen
    drop=set(chosen)
    pages=[p for p in range(1,total+1) if p not in drop]
    if not pages: raise ValueError("Removing those pages leaves an empty PDF")
    return pages

def extract(input_path, output_path, spec, exclude=False):
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        sys.exit("Install dependency first: pip install pypdf")
    reader=PdfReader(input_path)
    pages=resolve_pages(spec,len(reader.pages),exclude=exclude)
    writer=PdfWriter()
    for p in pages: writer.add_page(reader.pages[p-1])
    with open(output_path,"wb") as f: writer.write(f)
    return pages

def main(argv=None):
    ap=argparse.ArgumentParser(description="Extract pages from a PDF")
    ap.add_argument("input")
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument("-p","--pages",help="keep only these pages, e.g. 1-17 or 8,13,9")
    g.add_argument("--exclude",help="remove these pages, keep the rest, e.g. 2,5-7")
    ap.add_argument("-o","--output",default="extracted.pdf")
    a=ap.parse_args(argv)
    try:
        pages=extract(a.input,a.output,a.pages or a.exclude,exclude=bool(a.exclude))
    except MemoryError:
        sys.exit("Out of memory processing this PDF. Try fewer pages at a time or a machine with more RAM. (No size/page limit is imposed by this tool.)")
    print(f"Wrote {len(pages)} page(s) {pages} -> {a.output}")

if __name__=="__main__": main()

# --- PDF toolkit core (merge / split / rotate / reorder / images) ---
def parse_ranges(spec, total):
    """'1-3; 4-6; 7-' -> [[1,2,3],[4,5,6],[7,...]] for split-by-ranges."""
    groups=[g.strip() for g in str(spec).split(";") if g.strip()]
    if not groups: raise ValueError("Give at least one range, e.g. 1-3; 4-")
    return [parse_pages(g, total) for g in groups]

def _writer():
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        sys.exit("Install dependency first: pip install pypdf")
    return PdfReader, PdfWriter

def merge(input_paths, output_path):
    PdfReader, PdfWriter=_writer()
    if len(input_paths)<2: raise ValueError("Choose at least 2 PDFs to merge")
    writer=PdfWriter(); total=0
    for path in input_paths:
        reader=PdfReader(path)
        for page in reader.pages: writer.add_page(page); total+=1
    with open(output_path,"wb") as f: writer.write(f)
    return total

def split(input_path, out_dir, spec=None):
    """Split into one PDF per page (spec None) or per ;-separated range. Returns file paths."""
    import os
    PdfReader, PdfWriter=_writer()
    reader=PdfReader(input_path); total=len(reader.pages)
    groups=[[i] for i in range(1,total+1)] if not spec else parse_ranges(spec,total)
    os.makedirs(out_dir,exist_ok=True)
    stem=os.path.splitext(os.path.basename(input_path))[0]; written=[]
    for group in groups:
        writer=PdfWriter()
        for p in group: writer.add_page(reader.pages[p-1])
        label=f"page-{group[0]}" if len(group)==1 else f"pages-{group[0]}-{group[-1]}"
        path=os.path.join(out_dir,f"{stem}-{label}.pdf")
        with open(path,"wb") as f: writer.write(f)
        written.append(path)
    return written

def rotate(input_path, output_path, angle=90, spec=None):
    if angle%90: raise ValueError("Angle must be a multiple of 90")
    PdfReader, PdfWriter=_writer()
    reader=PdfReader(input_path); total=len(reader.pages)
    pages=parse_pages(spec,total) if spec else list(range(1,total+1))
    writer=PdfWriter()
    for i,page in enumerate(reader.pages,1):
        if i in set(pages): page.rotate(angle)
        writer.add_page(page)
    with open(output_path,"wb") as f: writer.write(f)
    return pages

def reorder(input_path, output_path, spec):
    """Reorder = keep pages in the exact order listed, e.g. 3,1,2."""
    return extract(input_path, output_path, spec)

def images_to_pdf(image_paths, output_path):
    try:
        from PIL import Image
    except ImportError:
        sys.exit("Install dependency first: pip install Pillow")
    if not image_paths: raise ValueError("Choose at least one image")
    imgs=[Image.open(p).convert("RGB") for p in image_paths]
    imgs[0].save(output_path,save_all=True,append_images=imgs[1:])
    return len(imgs)

def crop(input_path, output_path, margins=(36,36,36,36), spec=None):
    """Crop margins (left,right,top,bottom) in points."""
    PdfReader, PdfWriter=_writer()
    reader=PdfReader(input_path); total=len(reader.pages)
    pages=set(parse_pages(spec,total)) if spec else set(range(1,total+1))
    left,right,top,bottom=margins; writer=PdfWriter()
    for i,page in enumerate(reader.pages,1):
        if i in pages:
            box=page.mediabox; w=float(box.width); h=float(box.height)
            if left+right>=w or top+bottom>=h: raise ValueError(f"Margins too large for page {i}")
            page.cropbox.lower_left=(float(box.left)+left,float(box.bottom)+bottom)
            page.cropbox.upper_right=(float(box.right)-right,float(box.top)-top)
            page.mediabox.lower_left=page.cropbox.lower_left
            page.mediabox.upper_right=page.cropbox.upper_right
        writer.add_page(page)
    with open(output_path,"wb") as f: writer.write(f)
    return sorted(pages)

def extract_text(input_path):
    PdfReader,_=_writer(); reader=PdfReader(input_path)
    return "\n".join(f"--- Page {i} ---\n{(p.extract_text() or '').strip()}" for i,p in enumerate(reader.pages,1))

def set_metadata(input_path, output_path, title=None, author=None, subject=None, keywords=None):
    PdfReader, PdfWriter=_writer()
    reader=PdfReader(input_path); writer=PdfWriter()
    for page in reader.pages: writer.add_page(page)
    meta={}
    if title is not None: meta["/Title"]=title
    if author is not None: meta["/Author"]=author
    if subject is not None: meta["/Subject"]=subject
    if keywords is not None: meta["/Keywords"]=keywords
    writer.add_metadata(meta)
    with open(output_path,"wb") as f: writer.write(f)
    return meta
