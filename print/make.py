"""Делает QR и бирку для печати.  pip install segno
python3 print/make.py https://адрес-сайта/"""
import sys, pathlib, segno
url = sys.argv[1]
d = pathlib.Path(__file__).parent
q = segno.make(url, error="q", micro=False)
q.save(d / "qr.svg", border=4, scale=10, dark="#2b1a33", light="#fff")
q.save(d / "qr.png", border=4, scale=30, dark="#2b1a33", light="#fff")
tag = lambda w: f'''<section style="width:{w}mm"><h1>Виктория</h1><img src="qr.svg" alt="QR"><p>Наведи камеру,<br>когда захочется</p></section>'''
(d / "tag.html").write_text(f'''<!DOCTYPE html><meta charset="utf-8"><title>Бирка с QR</title>
<style>@page{{size:A4;margin:15mm}}body{{margin:0;display:flex;gap:10mm;align-items:flex-start;color:#2b1a33;font-family:Georgia,"DejaVu Serif",serif}}
section{{border:.3mm dashed #aaa;padding:4mm;text-align:center;box-sizing:border-box}}h1{{font-size:15pt;font-weight:400;margin:0}}p{{font-size:10pt;margin:0}}img{{width:100%;display:block}}</style>
{tag(40)}{tag(50)}{tag(65)}''', encoding="utf-8")
