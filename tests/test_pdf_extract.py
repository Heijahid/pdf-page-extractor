import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
import pytest
from pdf_extract import parse_pages, extract, resolve_pages

def test_single_and_range(): assert parse_pages("1,3,5-8",10)==[1,3,5,6,7,8]
def test_spaces(): assert parse_pages(" 2 , 4 - 6 ",10)==[2,4,5,6]
def test_open_ranges(): assert parse_pages("-2,9-",10)==[1,2,9,10]
def test_order_and_dupes(): assert parse_pages("3,1,3",5)==[3,1,3]
def test_out_of_range():
    with pytest.raises(ValueError): parse_pages("11",10)
def test_bad_range():
    with pytest.raises(ValueError): parse_pages("8-5",10)
def test_empty():
    with pytest.raises(ValueError): parse_pages("",10)

def test_extract_roundtrip(tmp_path):
    pypdf=pytest.importorskip("pypdf")
    from pypdf import PdfWriter, PdfReader
    src=tmp_path/"in.pdf"; w=PdfWriter()
    for _ in range(6): w.add_blank_page(200,200)
    with open(src,"wb") as f: w.write(f)
    out=tmp_path/"out.pdf"
    assert extract(str(src),str(out),"2,4-5")==[2,4,5]
    assert len(PdfReader(str(out)).pages)==3


def test_keep_range_and_order():
    assert resolve_pages("1-17",20)==list(range(1,18))
    assert resolve_pages("8,13,9",20)==[8,13,9]

def test_remove_mode():
    assert resolve_pages("2,5-7",10,exclude=True)==[1,3,4,8,9,10]
    assert resolve_pages("1-3",5,exclude=True)==[4,5]

def test_remove_all_fails():
    with pytest.raises(ValueError): resolve_pages("1-5",5,exclude=True)

def test_extract_exclude_roundtrip(tmp_path):
    pypdf=pytest.importorskip("pypdf")
    from pypdf import PdfWriter, PdfReader
    src=tmp_path/"in.pdf"; w=PdfWriter()
    for _ in range(6): w.add_blank_page(200,200)
    with open(src,"wb") as f: w.write(f)
    out=tmp_path/"out.pdf"
    assert extract(str(src),str(out),"2,4-5",exclude=True)==[1,3,6]
    assert len(PdfReader(str(out)).pages)==3


def test_large_many_pages(tmp_path):
    """No artificial page limit: 1000-page synthetic PDF, keep + remove."""
    pypdf=pytest.importorskip("pypdf")
    from pypdf import PdfWriter, PdfReader
    src=tmp_path/"big.pdf"; w=PdfWriter()
    for _ in range(1000): w.add_blank_page(200,200)
    with open(src,"wb") as f: w.write(f)
    out=tmp_path/"keep.pdf"
    assert extract(str(src),str(out),"1-500")==list(range(1,501))
    assert len(PdfReader(str(out)).pages)==500
    out2=tmp_path/"remove.pdf"
    pages=extract(str(src),str(out2),"1-999",exclude=True)
    assert pages==[1000] and len(PdfReader(str(out2)).pages)==1

from pdf_extract import merge, split, rotate, reorder, parse_ranges, crop, extract_text, set_metadata, images_to_pdf
def _make(tmp_path,name,n,w=200,h=300):
    from pypdf import PdfWriter
    p=tmp_path/name; wr=PdfWriter()
    for _ in range(n): wr.add_blank_page(w,h)
    with open(p,"wb") as f: wr.write(f)
    return str(p)
def test_parse_ranges(): assert parse_ranges("1-3; 4-6; 7-",8)==[[1,2,3],[4,5,6],[7,8]]
def test_merge_split_rotate_reorder(tmp_path):
    pytest.importorskip("pypdf"); from pypdf import PdfReader
    a=_make(tmp_path,"a.pdf",3); b=_make(tmp_path,"b.pdf",2)
    out=str(tmp_path/"m.pdf"); assert merge([a,b],out)==5 and len(PdfReader(out).pages)==5
    parts=split(out,str(tmp_path/"parts"),"1-2;3-5"); assert [len(PdfReader(p).pages) for p in parts]==[2,3]
    each=split(a,str(tmp_path/"each")); assert len(each)==3
    r=str(tmp_path/"r.pdf"); rotate(a,r,90,"2")
    assert [int(p.rotation) for p in PdfReader(r).pages]==[0,90,0]
    o=str(tmp_path/"o.pdf"); assert reorder(a,o,"3,1")==[3,1] and len(PdfReader(o).pages)==2
def test_crop_metadata_text(tmp_path):
    pytest.importorskip("pypdf"); from pypdf import PdfReader
    a=_make(tmp_path,"a.pdf",2)
    c=str(tmp_path/"c.pdf"); crop(a,c,(10,10,20,20))
    box=PdfReader(c).pages[0].mediabox; assert float(box.width)==180 and float(box.height)==260
    m=str(tmp_path/"md.pdf"); set_metadata(a,m,title="T",author="A")
    md=PdfReader(m).metadata; assert md.title=="T" and md.author=="A"
    assert "--- Page 1 ---" in extract_text(a)
def test_images_to_pdf(tmp_path):
    pytest.importorskip("PIL"); pytest.importorskip("pypdf")
    from PIL import Image; from pypdf import PdfReader
    paths=[]
    for i in range(2):
        p=tmp_path/f"i{i}.png"; Image.new("RGB",(50,40),"white").save(p); paths.append(str(p))
    out=str(tmp_path/"imgs.pdf"); assert images_to_pdf(paths,out)==2 and len(PdfReader(out).pages)==2
