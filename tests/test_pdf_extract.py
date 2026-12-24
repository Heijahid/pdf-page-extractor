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
