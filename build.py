"""Собирает весь сайт в один файл: python3 build.py КУДА.html"""
import base64, sys
b = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
s = open('index.html').read()
for f in ('out', 'far'): s = s.replace(f'src="media/{f}.jpg"', f'src="data:image/jpeg;base64,{b(f"media/{f}.jpg")}"')
V = ('fly', 'dim', 'lit')
for v in V: s = s.replace(f' src="media/{v}.mp4"', '')
load = '<script>{const V={' + ','.join(f'{v}:"{b(f"media/{v}.mp4")}"' for v in V) + "};for(const k in V){const s=atob(V[k]),a=new Uint8Array(s.length);for(let i=0;i<a.length;i++)a[i]=s.charCodeAt(i);document.getElementById(k).src=URL.createObjectURL(new Blob([a],{type:'video/mp4'}))}}</script>"
s = s.replace('<script src="content.js"></script>', load + '<script>' + open('content.js').read() + '</script>'); assert 'media/' not in s
open(sys.argv[1], 'w').write(s)
