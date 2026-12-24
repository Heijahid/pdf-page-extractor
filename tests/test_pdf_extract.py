import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
import pytest
from pdf_extract import parse_pages, extract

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
