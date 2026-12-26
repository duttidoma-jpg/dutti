"""Свечение, лучи и цвет поверх кадров: python3 grade.py ОТКУДА КУДА"""
import cv2, numpy as np, json, sys, pathlib
from multiprocessing import Pool
A, B = map(pathlib.Path, sys.argv[1:3]); B.mkdir(exist_ok=True, parents=True)
def rays(m, c, n=36, L=.55):   # радиальное размытие яркого от источника
    h, w = m.shape[:2]; o = np.zeros_like(m)
    for i in range(n):
        k = 1+L*i/n; o += cv2.warpAffine(m, np.float32([[k, 0, c[0]*(1-k)], [0, k, c[1]*(1-k)]]), (w, h))*(1-i/n)
    return o/n*2
def one(f):
    x = (cv2.imread(str(f)).astype(np.float32)/255)**2.2; h, w = x.shape[:2]; J = json.load(open(f.with_suffix('.json')))
    lum = x.max(2, keepdims=True); sat = lum-x.min(2, keepdims=True); warm = np.clip((x[..., 2:]-x[..., :1])*2.2, 0, 1)
    hot = x*np.clip((lum-.42)/.4, 0, 1)*(.25+.75*np.maximum(warm, np.clip(sat*3, 0, 1)))
    y = x.copy()
    for s, k in ((.006, .5), (.02, .34), (.06, .24)): y += cv2.GaussianBlur(hot, (0, 0), s*w)*k
    sh = cv2.resize(hot, (w//2, h//2))
    for k, a, L in (('win', .5, .5), ('fire', .2, .8), ('moon', .5, .5)):
        u, v, z = J[k]
        if k == 'win': a *= np.clip((z-3)/5, 0, 1)
        if k == 'fire': a *= np.clip((9-z)/4, 0, 1)
        if z > 0 and -.1 < u < 1.1 and -.1 < v < 1.1 and a > 0:
            c = (u*w/2, (1-v)*h/2); r = np.hypot(*np.meshgrid(np.arange(w//2)-c[0], np.arange(h//2)-c[1]))/(w/2); near = np.exp(-(r/(.3 if k != 'moon' else .1))**2)[..., None].astype(np.float32)
            y += cv2.resize(cv2.GaussianBlur(rays(sh*near, c, L=L), (0, 0), 1.2), (w, h))*a
            if k == 'moon': y += cv2.resize((np.exp(-(r/.09)**1.1)*.11).astype(np.float32), (w, h))[..., None]*np.float32([1, .8, .62])*(x[..., :1] > x[..., 2:]*1.25)
    g = y.mean(2, keepdims=True); y = np.clip(g+(y-g)*1.12, 0, None); y = np.where(y > .7, .7+.3*(1-np.exp(-(y-.7)/.3)), y)   # мягкий свет в белом
    yy, xx = np.mgrid[-1:1:h*1j, -1:1:w*1j]; y *= (1-.17*np.clip(xx**2*.6+yy**2*.7, 0, 1))[..., None]
    cv2.imwrite(str(B/f.name), np.clip(y**(1/2.2)*255, 0, 255).astype(np.uint8))
if __name__ == '__main__':
    with Pool(4) as p: p.map(one, sorted(A.glob('*.png')))
