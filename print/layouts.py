"""Макеты под гравировку и фотопечать: python3 layouts.py https://адрес/ (нужны segno и playwright для PDF/PNG)"""
import sys, pathlib, segno
d = pathlib.Path(__file__).parent; q = segno.make(sys.argv[1], error='q', micro=False); m = [list(r) for r in q.matrix]; n = len(m)
def qr(x, y, s, c):  # слитные строки, без щелей между модулями
    u = s/n; p = ''
    for j, r in enumerate(m):
        i = 0
        while i < n:
            if r[i]:
                k = i
                while k < n and r[k]: k += 1
                p += f'M{x+i*u:.3f} {y+j*u:.3f}h{(k-i)*u:.3f}v{u:.3f}h{-(k-i)*u:.3f}z'; i = k
            else: i += 1
    return f'<path d="{p}" fill="{c}" shape-rendering="crispEdges"/>'
F = 'font-family="Yeseva One,Georgia,serif" text-anchor="middle"'
# домик 70x100 мм: красная линия = рез, чёрное = гравировка
house = f'''<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="100mm" viewBox="0 0 70 100">
<path d="M35 2 47 13V6h8v14.4L68 32v63a3 3 0 0 1-3 3H5a3 3 0 0 1-3-3V32z" fill="none" stroke="#f00" stroke-width=".2"/>
<circle cx="35" cy="12" r="2" fill="none" stroke="#f00" stroke-width=".2"/>
<path d="M6.500 33.500 35 8.300M63.500 33.500 35 8.300" stroke="#000" stroke-width="0" fill="none"/>
<g stroke="#000" stroke-width=".7" stroke-linecap="round" fill="none"><path d="M35 17v9M31.100 19.250l7.800 4.500M31.100 23.750l7.800-4.500M33.500 18l1.500 1.500 1.500-1.500M33.500 25l1.500-1.500 1.500 1.500"/></g>
<text x="35" y="35" {F} font-size="6.4">Виктория</text>{qr(12, 39, 46, '#000')}
<text x="35" y="92" {F} font-size="3.900">Загляни, когда захочется</text></svg>'''.replace('<path d="M6.500 33.500 35 8.300M63.500 33.500 35 8.300" stroke="#000" stroke-width="0" fill="none"/>\n', '')
(d/'house-engrave.svg').write_text(house, encoding='utf-8')
# открытка 10x15 см
card = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="100mm" height="150mm" viewBox="0 0 100 150">
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#152a52"/><stop offset="1" stop-color="#152a52" stop-opacity="0"/></linearGradient><linearGradient id="b" x2="0" y2="1"><stop stop-color="#c3cfe6" stop-opacity="0"/><stop offset="1" stop-color="#10224a"/></linearGradient></defs>
<rect width="100" height="150" fill="#10224a"/><image href="../media/out.jpg" x="0" y="-24" width="100" height="177.800"/>
<rect width="100" height="34" fill="url(#g)"/><rect y="96" width="100" height="54" fill="url(#b)"/>
<text x="50" y="10" {F} font-size="7.500" fill="#fff">С наступающим,</text><text x="50" y="18.500" {F} font-size="7.500" fill="#fff">Виктория!</text>
<rect x="34" y="106" width="32" height="32" rx="2.500" fill="#fff"/>{qr(37.5, 109.5, 25, '#10224a')}
<text x="50" y="145" {F} font-size="4.300" fill="#fff">Загляни в окно</text></svg>'''
page = lambda b, w, h: f'<!DOCTYPE html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Yeseva+One&display=block" rel="stylesheet"><style>@page{{size:{w}mm {h}mm;margin:0}}body{{margin:0}}svg{{display:block}}</style>{b}'
(d/'card.html').write_text(page(card, 100, 150), encoding='utf-8'); (d/'house-engrave.html').write_text(page(house, 70, 100), encoding='utf-8')
