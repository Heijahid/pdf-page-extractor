#!/usr/bin/env python3
"""Extract selected pages from a PDF into a new PDF.

Page spec examples: 1,3,5-8   (1-based, inclusive ranges, order preserved,
duplicates allowed). Also supports open ranges: 5-  and  -3.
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

def extract(input_path, output_path, spec):
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        sys.exit("Install dependency first: pip install pypdf")
    reader=PdfReader(input_path)
    pages=parse_pages(spec,len(reader.pages))
    writer=PdfWriter()
    for p in pages: writer.add_page(reader.pages[p-1])
    with open(output_path,"wb") as f: writer.write(f)
    return pages

def main(argv=None):
    ap=argparse.ArgumentParser(description="Extract pages from a PDF")
    ap.add_argument("input"); ap.add_argument("-p","--pages",required=True,help="e.g. 1,3,5-8")
    ap.add_argument("-o","--output",default="extracted.pdf")
    a=ap.parse_args(argv)
    pages=extract(a.input,a.output,a.pages)
    print(f"Wrote {len(pages)} page(s) {pages} -> {a.output}")

if __name__=="__main__": main()
