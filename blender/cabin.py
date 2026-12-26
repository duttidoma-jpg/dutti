"""Домик в Blender: python cabin.py ПАПКА РЕЖИМ ШИРИНА СЭМПЛЫ [кадры]
Режимы: fly (пролёт в окно, FLY кадров), dim / lit (цикл у камина, LOOP кадров), far (домик вдали)."""
import bpy, math, random, sys, json
from mathutils import Vector, Matrix, noise
OUT, MODE, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FLY, LOOP = 60, 16
FR = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else range(FLY if MODE == 'fly' else LOOP)
R = random.Random(27); rnd = R.random; uni = R.uniform; pi = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

def mat(name, c, rough=.7, metal=0, emit=0, bump=0, scale=8, var=0, stretch=(1, 1, 1), sheen=0, per=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); c = (*[((int(c[i:i+2], 16)/255)**2.2) for i in (1, 3, 5)], 1)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if bump or var:
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 5
        l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], t.inputs['Vector'])
        if bump:
            bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
            l.new(t.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
        if var:
            r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
            r.color_ramp.elements[0].color = (*[x*(1-var) for x in c[:3]], 1); r.color_ramp.elements[1].color = (*[min(1, x*(1+var)) for x in c[:3]], 1)
            l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
    if per:
        oi = n.new('ShaderNodeObjectInfo'); hv = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1-per; mr.inputs[4].default_value = 1+per
        src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
        l.new(oi.outputs['Random'], mr.inputs[0]); l.new(mr.outputs[0], hv.inputs['Value'])
        if src: l.new(src, hv.inputs['Color'])
        else: hv.inputs['Color'].default_value = c
        l.new(hv.outputs[0], b.inputs['Base Color'])
        if var or bump:   # у каждой доски свой рисунок
            ad = n.new('ShaderNodeVectorMath'); sc_ = n.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = 40
            l.new(oi.outputs['Random'], sc_.inputs[0]); l.new(mp.outputs[0], ad.inputs[0]); l.new(sc_.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], t.inputs['Vector'])
    m.cycles.emission_sampling = 'NONE' if emit else 'AUTO'
    return m
snow = mat('snow', '#eef3fb', .75, bump=.25, scale=14)
log = mat('log', '#8f5a34', .7, bump=.7, scale=5, var=.45, stretch=(5, 5, .35), per=.22); cut = mat('cut', '#c08a56', .8, bump=.3, scale=30, var=.25, per=.15); dark = mat('dark', '#4b2c1c', .7, bump=.4, var=.3, stretch=(1, 6, 6))
plankV = mat('plankV', '#9a6238', .55, bump=.35, scale=5, var=.35, stretch=(5, 5, .4), per=.2); plankY = mat('plankY', '#8d5832', .55, bump=.35, scale=5, var=.35, stretch=(5, .4, 5), per=.2); floor = mat('floor', '#6d4326', .32, bump=.25, scale=5, var=.4, stretch=(5, .4, 5), per=.28)
white = mat('white', '#f2e6d2', .5); red = mat('red', '#a01c2c', .65, sheen=.4, bump=.15, scale=50); wool = mat('wool', '#b01524', .95, sheen=.7, bump=.8, scale=90, var=.3); green = mat('green', '#275c40', .7); cream = mat('cream', '#efe0c6', .8, sheen=.5, bump=.3, scale=60)
stones = [mat('st%d' % i, c, .85, bump=.6, scale=9, var=.2) for i, c in enumerate(['#8d8078', '#76695f', '#a1917f', '#685e5b'])]
needle = mat('needle', '#2c6a3c', .55, per=.35); needle2 = mat('needle2', '#24544a', .6, per=.4); bark = mat('bark', '#4a3325', .9)
gold = mat('gold', '#e0a43c', .25, 1); redb = mat('redb', '#b3182a', .15, .3); silver = mat('silver', '#dfe4ea', .2, .9)
orange = mat('orange', '#f06a00', .5, bump=.1, scale=60); fur = mat('fur', '#c8743a', .9, sheen=.6, scale=7, var=.45, stretch=(3, .6, .6)); furw = mat('furw', '#f3e2cc', .9, sheen=.6); black = mat('black', '#15110f', .9)
def flame_mat(name, stops, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); rp = N('ShaderNodeValToRGB'); em = N('ShaderNodeEmission'); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial')
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    hr = N('ShaderNodeMapRange'); hr.inputs[1].default_value = .45; hr.inputs[2].default_value = 1; hr.inputs[3].default_value = .9; hr.inputs[4].default_value = .12; ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'
    L(tc.outputs['Generated'], sp.inputs[0]); L(sp.outputs['Z'], rp.inputs[0]); L(sp.outputs['Z'], hr.inputs[0]); L(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = k
    L(lw.outputs['Facing'], iv.inputs[1]); L(iv.outputs[0], pw.inputs[0]); L(pw.outputs[0], ml.inputs[0]); L(hr.outputs[0], ml.inputs[1]); L(ml.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    e = rp.color_ramp.elements; e[0].color = (*stops[0], 1); e[1].color = (*stops[-1], 1)
    for i, c in enumerate(stops[1:-1]): e.new((i+1)/(len(stops)-1)).color = (*c, 1)
    m.cycles.emission_sampling = 'NONE'; return m
flameM = [flame_mat('fl0', [(1, .45, .06), (1, .27, .02), (1, .11, .005), (.7, .03, 0)], 1.7), flame_mat('fl1', [(1, .75, .3), (1, .6, .14), (1, .36, .04)], 2.4)]; sparkM = mat('spark', '#ff8a20', emit=6); ember = mat('ember', '#ff4a10', emit=1.5)
bulbs = [mat('b%d' % i, c, emit=1.5) for i, c in enumerate(['#ffc45a', '#ff4a38', '#ffc45a', '#5ab4ff', '#ffe0a0', '#58d878'])]
off = [mat('o%d' % i, c, .2) for i, c in enumerate(['#806a40', '#702a24'])]
warmE = mat('warmE', '#ffa840', emit=1.3)
warmW = flame_mat('ww', [(1, .5, .16), (1, .42, .11), (.8, .22, .04)], .95); warmW.node_tree.links.remove(next(k for k in warmW.node_tree.links if k.to_node.type == 'MIX_SHADER' and k.to_socket == k.to_node.inputs[0])); next(x for x in warmW.node_tree.nodes if x.type == 'MIX_SHADER').inputs[0].default_value = 1
blue = mat('blue', '#2a5a78', .6)

def obj(me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), sca=(1, 1, 1), smooth=False):
    o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = sca
    if m and not me.materials: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def mesh(v, f, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update(); return me
def box(w, d, h, m, x, y, z, rot=(0, 0, 0), bev=.015):
    v = [(sx*w/2, sy*d/2, sz*h/2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = obj(mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'box'), m, (x, y, z), rot)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, w/3, d/3, h/3); b.segments = 3
    return o
def lathe(prof, m, loc, n=28, rot=(0, 0, 0), sca=(1, 1, 1)):
    v = [(r*math.cos(2*pi*i/n), r*math.sin(2*pi*i/n), z) for r, z in prof for i in range(n)]
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(prof)-1)*n+i for i in range(n))]
    return obj(mesh(v, f, 'lathe'), m, loc, rot, sca, True)
def ball(r, m, x, y, z, s=(1, 1, 1), rot=(0, 0, 0)):
    return lathe([(max(.001, r*math.sin(pi*k/14)), -r*math.cos(pi*k/14)) for k in range(15)], m, (x, y, z), 24, rot, s)
def cyl(r, a, b, m, r2=None, n=16):
    a, b = Vector(a), Vector(b); L = (b-a).length; r2 = r if r2 is None else r2
    o = lathe([(r*.86, 0), (r, .02), (r2, L-.02), (r2*.86, L)], m, a, n); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b-a).to_track_quat('Z', 'Y')
    if m is log:   # спил с годовыми кольцами
        for q in (a, b): d = (b-a).normalized()*(-1 if q is a else 1); c = lathe([(r*.8, 0), (r*.8, .006)], cut, q, 16); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o

# ---------- земля
def gh(x, y):
    d = max(0, max(abs(x)-3.2, -y-.6, y-6)); k = min(1, d/3)
    h = k*(.35*noise.noise(Vector((x*.22, y*.22, 1)))+.10*noise.noise(Vector((x*.9, y*.9, 4))))
    h += .16*math.exp(-min(d, 9)*1.8)*(d > 0) + max(0, y-8)*.10 + max(0, abs(x)-6)*.10
    px = 1.55 + .35*math.sin(y*.5) - .06*(y+1); p = math.exp(-((x-px)/.45)**2) if y < 0 else 0
    return h - .15*p
N = 220; v = []; f = []
for j in range(N+1):
    for i in range(N+1):
        x = -26+52*i/N; y = -20+58*j/N; v.append((x, y, gh(x, y) - (.3 if abs(x) < 2.4 and .3 < y < 4.8 else 0)))
f = [(j*(N+1)+i, j*(N+1)+i+1, (j+1)*(N+1)+i+1, (j+1)*(N+1)+i) for j in range(N) for i in range(N)]
obj(mesh(v, f, 'ground'), snow, smooth=True)
for k in range(9):   # следы по тропинке
    y = -1.4-k*.75; x = 1.55+.35*math.sin(y*.5)-.06*(y+1)+(.13 if k % 2 else -.13)
    ball(.12, mat('step%d' % k, '#b9c9e2', .9), x, y, gh(x, y)+.0, (.75, 1.3, .12))

# ---------- сруб: x -2.6..2.6, y 0..5, окно x -1.75..0.45, z .75..2.45, дверь x .95..1.95
WX0, WX1, WZ0, WZ1 = -1.75, .45, .75, 2.4; HW, H, TOP = 2.6, 2.7, 5.0
r = .135
for k in range(11):
    z = .14+k*.25; e = .28
    segs = [(-HW-e, HW+e)]
    if WZ0-.05 < z < WZ1+.05: segs = [(-HW-e, WX0), (WX1, .95), (1.95, HW+e)]
    elif z < 2.35: segs = [(-HW-e, .95), (1.95, HW+e)]
    for a, b in segs: cyl(r, (a, 0, z), (b, 0, z), log)
    for s in (-1, 1): cyl(r, (s*HW, -e, z+.125), (s*HW, 5+e, z+.125), log)
for k in range(9):   # фронтон
    z = H+.12+k*.25; w = HW*(1-(z-H)/(TOP-H))-.02
    if w > .15: cyl(r, (-w, 0, z), (w, 0, z), log)
# окно-слуховое на фронтоне
box(.75, .3, .75, white, 0, -.08, 3.55); box(.6, .32, .6, warmW, 0, -.09, 3.55, bev=0); [box(.13, .02, .6, wool, sx_*.235, -.262, 3.55, (0, sx_*-.06, 0), .01) for sx_ in (-1, 1)]; box(.05, .36, .7, white, 0, -.09, 3.55); box(.7, .36, .05, white, 0, -.09, 3.55)
box(.9, .3, .07, snow, 0, -.2, 3.2, bev=.03)
box(2.3, .2, .34, dark, -.65, .04, .55, bev=0)
# внутренняя отделка
IY0, IY1 = .16, 4.85
pw = .17
def boards(n, f):
    for i in range(n): f(i)
boards(31, lambda i: box(pw-.006, .05, H, plankV, -HW+pw/2+i*pw, IY1, H/2, bev=.012))
for sd in (-1, 1): boards(29, lambda i: box(.05, pw-.006, H, plankV, sd*(HW-.17), .2+i*pw, H/2, bev=.012))
for a, b, c, d in [(-HW, WX0, 0, H), (WX1, HW, 0, H), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, H)]: box(b-a, .05, d-c, plankV, (a+b)/2, .15, (c+d)/2, bev=0)
box(5.2, 5, .04, dark, 0, 2.5, 0, bev=0)
for i in range(31):
    y0 = -.6-R.random()*1.6
    while y0 < 4.9: L_ = uni(1.3, 2.2); box(pw-.005, L_-.005, .05, floor, -HW+pw/2+i*pw, max(.12, y0)/2+min(4.9, y0+L_)/2, .035, bev=.006) if y0+L_ > .2 and y0 > .1 else (box(pw-.005, min(4.9, y0+L_)-.125, .05, floor, -HW+pw/2+i*pw, .06+min(4.9, y0+L_)/2, .035, bev=.006) if y0+L_ > .3 else None); y0 += L_
boards(31, lambda i: box(pw-.006, 4.9, .05, plankY, -HW+pw/2+i*pw, 2.5, H+.02, bev=.012))
box(5.2, .05, .14, dark, 0, 4.8, .12); box(5.2, .06, .1, dark, 0, 4.8, H-.06)
for y in (1.3, 2.7, 4.1): box(5.1, .2, .2, dark, 0, y, H-.1)
# крыша и снежная шапка
ov = .55
for s in (-1, 1):
    a = math.atan2(TOP-H, HW); L = math.hypot(HW, TOP-H)+ov; c = L/2-.0
    box(L, 6.3, .12, dark, s*math.cos(a)*c, 2.4, TOP+.12-math.sin(a)*c, (0, s*a, 0))
nu, nv = 120, 90; v = []
def rz(x): return TOP+.2-(TOP-H)/HW*math.sqrt(x*x+.03)
for lay in (1, 0):
    for j in range(nv+1):
        for i in range(nu+1):
            u = 2*i/nu-1; q = 2*j/nv-1; X = u*3.22; Y = 2.4+q*3.3
            t = (max(0, 1-abs(u)**14)*max(0, 1-abs(q)**22))**.5; lump = .48+.10*noise.noise(Vector((X*1.1, Y*.9, 2)))
            edge = .07*noise.noise(Vector((X*2, Y*2, 9)))
            v.append((X+edge*(abs(u) > .9), Y+edge*(abs(q) > .9), rz(X)+(t*lump if lay else -.05*t)))
n1 = (nu+1)*(nv+1); f = []
for j in range(nv):
    for i in range(nu):
        a = j*(nu+1)+i; f.append((a, a+1, a+nu+2, a+nu+1)); f.append((n1+a, n1+a+nu+1, n1+a+nu+2, n1+a+1))
obj(mesh(v, f, 'roofsnow'), snow, smooth=True)
ice = mat('ice', '#cfe4f8', .1)
for s in (-1, 1):
    for k in range(26): y = -.7+k*.24; L = uni(.08, .36); lathe([(.001, -L), (.022, -.02), (.02, 0)], ice, (s*3.13, y, rz(3.13)+.03), 8)
# труба
for k in range(11):
    for a in range(4):
        z = 3.5+k*.24; q = a*pi/2; box(.42, .2, .22, R.choice(stones), 1.5+math.cos(q)*.22, 1.0+math.sin(q)*.22, z, (0, 0, q+pi/2), .04)
box(.85, .85, .12, stones[3], 1.5, 1.0, 6.1, bev=.03); ball(.42, snow, 1.5, 1.0, 6.18, (1.05, 1.05, .3))
# дверь, венок, фонарь
box(1.12, .2, 2.3, white, 1.45, -.04, 1.2); box(.94, .24, 2.16, red, 1.45, -.06, 1.14, bev=.03)
for k in range(3): box(.02, .26, 2.1, dark, 1.21+k*.24, -.06, 1.14, bev=0)
ball(.045, gold, 1.14, -.22, 1.1); box(1.5, .8, .14, dark, 1.45, -.45, .1); box(1.3, .5, .06, snow, 1.55, -.55, .19, bev=.03)

# ---------- еловая ветка и ёлки
def branch(m, sn):
    v = []; f = []
    def nd(p, d, L):
        d = d.normalized(); s = d.cross(Vector((uni(-1, 1), uni(-1, 1), uni(-1, 1)))).normalized()*.0055; i = len(v)
        v.extend([p-s, p+s, p+d*L]); f.append((i, i+1, i+2))
    def twig(p, d, L, n):
        d = d.normalized(); q = d.to_track_quat('X', 'Z')
        for k in range(n):
            a = k*2.4; nd(p+d*L*k/n, q @ Vector((.75, math.cos(a), math.sin(a)*.8)), .075)
    twig(Vector(), Vector((1, 0, 0)), 1, 130)
    for k in range(20):
        t = .12+k/20*.84; s = 1 if k % 2 else -1; twig(Vector((t, 0, 0)), Vector((.75, s, uni(-.12, .1))), .42*(1-t*.72), 52)
    me = mesh(v, f, 'branch'); me.materials.append(m); 
    if sn:
        sm = []; 
        for k in range(16): t = .15+k/16*.85; sm.append((t, uni(-.13, .13)*(1.2-t)))
        me2 = bpy.data.meshes.new('bs'); vv = []; ff = []
        for (t, y) in sm:
            rr = uni(.05, .12)*(1.25-t*.6); b0 = len(vv)
            for j in range(7):
                for i in range(10): a = pi*j/6; vv.append((t+rr*1.4*math.sin(a)*math.cos(i*pi/5), y+rr*math.sin(a)*math.sin(i*pi/5), .035+rr*.42*math.cos(a)))
            for j in range(6):
                for i in range(10): ff.append((b0+j*10+i, b0+j*10+(i+1) % 10, b0+j*10+10+(i+1) % 10, b0+j*10+10+i))
        me2.from_pydata(vv, [], ff); me2.shade_smooth(); me2.materials.append(snow); return me, me2
    return me, None
brO = [branch(needle2, True) for _ in range(3)]; brI = [branch(needle, False) for _ in range(3)]
def tree(x, y, h, br, seed, dens=1., wid=.36, z=None):
    q = random.Random(seed); z = gh(x, y)-.1 if z is None else z
    cyl(h*.025, (x, y, z), (x, y, z+h*.97), bark, h*.004); lv = int(30*dens)
    for k in range(lv):
        t = k/(lv-1); L = h*wid*(1-t)**.85+h*.022; zz = z+h*(.10+.86*t)+q.uniform(-.012, .012)*h; nb = max(5, int((13-6*t)*dens**.5)); off0 = q.random()*6
        for i in range(nb):
            a = off0+2*pi*i/nb+q.uniform(-.2, .2); tilt = -.32+t*.75+max(0, t-.85)*4+q.uniform(-.16, .16); s = L*q.uniform(.72, 1.15)
            M = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-tilt, 4, 'Y') @ Matrix.Diagonal((s, max(s, h*.05), max(s*.9, h*.05), 1))
            for me in q.choice(br):
                if me: o = bpy.data.objects.new('br', me); col.objects.link(o); o.matrix_world = M
for i, (x, y, h) in enumerate([(-4.6, 1.5, 6.2), (-3.9, -2.6, 2.3), (4.9, 1.0, 5.4), (4.3, -2.2, 2.0), (-6.2, 5, 8), (6.6, 4.5, 8.2), (-3.4, 8.5, 9), (3.6, 9, 9.6), (.2, 10.5, 9.5), (-8, 9.5, 10), (8.3, 9.5, 10), (-6, 13, 11), (6, 13.5, 11), (-1.6, 14, 11), (2.2, 15, 11.5), (-10, 15, 12), (10, 15, 12), (-5.6, -5.4, 3.4), (5.3, -5.6, 3.0)]): tree(x, y, h, brO, i, 1 if y < 6 else .85)

# ---------- гирлянды снаружи
def lights(pts, ms, rr=.045):
    for i, p in enumerate(pts): ball(rr, ms[i % len(ms)], *p)
g = []
for s in (-1, 1):
    for k in range(15): t = (k+.3)/15; x = s*3.1*t; g.append((x, -.93, rz(x)-.17-.05*math.sin(k*pi/2)**2))
lights(g, bulbs, .036)
for s in (-1, 1):
    q_ = [p for p in g if p[0]*s > 0]
    for a, b in zip(q_, q_[1:]): cyl(.008, (a[0], a[1], a[2]+.045), (b[0], b[1], b[2]+.045), black, n=6)
cyl(.05, (-2.75, -2.1, -.1), (-2.75, -2.1, 1.35), dark); box(.24, .24, .32, warmE, -2.75, -2.1, 1.52, bev=.02)
for sx in (-1, 1):
    for sy in (-1, 1): box(.03, .03, .36, black, -2.75+sx*.125, -2.1+sy*.125, 1.52, bev=0)
ball(.24, snow, -2.75, -2.1, 1.72, (1, 1, .5))
# снеговик
sx, sy = 2.2, -2.7; sz = gh(sx, sy)
for rr, z in ((.46, .36), (.33, .98), (.23, 1.42)): ball(rr, snow, sx, sy, sz+z)
lathe([(.03, 0), (.002, .28)], orange, (sx-.05, sy-.21, sz+1.42), 10, (pi/2, 0, -.3))
for a in (-.1, .1): ball(.028, black, sx+a-.05, sy-.2, sz+1.5)
for z in (.85, 1.02): ball(.03, black, sx-.04, sy-.33, sz+z)
lathe([(.25, -.05), (.27, 0), (.25, .06)], red, (sx, sy, sz+1.23)); box(.13, .05, .4, red, sx+.13, sy-.3, sz+1.02, (.1, .1, 0))
lathe([(.32, 0), (.32, .03), (.2, .04), (.19, .3)], black, (sx, sy, sz+1.6), rot=(0, .12, 0))
for s in (-1, 1): cyl(.018, (sx+s*.28, sy, sz+1.05), (sx+s*.78, sy-.1, sz+1.35), bark, .01)
# поленница
for k in range(4):
    for i in range(6-k): cyl(.11, (-2.45+i*.0-.35, -.0, .1), (-2.45-.35, -.01, .1), log) if 0 else None

# ---------- венок
def wreath(x, y, z, rr):
    for i in range(60):
        a = i*2*pi/60; o = bpy.data.objects.new('w', brI[i % 3][0]); col.objects.link(o)
        o.matrix_world = Matrix.Translation((x+rr*math.cos(a), y, z+rr*math.sin(a))) @ Matrix.Rotation(-a-pi/2+uni(-.35, .35), 4, 'Y') @ Matrix.Diagonal((rr*1.1, rr*.8, rr*.9, 1))
    for i in range(9): a = i*2*pi/9; ball(rr*.13, (redb, gold)[i % 3 == 0], x+rr*math.cos(a), y-.07, z+rr*math.sin(a))
    for s in (-1, 1): ball(rr*.33, red, x+s*rr*.35, y-.1, z-rr, (1.2, .4, .7), (0, s*.4, 0))
wreath(1.45, -.24, 1.6, .24)

# ---------- окно: рама и створки
for w, h, x, z in [(WX1-WX0+.3, .16, (WX0+WX1)/2, WZ1+.05), (.16, WZ1-WZ0+.1, WX0-.04, (WZ0+WZ1)/2), (.16, WZ1-WZ0+.1, WX1+.04, (WZ0+WZ1)/2)]: box(w, .42, h, white, x, 0, z, bev=.03)
box(WX1-WX0+.5, .62, .1, white, (WX0+WX1)/2, -.05, WZ0-.05, bev=.03)
for i in range(12): ball(.13, snow, WX0-.05+i*.21, -.27, WZ0+.02, (1.3, 1, uni(.4, .75)))
for i in range(12): ball(.1, snow, WX0-.05+i*.21, -.2, WZ1+.14, (1.4, 1, uni(.4, .7)))
glass = bpy.data.materials.new('glass'); glass.use_nodes = True; gn = glass.node_tree; gn.nodes.clear()
o_ = gn.nodes.new('ShaderNodeOutputMaterial'); mx = gn.nodes.new('ShaderNodeMixShader'); tr = gn.nodes.new('ShaderNodeBsdfTransparent'); gl = gn.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .03
mx.inputs[0].default_value = .07; gn.links.new(tr.outputs[0], mx.inputs[1]); gn.links.new(gl.outputs[0], mx.inputs[2]); gn.links.new(mx.outputs[0], o_.inputs[0])
sashes = []
for s, hx in ((1, WX0+.05), (-1, WX1-.05)):
    e = bpy.data.objects.new('sash', None); col.objects.link(e); e.location = (hx, -.17, 0); w = (WX1-WX0-.1)/2-.005; h = WZ1-WZ0-.06; zc = (WZ0+WZ1)/2
    for bw, bh, x, z in [(w, .08, w/2, zc-h/2+.04), (w, .08, w/2, zc+h/2-.04), (.08, h, .04, zc), (.08, h, w-.04, zc), (.035, h, w/2, zc), (w, .035, w/2, zc+.12)]:
        b = box(bw, .06, bh, white, s*x, 0, z, bev=.01); b.parent = e
    b = box(w-.05, .008, h-.05, glass, s*w/2, 0, zc, bev=0); b.parent = e; sashes.append((e, s))

# ---------- комната: камин
fx = .15; fy = 4.55
def stone_wall(x0, x1, z0, z1, y, hole=None):
    z = z0
    while z < z1-.03:
        hh = uni(.15, .22); hh = min(hh, z1-z); x = x0
        while x < x1-.02:
            w = min(uni(.2, .42), x1-x); w = w if x1-x-w > .1 else x1-x; cx = x+w/2; cz = z+hh/2
            if not (hole and hole[0] < cx < hole[1] and cz < hole[2]): box(w-.015, .42+uni(0, .07), hh-.015, R.choice(stones), cx, y, cz, bev=.035)
            x += w
        z += hh
box(.42, .55, 1.15, stones[3], fx-.68, fy, .57, bev=.02); box(.42, .55, 1.15, stones[3], fx+.68, fy, .57, bev=.02)
stone_wall(fx-.92, fx-.46, .05, .95, fy-.12); stone_wall(fx+.46, fx+.92, .05, .95, fy-.12); stone_wall(fx-.92, fx+.92, .95, 1.25, fy-.12); stone_wall(fx-.62, fx+.62, 1.36, H, fy+.05)
box(.95, .05, 1, black, fx, 4.8, .5, bev=0); box(2.1, .62, .12, dark, fx, fy-.17, 1.32, bev=.03); box(2.0, .75, .09, stones[1], fx, fy-.42, .07, bev=.03)
for i, (dx, dz, a) in enumerate([(-.12, .15, .25), (.14, .15, -.25), (0, .27, .1)]): cyl(.07, (fx+dx-.3, fy-.05-a*.3, dz), (fx+dx+.3, fy-.05+a*.3, dz), bark)
for i in range(16): ball(uni(.03, .055), ember, fx+uni(-.3, .3), fy+uni(-.2, .1), .1)
flames = []
for i in range(34):
    big = i < 20; h = uni(.26, .6) if big else uni(.16, .34); w = uni(.05, .095) if big else uni(.03, .05)
    n = 10; v = []; prof = [(.35, 0), (.9, .12), (1, .28), (.75, .5), (.42, .72), (.16, .9), (.01, 1)]
    for rr, t in prof:
        for k in range(n): v.append((rr*w*math.cos(2*pi*k/n), rr*w*math.sin(2*pi*k/n), t*h))
    f = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(6) for k in range(n)]
    o = obj(mesh(v, f, 'flame'), flameM[0 if big else 1], (fx+uni(-.27, .27) if big else fx+uni(-.2, .2), fy-.02+(0 if big else -.1)+uni(-.05, .05), .2), smooth=True); flames.append((o, [p.co.copy() for p in o.data.vertices], h, uni(0, 6)))
for i in range(26): ball(uni(.003, .007), sparkM, fx+uni(-.3, .3), fy-.15+uni(-.1, .1), uni(.45, .95))
# полка: ветки, свечи, носки
for i in range(34):
    o = bpy.data.objects.new('mg', brI[i % 3][0]); col.objects.link(o); s = 1 if i % 2 else -1
    o.matrix_world = Matrix.Translation((fx+(i-16.5)*.06, fy-.36, 1.42)) @ Matrix.Rotation(uni(-.4, .4)+(pi if s < 0 else 0), 4, 'Z') @ Matrix.Rotation(uni(.05, .3), 4, 'Y') @ Matrix.Scale(.38, 4)
for i in range(7): ball(.032, (redb, gold)[i % 2], fx-.8+i*.27, fy-.46, 1.42)
ml_ = [ball(.013, bulbs[(0, 4)[i % 2]], fx-.95+i*.1, fy-.5+.03*math.sin(i*2.3), 1.4+.025*math.sin(i*1.7)) for i in range(20)]
cands = [(fx-.85, .26), (fx-.68, .17), (fx+.82, .22)]
for x, h in cands: cyl(.04, (x, fy-.2, 1.38), (x, fy-.2, 1.38+h), cream); ball(.018, bulbs[4], x, fy-.2, 1.38+h+.045, (1, 1, 2.2))
for x, m in ((fx-.72, red), (fx+.72, green)): box(.15, .07, .3, m, x, fy-.52, 1.08, bev=.03); box(.24, .08, .13, m, x-.05, fy-.52, .9, bev=.05); box(.18, .1, .08, cream, x, fy-.52, 1.24, bev=.03)
wreath(fx, fy-.25, 1.98, .24)
# ёлка в углу
tx, ty, th = -1.42, 3.75, 2.15
tree(tx, ty, th, brI, 5, 1.35, .30, .1); lathe([(.17, 0), (.22, .28), (.24, .3)], red, (tx, ty, .06))
bul = []
for i in range(120):
    t = i/120; a = i*.62; rr = th*(.30*(1-t)**.85+.035)*.93; bul.append(ball(.017, off[0], tx+rr*math.cos(a), ty+rr*math.sin(a), .1+th*(.10+.86*t)-.03))
for i in range(38):
    t = i/40; a = i*2.4+.4; rr = th*(.30*(1-t)**.85+.035)*.95; ball(.042, (redb, gold, silver, redb)[i % 4], tx+rr*math.cos(a), ty+rr*math.sin(a), .1+th*(.09+.84*t)-.07)
sv = []; 
for yy in (-.02, .02):
    for i in range(10): rr = .055 if i % 2 else .13; sv.append((rr*math.sin(i*pi/5), yy, rr*math.cos(i*pi/5)))
star = obj(mesh(sv+[(0, -.045, 0), (0, .045, 0)], [(20, (i+1) % 10, i) for i in range(10)]+[(21, 10+i, 10+(i+1) % 10) for i in range(10)]+[(i, (i+1) % 10, 10+(i+1) % 10, 10+i) for i in range(10)], 'star'), gold, (tx, ty, .1+th+.06))
def gift(x, y, w, h, m, rb, a):
    box(w, w, h, m, x, y, .07+h/2, (0, 0, a)); box(w+.012, .05, h+.012, rb, x, y, .07+h/2, (0, 0, a), .005); box(.05, w+.012, h+.012, rb, x, y, .07+h/2, (0, 0, a), .005)
    for s in (-1, 1): ball(.06, rb, x+s*.05*math.cos(a), y+s*.05*math.sin(a), .07+h+.03, (1.2, .5, .6), (0, s*.5, a))
gift(-1.0, 3.1, .34, .26, red, gold, .3); gift(-1.55, 2.95, .3, .36, blue, cream, -.3); gift(-1.2, 2.72, .22, .16, cream, redb, .6); gift(-.78, 3.55, .24, .34, green, gold, .1)
# ковёр, кот, кресло, столик
lathe([(1.15, 0), (1.15, .025), (.95, .03)], wool, (.1, 2.9, .06), 64); lathe([(.98, 0), (.98, .031)], cream, (.1, 2.9, .06), 64); lathe([(.86, 0), (.86, .036)], wool, (.1, 2.9, .06), 64)
cx, cy = .02, 3.25
ball(.23, fur, cx, cy, .2, (1.3, .95, .62)); ball(.125, fur, cx-.25, cy-.12, .22, (1, .95, .85))
for a in (-.065, .065): lathe([(.045, 0), (.004, .085)], fur, (cx-.25+a, cy-.12, .3), 8, (0, a*3, 0))
for k in range(16): a = -.6-k*.15; ball(.045, fur, cx+.36*math.cos(a), cy+.27*math.sin(a), .12)
def fuzz(c, sz, n, m, L=.045):
    v = []; f = []
    for _ in range(n):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        if d.z < -.55: continue
        p = Vector((c[0]+d.x*sz[0], c[1]+d.y*sz[1], c[2]+d.z*sz[2])); t = (d+Vector((.7, .15, -.35))+Vector((uni(-.3, .3), uni(-.3, .3), uni(-.3, .3)))).normalized(); w = t.cross(Vector((uni(-1, 1), uni(-1, 1), 1))).normalized()*.0022; i = len(v)
        v += [p-w, p+w, p+t*L*uni(.6, 1.2)]; f.append((i, i+1, i+2))
    obj(mesh(v, f, 'fuzz'), m)
fuzz((cx, cy, .2), (.297, .217, .141), 26000, fur); fuzz((cx-.25, cy-.12, .22), (.124, .118, .105), 9000, fur, .03)
for k in range(16): a = -.6-k*.15; fuzz((cx+.36*math.cos(a), cy+.27*math.sin(a), .12), (.044, .044, .044), 1300, fur if k < 13 else furw, .035)
ball(.052, furw, cx-.285, cy-.225, .195, (1.15, .7, .7)); ball(.012, redb, cx-.29, cy-.262, .212)
for a in (-.055, .035): ball(.02, black, cx-.265+a, cy-.235, .245, (1.25, .3, .22), (0, .25 if a < 0 else -.25, 0))
for k in range(28):   # орнамент на ковре
    a = k*2*pi/28; box(.075, .075, .012, cream, .1+.66*math.cos(a), 2.9+.66*math.sin(a), .096, (0, 0, a+pi/4), .004); box(.03, .1, .012, green, .1+1.05*math.cos(a), 2.9+1.05*math.sin(a), .09, (0, 0, a), .004)
ax, ay, aa = 1.0, 2.35, .75
def ab(w, d, h, m, x, y, z, b, tilt=0):
    p = Matrix.Rotation(aa, 3, 'Z') @ Vector((x, y, 0)); return box(w, d, h, m, ax+p.x, ay+p.y, z, (tilt, 0, aa), b)
arm = mat('arm', '#8f3a34', .9, sheen=.6, bump=.2, scale=70)
ab(.72, .72, .26, arm, 0, 0, .3, .1); ab(.74, .2, .85, arm, 0, -.33, .68, .1, .12)
for s in (-1, 1): ab(.18, .72, .48, arm, s*.4, 0, .4, .09)
ab(.42, .14, .4, cream, .02, -.14, .62, .07, .3); ab(.3, .78, .03, cream, .38, 0, .66, .014)
lathe([(.2, 0), (.2, .03), (.03, .04), (.03, .42), (.23, .43), (.23, .46)], dark, (-.98, 1.85, .06)); lathe([(.09, 0), (.15, .07), (.14, .075), (.08, .015)], white, (-1.02, 1.88, .52))
for x, y, z in ((-.055, -.03, .60), (.055, -.03, .60), (0, .06, .60), (0, 0, .685)): ball(.055, orange, -1.02+x, 1.88+y, z, (1, 1, .88))
lathe([(.035, 0), (.042, .09), (.036, .09), (.03, .02)], red, (-.84, 1.77, .52))
# картина и лампа
box(.5, .04, .4, dark, 1.75, 4.8, 1.75); box(.42, .05, .32, blue, 1.75, 4.79, 1.75)

# ---------- свет
def light(t, e, c, loc, size=.1, rot=(0, 0, 0)):
    d = bpy.data.lights.new('l', t); d.energy = e; d.color = c
    if t == 'AREA': d.size = size
    elif t == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('l', d); col.objects.link(o); o.location = loc; o.rotation_euler = rot; o.visible_camera = o.visible_glossy = o.visible_transmission = False; return d
warm = (1, .60, .28)
light('SUN', .8, (.50, .68, 1), (0, 0, 9), .05, (math.radians(48), 0, math.radians(-38)))
fire = light('POINT', 62, (1, .42, .13), (fx, fy-.5, .5), .16)
light('AREA', 55, (1, .66, .36), (-.2, 2.1, H-.25), 1.3)
spill = light('AREA', 210, (1, .47, .15), ((WX0+WX1)/2, 1.5, 2.45), .14, (Vector((-.5, -3.6, 0))-Vector(((WX0+WX1)/2, 1.5, 2.45))).to_track_quat('-Z', 'Y').to_euler()); spill.spread = math.radians(110)
light('POINT', 40, warm, (-2.75, -2.35, 1.5), .1); light('POINT', 22, warm, (1.45, -1.1, 2.3), .2)
for x, h in cands: light('POINT', 1.2, warm, (x, fy-.3, 1.38+h+.08), .03)
tl = [light('POINT', 0, (1, .68, .34), (tx+.62*math.cos(a), ty+.62*math.sin(a), z), .12) for a, z in ((-1.6, .8), (-.3, 1.2), (-1.9, 1.6), (-.9, 2.2))]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; bg = next(x for x in n if x.type == 'BACKGROUND')
tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); rp = n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs['Z'], rp.inputs[0])
rp.color_ramp.elements[0].color = (.075, .13, .32, 1); rp.color_ramp.elements[1].color = (.006, .014, .06, 1); rp.color_ramp.elements[1].position = .55
vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 70; l.new(tc.outputs['Generated'], vo.inputs['Vector'])
sr = n.new('ShaderNodeMapRange'); sr.inputs[1].default_value = .035; sr.inputs[2].default_value = .10; sr.inputs[3].default_value = 1; sr.inputs[4].default_value = 0; l.new(vo.outputs['Distance'], sr.inputs[0])
sb = n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'], sb.inputs[0]); pw_ = n.new('ShaderNodeMath'); pw_.operation = 'POWER'; pw_.inputs[1].default_value = 4; l.new(sb.outputs[0], pw_.inputs[0])
st = n.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; l.new(sr.outputs[0], st.inputs[0]); l.new(pw_.outputs[0], st.inputs[1])
ad_ = n.new('ShaderNodeVectorMath'); l.new(rp.outputs[0], ad_.inputs[0]); l.new(st.outputs[0], ad_.inputs[1]); l.new(ad_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .75
moonM = mat('moon', '#fff0d0', emit=.8); mn = moonM.node_tree; nz = mn.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5; nz.inputs['Detail'].default_value = 6; tm = mn.nodes.new('ShaderNodeTexCoord'); cr = mn.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].position = .38; cr.color_ramp.elements[0].color = (.50, .47, .42, 1); cr.color_ramp.elements[1].position = .58; cr.color_ramp.elements[1].color = (1, .9, .7, 1)
mn.links.new(tm.outputs['Object'], nz.inputs['Vector']); mn.links.new(nz.outputs[0], cr.inputs[0]); mn.links.new(cr.outputs[0], next(x for x in mn.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Color']); ball(1.15, moonM, 1.4, 44.8, 21.9)

# ---------- камера
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); col.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.clip_start = .03
def sm(x): x = min(1, max(0, x)); return x*x*x*(x*(6*x-15)+10)
def catm(p, t):
    t = min(.99999, max(0, t))*(len(p)-1); i = int(t); t -= i; g = lambda k: Vector(p[min(len(p)-1, max(0, k))]); a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
    return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
POS = [(-3.2, -15.5, 2.5), (-2.3, -9.5, 2.0), (-.95, -4.2, 1.65), (-.6, -1.2, 1.55), (-.42, -.3, 1.45)]
TGT = [(.15, 0, 2.95), (-.1, 0, 2.3), (-.6, 1, 1.6), (-.45, 3.5, 1.35), (-.42, 4.4, 1.1)]
def pose(i):
    t = sm(i/(FLY-1)) if MODE == 'fly' else 1
    p = catm(POS, t); q = catm(TGT, t); cam.location = p; cam.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(44+(66-44)*sm((t-.35)/.65))
    op = sm((t-.36)/.34)
    for e, s in sashes: e.rotation_euler = (0, 0, -s*op*math.radians(112))
    spill.energy = 210*(1-sm((t-.3)/.3))
    ph = 2*pi*(i/LOOP) if MODE != 'fly' else 2*pi*((i-FLY)/LOOP)   # цикл стыкуется с концом пролёта
    for o, base, h, a in flames:
        for vx, b in zip(o.data.vertices, base):
            k = b.z/h; vx.co = (b.x+k*k*.045*math.sin(ph*2+a+k*3), b.y, b.z*(1+.22*math.sin(ph*3+a)+.1*math.sin(ph*5+a*2)))
        o.data.update()
    fire.energy = 62*(1+.10*math.sin(ph*3)+.06*math.sin(ph*5+1))
    lit = MODE == 'lit'
    for k, b in enumerate(bul): b.data.materials[0] = bulbs[k % 6] if lit and math.sin(ph+k*1.9) > -.75 else (off[k % 2] if not lit else off[0])
    star.data.materials[0] = warmE if lit else gold
    for d in tl: d.energy = 7 if lit else 0

rd = sc.render; rd.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04
cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 3
rd.resolution_x = W; rd.resolution_y = W*16//9; rd.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .75
if MODE == 'far': FR = [0]
for i in FR:
    pose(i)
    if MODE == 'far':
        a, b = Vector((-3, -19.5, 3.2)), Vector((.3, 0, 5.2)); cam.location = a; cam.rotation_euler = (b-a).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(62); spill.energy = 210
        for e, s in sashes: e.rotation_euler = (0, 0, 0)
    rd.filepath = f'{OUT}/{MODE}_{i:03d}.png'
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); json.dump({k: list(wc(sc, cam, Vector(v))) for k, v in {'win': (-.65, 0, 1.6), 'fire': (fx, fy, .45), 'moon': (1.4, 44.8, 21.9), 'top': (0, -.2, 3.55), 'smoke': (1.5, 1, 6.25)}.items()}, open(f'{OUT}/{MODE}_{i:03d}.json', 'w'))
    bpy.ops.render.render(write_still=True)

