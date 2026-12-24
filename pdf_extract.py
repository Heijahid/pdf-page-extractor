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
