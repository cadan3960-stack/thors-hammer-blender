"""Claude ad - 3D scenes. Everything is a pure function of time t (seconds).
usage: film.py OUTDIR WIDTH SAMPLES t0 t1 [stride] [offset]"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Matrix, Euler, Vector
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)
def lin(h):
    c = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
CLAY, CREAM, INK, SAND, SAGE, SKY, RED, PINK, WHITE = map(lin, ["D9704E", "F2EDE0", "34322F", "DDA877", "7F9F7A", "6C9CCB", "C8372D", "E9A79B", "FBF8F0"])
GOLD = lin("FFC861")
clamp = lambda x: np.clip(x, 0, 1)
ease = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
def back(x, s=1.4):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2
def keys(t, ks):
    """smooth keyframes [(t, value), ...]"""
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b: return np.array(va, float) + (np.array(vb, float) - np.array(va, float)) * ease((t - a) / (b - a))
    return np.array(ks[-1][1], float)

# ---------- voxel shapes: arrays of (pos3, size3, color3, emit) ----------
V = .2
def pack(p, c, s=None, e=None):
    p = np.array(p, float); n = len(p)
    return dict(p=p, s=np.full((n, 3), V * .94) if s is None else np.array(s, float), c=np.array(c, float), e=np.zeros(n) if e is None else np.array(e, float))
def make_bug():
    P, C, leg = [], [], []
    for x in range(-7, 8):
        for y in range(-5, 6):
            for z in range(0, 6):
                r = lambda X, Y, Z: (X / 6.6) ** 2 + (Y / 5.2) ** 2 + (Z / 5.3) ** 2
                if r(x, y, z) <= 1 and max(r(abs(x) + 1, y, z), r(x, abs(y) + 1, z), r(x, y, z + 1)) > 1:
                    head = x < -4
                    spot = (y != 0) and any((x - a) ** 2 + (abs(y) - b) ** 2 + (z - c) ** 2 < 2.6 for a, b, c in [(-2, 2, 5), (2, 3, 4), (-1, 5, 2), (4, 2, 3)])
                    P.append((x * V, y * V, (z + 2) * V)); C.append(INK if head or spot or (y == 0 and z > 1) else RED); leg.append(0)
    for k, lx in enumerate((-3, 0, 3)):
        for sd in (-1, 1):
            for j, (dy, dz) in enumerate([(5, 1), (6, 1), (7, 0)]):
                P.append((lx * V, sd * dy * V, dz * V + V / 2)); C.append(INK); leg.append((1 if (k + (sd > 0)) % 2 else -1) * (j + 1))
    for sd in (-1, 1):
        for a, b in [(7, 5), (8, 6), (9, 6)]:
            P.append((-a * V, sd * 2 * V, b * V)); C.append(INK); leg.append(0)
        P.append((-6.6 * V, sd * 2 * V, 4 * V)); C.append(WHITE); leg.append(0)
    d = pack(P, C); d['leg'] = np.array(leg, float); return d
def make_cake():
    P, C, E = [], [], []
    def disc(r, z0, h, col, drip):
        for z in range(h):
            for x in range(-8, 9):
                for y in range(-8, 9):
                    d = math.hypot(x, y)
                    if d <= r and (d > r - 1.3 or z == h - 1):
                        k = int((math.atan2(y, x) + math.pi) * r * .8)
                        P.append((x * V, y * V, (z0 + z + .5) * V)); E.append(0)
                        C.append(drip if z == h - 1 or (z == h - 2 and k % 3 != 0) or (z == h - 3 and k % 5 == 0) else col)
    disc(7.2, 0, 4, WHITE, PINK); disc(5.1, 4, 4, WHITE, CLAY); disc(3.1, 8, 3, WHITE, PINK)
    for sx, body, hair in ((-1, INK, SAND), (1, WHITE, INK)):
        for z, c in ((11, body), (12, body), (13, SAND), (13.9, hair)):
            P.append((sx * V * .8, 0, (z + .5) * V)); C.append(c); E.append(0)
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
        x, y = 4.3 * math.cos(a), 4.3 * math.sin(a)
        P.append((x * V, y * V, 8.5 * V)); C.append(CREAM); E.append(0)
        P.append((x * V, y * V, 9.5 * V)); C.append(GOLD); E.append(5)
    for z, row in enumerate(["...#...", "..###..", ".#####.", "#######", "#######", ".##.##."]):
        for x, ch in enumerate(row):
            if ch == '#': P.append(((x - 3) * V * .8, 0, (17 + z * .8) * V)); C.append(CLAY); E.append(1.0)
    return pack(P, C, e=E)
GX, GY = 16, 9
gx, gy = np.meshgrid(np.arange(GX), np.arange(GY), indexing='ij'); gx, gy = gx.ravel(), gy.ravel()
hr = np.random.default_rng(3).uniform(.1, 2.2, GX * GY) ** 1.3 * .6 + .1
def sheet(k, t):
    """k=0 chaos, k=1 sorted into a calm wave"""
    calm = .2 + 2.1 * (gx / (GX - 1)) ** 1.6 * (.72 + .28 * np.cos((gy - 4) / 4 * 1.5))
    chaos = hr * (1 + .25 * np.sin(t * 9 + hr * 40))
    kk = back(clamp(k * 1.7 - gx / GX * .7), 1.8)
    h = np.maximum(.06, chaos + (calm - chaos) * kk)
    p = np.stack([(gx - 7.5) * .3, (gy - 4) * .3, h / 2], 1)
    s = np.stack([np.full(len(h), .265), np.full(len(h), .265), h], 1)
    bad = np.random.default_rng(5).random(len(h))
    c0 = np.where((bad < .3)[:, None], RED, np.where((bad < .6)[:, None], INK, SAND))
    u = (gx / (GX - 1))[:, None]; c1 = np.where(u < .5, SKY + (CREAM * .9 - SKY) * u * 2, CREAM * .9 + (CLAY - CREAM * .9) * (u * 2 - 1))
    return dict(p=p, s=s, c=c0 + (c1 - c0) * clamp(kk)[:, None], e=np.zeros(len(h)))
BUG, CAKE = make_bug(), make_cake()
N = max(len(BUG['p']), len(CAKE['p']), GX * GY)
def fit(d):
    """pad to N cubes; spares are hidden inside the shape at size 0"""
    n = len(d['p']); i = np.arange(N) % n; o = np.arange(N) >= n
    s = d['s'][i].copy(); s[o] = 0
    return dict(p=d['p'][i], s=s, c=d['c'][i], e=np.where(o, 0, d['e'][i]))
R1, R2, R3 = rng.random(N), rng.normal(size=(N, 3)), rng.random((N, 3))
def morph(A, B, k, lift=1.6, spread=1.2):
    """cubes fly from A to B; k: 0..1"""
    d = clamp(k * 1.6 - R1 * .6)[:, None]; e = ease(d); arc = np.sin(np.pi * clamp(d))
    p = A['p'] + (B['p'] - A['p']) * e + arc * (R2 * np.array([spread, spread * .6, .5]) + [0, 0, lift])
    p[:, 2] = np.maximum(p[:, 2], .08)
    mid = np.maximum(np.minimum(A['s'].max(1), B['s'].max(1)), .1)[:, None]
    s = A['s'] + (B['s'] - A['s']) * e; s = s * (1 - arc * .5) + mid * arc * .5
    rot = (1 - e) * e * 4 * R2 * 2.5
    return dict(p=p, s=s, c=A['c'] + (B['c'] - A['c']) * e, e=A['e'] + (B['e'] - A['e']) * e[:, 0], r=rot)
OC = np.array([1.5, 0, 0])   # where objects stand
def offs(d, o): d = dict(d); d['p'] = d['p'] + np.array(o); return d
ang = R3[:, 0] * 2 * np.pi; rad = 1.6 + 4.2 * np.sqrt(R3[:, 1])
SCATTER = dict(p=np.stack([rad * np.cos(ang) * 1.25 + .5, rad * np.sin(ang) * .8 + .6, .08 + .03 * R1], 1), s=np.repeat((.16 + .06 * R1)[:, None], 3, 1),
               c=np.array([CLAY, CREAM * .8, INK, SAND, SAGE, SKY, PINK])[(R3[:, 2] * 7).astype(int)], e=np.zeros(N))
def bug_at(t):
    d = dict(BUG); p = BUG['p'].copy(); w = np.sin(t * 22); L = BUG['leg']
    p[:, 0] += np.sign(L) * w * .1 * np.abs(L) * .8; p[:, 2] += np.where(L == 0, .03 * abs(np.sin(t * 11)), 0)
    d['p'] = p; x = float(keys(t, [(26, 2.2), (28.9, .35)])); return fit(offs(d, (x, 0, 0)))
def cake_at(t):
    d = fit(offs(CAKE, OC)); e = d['e']; fl = .75 + .25 * np.sin(t * 17 + R1 * 30)
    d['e'] = np.where(e > 3, e * fl, e * (1 + .25 * math.sin(t * 5))); return d
def sheet_at(t): return fit(offs(sheet(clamp((t - 41.25) / 1.1), t if t < 41.25 else 41.25), OC))
def bounce(k):
    k = clamp(k)
    return np.where(k < .6, 1 - (k / .6) ** 2, np.where(k < .85, .12 * (1 - ((k - .725) / .125) ** 2), .03 * (1 - ((k - .925) / .075) ** 2)))
SLAM = 45.0
def cubes(t):
    if t < 22.5 or t >= 52.5: return None
    if t < 24.9:
        d = dict(SCATTER); k = clamp((t - 22.5 - R1 * 1.1) / .9); p = d['p'].copy(); p[:, 2] += 9 * bounce(k)
        d['p'] = p; d['r'] = (1 - k)[:, None] * R2 * 3; d['s'] = d['s'] * (k > 0)[:, None]; return d
    if t < 26.3: return morph(SCATTER, bug_at(t), (t - 24.9) / 1.4)
    if t < 30: return bug_at(t)
    if t < 31.9: return morph(bug_at(30), cake_at(t), (t - 30) / 1.9, 2.0, 1.8)
    if t < 37.5: return cake_at(t)
    if t < 39.1: return morph(cake_at(37.5), sheet_at(t), (t - 37.5) / 1.6)
    if t < SLAM: return sheet_at(t)
    d = sheet_at(SLAM); T = t - SLAM; n = GX * GY        # the hammer lands: ballistics with one bounce
    i = np.arange(N) % n; top = R3[:, 2] * d['s'][i, 2]; p0 = d['p'][i].copy(); p0[:, 2] = top + .1
    v = p0 - OC; v[:, 2] = 0; L = np.linalg.norm(v, axis=1, keepdims=True) + .3; v = v / L * (2.5 + 5.5 * R1[:, None]); v[:, 1] *= .9
    vz = 3 + 6.5 * R3[:, 1]; g = 14; tl = (vz + np.sqrt(vz ** 2 + 2 * g * (p0[:, 2] - .1))) / g
    fl = np.minimum(T, tl); T2 = np.clip(T - tl, 0, .35); z = np.where(T < tl, p0[:, 2] + vz * T - g / 2 * T * T, .1 + np.maximum(0, 2.45 * T2 - 7 * T2 ** 2))
    p = p0 + v * (fl + .5 * (1 - np.exp(-3 * np.maximum(0, T - tl))))[:, None] * np.array([1, 1, 0]); p[:, 2] = z
    w = R2 * 5 * (fl * np.exp(-2 * np.maximum(0, T - tl)))[:, None] * np.where(T < tl, 1, 0)[:, None]; w[:, 2] = R2[:, 2] * 5 * fl
    sj = .165 + .06 * R3[:, :1]; p[:, 2] += sj[:, 0] / 2 - .1; return dict(p=p, s=np.repeat(sj, 3, 1), c=d['c'][i], e=np.zeros(N), r=w)

# ---------- the hero: a cursor that hops ----------
HOPS = [  # start, duration, destination, height
    (12.45, .45, (0, 0, 0), .5), (18.9, .4, (0, -.9, 0), .45),
    (22.0, .5, (-3.0, -.3, 0), 1.1), (25.6, .35, (-3.3, -.3, 0), .35), (28.0, .35, (-3.7, -.3, 0), .35),
    (29.25, .75, (.35, 0, 0), 3.0), (30.35, .65, (-2.5, -.3, 0), 1.4), (37.05, .45, (-2.5, -.3, 0), .9), (40.8, .45, (-2.5, -.3, 0), .9),
    (45.02, 1.15, (-4.1, -.5, 0), 3.4), (47.5, .4, (-2.9, -.7, 0), .6), (48.2, .4, (-1.35, -.75, 0), .6),
    (53.1, .4, (-2.4, -.3, 0), .5), (54.37, .4, (-2.4, -.3, 0), .5), (55.62, .4, (-2.4, -.3, 0), .5),
    (57.7, .5, (-3.7, -.3, 0), 1.0), (61.1, .45, (-2.9, -.5, 0), .5), (63.3, .45, (-2.9, 0, 0), 1.1),
] + [(67.5 + i * .625 - .42, .42, (-1.5 + i * 1.2, 0, .6 * (i + 1)), .75) for i in range(5)] + [(71.2, .5, (3.3, 0, 3.0), 1.1)]
def hero(t):
    start = {True: (0, 0, 0), False: (-2.9, -.3, 0)}[t < 52.5]
    hops = [h for h in HOPS if (h[0] < 52.5) == (t < 52.5)]
    p = np.array(start, float); sz = 1.0
    for a, d, q, h in hops:
        q = np.array(q, float)
        if t < a:
            if a - t < .16: sz = 1 - .2 * math.sin(math.pi / 2 * (1 - (a - t) / .16))
            break
        if t < a + d:
            k = (t - a) / d; p = p + (q - p) * k + np.array([0, 0, 4 * h * k * (1 - k)]); sz = 1 + .2 * abs(1 - 2 * k) * min(1, h) - .2 * max(0, 1 - k * 8); break
        p = q; T = t - a - d; sz = 1 - .26 * min(1.2, .5 + h / 2) * math.exp(-6.5 * T) * math.cos(17 * T)
    lean = float(keys(t, [(19.4, 0), (20, 0), (26.3, 0), (26.8, -.14), (29, -.16), (29.25, 0), (32, 0), (32.6, .13), (36.6, .13), (37, 0), (39.2, 0), (39.5, -.12), (40.6, -.12), (40.8, 0),
        (45.0, 0), (46.1, 6.28), (46.1001, 0), (48.9, 0), (49.2, .2), (49.4, -.28), (49.55, -.1), (49.9, -.3), (50.1, -.1), (50.5, -.34), (50.9, -.3), (51.15, 0), (51.5, -1.571), (52.49, -1.571), (52.5, 0),
        (55.9, 0), (56.5, -.12), (57.6, -.18), (57.7, 0), (61.6, 0), (61.9, .2), (62.9, .2), (63.2, 0), (70.9, 0)]))
    nod = float(keys(t, [(19.6, 0), (20.1, .24), (21.6, .24), (21.9, 0)]))
    yaw = float(keys(t, [(13.3, 0), (15.6, 2 * math.pi), (15.601, 0), (32, 0), (32.6, .4), (36.8, .4), (37.2, 0), (61.5, 0), (61.9, .4), (62.9, .4), (63.2, 0)]))
    glow = float(keys(t, [(11.9, 1.15), (12.9, .08), (31, .08), (32.2, 1.0), (36.7, 1.0), (37.6, .08), (70.9, .08), (71.7, .45)]))
    on = 1.0
    if t < 12.5: on = 1.0 if ((t - 10) % 1.25) < .72 else .012
    elif 16.6 < t < 18.9: on = 1.0 if ((t - 16.6) % .78) < .42 else 0
    if 16.6 < t < 18.9: glow = .6
    return p, sz, lean, nod, yaw, glow * on

# ---------- tower: real rigid-body sim, cached ----------
B = .6
TOW = np.array([((i % 2 - .5) * B + .6, (i // 2 % 2 - .5) * B, (i // 4 + .5) * B) for i in range(60)])
STAIR = np.array([(-1.5 + s * 1.2 + (x - .5) * B, (y - .5) * B, (z + .5) * B) for s in range(5) for z in range(s + 1) for x in range(2) for y in range(2)])
TCOL = np.array([CLAY, SAND, CREAM * .85, SAGE, SKY, PINK])[np.random.default_rng(2).integers(0, 6, 60)]
def sim():
    f = os.path.join(HERE, 'tower.npz')
    if os.path.exists(f): return np.load(f)['m']
    sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); sc.gravity = (1.7, -.35, -9.8)
    def body(o, **k):
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(); o.select_set(False)
        for a, v in k.items(): setattr(o.rigid_body, a, v)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.5)); g = bpy.context.object; g.scale = (80, 80, 1); bpy.ops.object.transform_apply(location=False); body(g, type='PASSIVE', friction=.9, collision_shape='BOX')
    obs = []
    for p in TOW:
        bpy.ops.mesh.primitive_cube_add(size=B * .985, location=p); o = bpy.context.object; body(o, friction=.55, restitution=.15, collision_shape='BOX'); obs.append(o)
    sc.rigidbody_world.point_cache.frame_end = 200; sc.rigidbody_world.substeps_per_frame = 20; out = []
    for fr in range(1, 161):
        sc.gravity = (1.7, -.35, -9.8) if fr < 26 else (0, 0, -9.8); sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); out.append([np.array(o.evaluated_get(dg).matrix_world) for o in obs])
    for o in obs + [g]: bpy.data.objects.remove(o)
    bpy.ops.rigidbody.world_remove(); m = np.array(out); np.savez(f, m=m); return m
SIMM = None
def tower(t):
    n = 60; p = TOW.copy(); M = np.tile(np.eye(3), (n, 1, 1)); s = np.full((n, 3), B * .97)
    if t < 57.5:
        k = clamp((t - 52.7 - np.arange(n) * .062) / .4); p[:, 2] += 5 * (1 - ease(k)) ** 2; p[:, 0] += 3 * (1 - ease(k)); s *= (k > 0)[:, None]
        A = float(keys(t, [(54, 0), (56.5, .5), (57.1, .8), (57.5, 0)])); p[:, 0] += A * math.sin((t - 54) * 7) * (TOW[:, 2] / 9) ** 2 * (k >= 1)
        return p, M, s
    f = min((t - 57.5) * FPS, 158); i = int(f); m = SIMM[i]
    q, M = m[:, :3, 3].copy(), m[:, :3, :3].copy()
    if t > 63.75:
        k = clamp((t - 63.75 - np.arange(n) * .03) / .9); e = ease(k)
        order = np.argsort(np.argsort(q[:, 0]))          # leftmost rubble -> first steps
        T = STAIR[order]; kk = clamp((t - 63.75 - order * .03) / .9); e = ease(kk)[:, None]
        q = q + (T - q) * e + np.sin(np.pi * kk)[:, None] * np.array([0, 0, 2.2])
        for j in range(n):
            if kk[j] > 0: M[j] = np.array(Matrix(M[j].tolist()).to_quaternion().slerp(Matrix.Identity(3).to_quaternion(), float(e[j, 0])).to_matrix())
    return q, M, s

# ---------- blender scene ----------
def material(name, attr=True, rough=.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if attr:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); g = nt.nodes.new('ShaderNodeGamma'); g.inputs['Gamma'].default_value = 1.12; nt.links.new(a.outputs['Color'], g.inputs['Color']); nt.links.new(g.outputs['Color'], b.inputs['Emission Color']); nt.links.new(a.outputs['Alpha'], b.inputs['Emission Strength'])
    return m
def rbox(x, y, z, r, seg, ground=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
    if ground: bmesh.ops.translate(bm, vec=(0, 0, z / 2), verts=bm.verts)
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); v = np.array([q.co[:] for q in bm.verts]); f = [[q.index for q in g.verts] for g in bm.faces]; bm.free(); return v, f
class Swarm:
    """many rounded boxes in one mesh, rewritten by numpy each frame"""
    def __init__(s, name, n, mat, tv, tf):
        s.n, s.tv = n, tv; k = len(tv); me = bpy.data.meshes.new(name)
        me.from_pydata(np.zeros((n * k, 3)).tolist(), [], [[a + i * k for a in f] for i in range(n) for f in tf]); me.materials.append(mat)
        s.col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); s.me = me
        s.o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o)
    def set(s, p, M, size, c, e):
        v = s.tv[None] * size[:, None, :]; v = np.einsum('nij,nkj->nki', M, v) + p[:, None]
        s.me.vertices.foreach_set('co', v.astype(np.float32).ravel()); col = np.concatenate([c, e[:, None]], 1).astype(np.float32)
        s.me.color_attributes['Col'].data.foreach_set('color', np.repeat(col, len(s.tv), 0).ravel()); s.me.update()
def eul(r):
    cx, cy, cz = np.cos(r).T; sx, sy, sz = np.sin(r).T
    return np.stack([np.stack([cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], 1), np.stack([cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], 1), np.stack([-sy, sx * cy, cx * cy], 1)], 1)
def hammer():
    names = ['Cap', 'Collar', 'Cord', 'Cord.001', 'Grip', 'Head', 'Knot', 'Knot.001', 'Knot.002', 'Knot.003', 'Pommel', 'Ring', 'Spiral', 'Star', 'Star.001', 'Star.002', 'Strap', 'Triquetra']
    with bpy.data.libraries.load(os.environ.get('HAMMER', '/home/user/thors-hammer-blender/Thors_Hammer.blend')) as (a, b): b.objects = list(a.objects)
    sc = bpy.context.scene; root = bpy.data.objects.new('HammerRoot', None); sc.collection.objects.link(root); got = []
    for o in b.objects:
        if o.type in ('CAMERA', 'LIGHT'): continue
        sc.collection.objects.link(o); got.append(o)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in got:
        if o.name in names:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); q = bpy.data.objects.new('H_' + o.name, me); q.matrix_world = o.matrix_world.copy(); parts.append(q)
    for o in got: bpy.data.objects.remove(o)
    for q in parts:
        sc.collection.objects.link(q); w = q.matrix_world.copy(); q.parent = root; q.matrix_parent_inverse = Matrix.Identity(4); q.matrix_local = w
    return root, parts
def build(need):
    global SIMM
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; S = dict(sc=sc)
    if 'D' in need: SIMM = sim()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; S['bg'] = w.node_tree.nodes['Background']
    me = bpy.data.meshes.new('cyc'); prof = [(-40, 0), (200, 0)] if 'F' in need else [(-40, 0), (9, 0)] + [(9 + 8 * math.sin(a), 8 - 8 * math.cos(a)) for a in np.linspace(.1, math.pi / 2, 14)] + [(17, 60)]
    me.from_pydata([(x, y, z) for y, z in prof for x in (-70, 70)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * (len(prof) - 1))
    fm = material('floor', False, .75); S['cycme'] = me; S['floor'] = fm.node_tree.nodes['Principled BSDF']; me.materials.append(fm); cyc = bpy.data.objects.new('cyc', me); sc.collection.objects.link(cyc)
    def area(n, loc, size, tgt=(0, 0, 1)):
        l = bpy.data.lights.new(n, 'AREA'); l.size = size; o = bpy.data.objects.new(n, l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return l
    S['key'] = area('key', (-7, -7, 11), 5); S['rim'] = area('rim', (9, 5, 8), 4)
    cm = bpy.data.cameras.new('cam'); cm.sensor_width = 36; S['cam'] = bpy.data.objects.new('cam', cm); sc.collection.objects.link(S['cam']); sc.camera = S['cam']
    m = material('clay'); hv, hf = rbox(.95, .5, 1.9, .13, 5, True); S['hero'] = Swarm('hero', 1, m, hv, hf)
    if 'C' in need:
        v, f = rbox(1, 1, 1, .1, 2); S['cubes'] = Swarm('cubes', N, m, v, f); S['ham'], S['hparts'] = hammer()
    if 'D' in need: v, f = rbox(1, 1, 1, .07, 3); S['tower'] = Swarm('tower', 60, m, v, f)
    if 'F' in need:
        v, f = rbox(.95, .5, 1.9, .13, 2, True); S['field'] = Swarm('field', len(FP), m, v, f)
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_quality = 'FAST'; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.seed = 1; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 1)); r.use_persistent_data = True
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
    return S
# field of cursors
fx, fy = np.meshgrid(np.arange(-32, 33), np.arange(0, 58), indexing='ij'); fx, fy = fx.ravel(), fy.ravel()
keep = ~((fx == 0) & (fy == 0)); fx, fy = fx[keep], fy[keep]; frng = np.random.default_rng(11)
FP = np.stack([fx * 2.1 + frng.uniform(-.35, .35, len(fx)), fy * 2.1 + frng.uniform(-.35, .35, len(fx)), np.zeros(len(fx))], 1)
FPH, FSP, FC = frng.random(len(fx)), frng.uniform(.9, 1.6, len(fx)), np.array([CLAY, CLAY, CLAY, SAND, PINK, GOLD, SKY])[frng.integers(0, 7, len(fx))]

CAM = [  # t, position, target, lens
    (10, (0, -9.5, 1.3), (0, 0, 1.05), 50), (12.4, (0, -8.8, 1.3), (0, 0, 1.05), 50), (16, (1.0, -8.5, 1.8), (0, 0, 1.0), 50), (19, (.3, -7.9, 1.5), (0, 0, 1.15), 50), (21.6, (0, -7.9, 1.35), (0, 0, 1.15), 50),
    (22.5, (-.3, -11.5, 2.7), (-1.0, 0, 1.3), 46), (23.8, (0, -14, 4.2), (-.4, 0, 1.2), 45), (26.5, (-1.5, -12, 2.9), (-.8, 0, .95), 45), (28.8, (-1.9, -11.8, 2.4), (-.9, 0, 1.2), 45), (29.7, (-1.5, -13, 2.6), (-.7, 0, 1.7), 45), (32, (-.5, -14.6, 3.0), (-.1, 0, 2.0), 45), (36.8, (.9, -13.4, 2.6), (.1, 0, 2.0), 45),
    (39, (.5, -12.4, 5.4), (.1, 0, .9), 45), (44.5, (-.5, -11.8, 4.6), (.1, 0, 1.0), 45), (45.3, (-.6, -19.5, 2.6), (.2, 0, 3.3), 45), (48.2, (-1.2, -19.2, 2.0), (.3, 0, 3.2), 45), (50.2, (-1.3, -14, 1.9), (-.1, 0, 2.0), 45), (52.49, (-1.0, -12.4, 1.8), (-.2, 0, 1.5), 45)]
CAMD = [(52.5, (-2.0, -13.5, 2.0), (-.8, 0, 1.8), 42), (56.6, (-1.2, -23, 3.0), (-.2, 0, 4.5), 42), (58.7, (-.4, -24.5, 3.4), (1.0, 0, 4.6), 42), (60, (.6, -21, 4.0), (2.6, 0, 2.0), 42), (62.3, (.2, -19, 3.8), (2.2, 0, 1.6), 42), (66.5, (-.6, -16, 3.8), (.7, 0, 1.9), 42), (70, (3.4, -14.8, 4.4), (1.3, 0, 2.5), 42), (72.5, (5.2, -14.2, 4.6), (2.0, 0, 3.1), 42)]
CAMF = [(97.5, (0, -6.5, 1.5), (0, 0, 1.0), 45), (99.8, (0, -7.0, 1.6), (0, 0, 1.0), 45), (106, (2, -14, 7.5), (0, 9, 0), 40), (112.5, (0, -24, 24), (0, 20, 0), 38)]
def spline(t, K):
    """Catmull-Rom-ish through camera keys, eased"""
    from scipy.interpolate import PchipInterpolator as P
    T = np.array([k[0] for k in K], float); u = np.clip(t, T[0], T[-1])
    return [P(T, np.array([k[i] for k in K], float))(u) for i in (1, 2, 3)]
def frame(S, t):
    sc = S['sc']; F = t >= 97.5
    K = CAMF if F else CAM if t < 52.5 else CAMD; cp, ct, lens = spline(t, K)
    sh = max(0, 1 - (t - SLAM) / .9) ** 2 * .35 if t >= SLAM and t < 52.5 else 0
    sh += max(0, 1 - (t - 59.2) / .7) ** 2 * .1 if 59.2 <= t < 63 else 0
    cp = cp + sh * np.array([math.sin(t * 71), 0, math.sin(t * 93)]); ct = ct + sh * np.array([math.sin(t * 83), 0, math.cos(t * 77)])
    S['cam'].location = cp; S['cam'].rotation_euler = (Vector(ct) - Vector(cp)).to_track_quat('-Z', 'Y').to_euler(); S['cam'].data.lens = float(lens)
    day = float(keys(t, [(12.45, 0), (12.9, 1), (31.2, 1), (32.3, .1), (36.9, .1), (37.5, 1), (44.0, 1), (44.9, .4), (46.0, .5), (48, 1), (97.4, 1), (97.5, 0)]))
    if F: day = 0
    night = 1 - day; flash = 0
    if SLAM <= t < SLAM + .7: flash = [1, .25, .9, .5, .15, .6, .3, .2, .1, .05, .03, .02, .01, 0, 0, 0, 0, 0][int((t - SLAM) * FPS)]
    dark = t < 12.45 or F
    S['bg'].inputs[0].default_value = (*(np.array([1, .96, .9]) * day + np.array([.2, .3, .7]) * night), 1); S['bg'].inputs[1].default_value = (.78 * day + (.004 if dark else .09) * night) + flash * 1.6
    S['key'].energy = 1150 * day + (0 if dark else 90) * night + flash * 3000; S['key'].color = (1, .95, .88) if day > .3 and not flash else (.55, .7, 1)
    S['rim'].energy = 260 * day + (0 if dark else 120) * night; S['rim'].color = (1, .9, .8) if day > .3 else (.5, .65, 1)
    S['floor'].inputs['Base Color'].default_value = (*(lin("EFE6D6") if not F else lin("2A2724")), 1); S['floor'].inputs['Roughness'].default_value = .38 if F else .75
    p, sz, lean, nod, yaw, glow = hero(t) if not F else (np.zeros(3), 1, 0, 0, 0, 1.1 if (t - 97.5) % 1.25 < .72 else .02)
    M = np.array((Matrix.Rotation(lean, 3, 'Y') @ Matrix.Rotation(nod, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Z')).to_3x3()); w = sz ** -.5
    p = p + np.array([0, 0, abs(math.sin(lean)) * .25 + (abs(nod) * .2)])
    if 45 < t < 46.2: p = p + np.array([-math.sin(lean) * .95, 0, .95 * (1 - math.cos(lean))])  # spin about its middle
    S['hero'].set(p[None], M[None], np.array([[w, w, sz]]), CLAY[None], np.array([glow]))
    if 'cubes' in S:
        d = cubes(t); S['cubes'].o.hide_render = d is None
        if d: S['cubes'].set(d['p'], eul(d.get('r', np.zeros((N, 3)))), np.maximum(d['s'], 1e-4), np.maximum(d['c'], 0), d['e'])
        on = 44.5 < t < 52.5
        for q in S['hparts']: q.hide_render = not on
        k = clamp((t - 44.55) / (SLAM - 44.55)); z = 1.5 * .62 + 14 * (1 - k); tug = .012 * math.sin(t * 40) if 49.3 < t < 50.9 else 0
        S['ham'].matrix_world = Matrix.Translation((1.5, 0, z)) @ Matrix.Rotation(.45, 4, 'Z') @ Matrix.Rotation(math.pi + tug, 4, 'X') @ Matrix.Scale(.62, 4)
    if 'tower' in S:
        on = 52.5 <= t < 90; S['tower'].o.hide_render = not on
        if on: q, M, s = tower(t); S['tower'].set(q, M, np.maximum(s, 1e-4), TCOL, np.zeros(60))
    if 'field' in S:
        S['field'].o.hide_render = not F; u = ((t - 97.5) / (1.25 * FSP) + FPH) % 1
        wake = clamp((t - 99.8 - np.hypot(FP[:, 0], FP[:, 1]) / 16) / .5)
        n = len(FP); S['field'].set(FP, np.tile(np.eye(3), (n, 1, 1)), np.maximum(back(wake, 2.2), 1e-3)[:, None] * np.ones((n, 3)), FC, np.where(u < .6, 1.05, .02) * wake)
if __name__ == '__main__':
    out, W, spp, t0, t1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]); stride = int(sys.argv[6]) if len(sys.argv) > 6 else 1; off = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    os.makedirs(out, exist_ok=True); fr = [f for f in range(round(t0 * FPS), round(t1 * FPS)) if 10 <= f / FPS < 72.5 or 97.5 <= f / FPS < 112.5][off::stride]
    if os.environ.get('LIST'): L = set(map(int, open(os.environ['LIST']).read().split())); fr = [f for f in range(round(t0 * FPS), round(t1 * FPS)) if f in L][off::stride]
    fr = [f for f in fr if not os.path.exists(f'{out}/{f:05d}.png')]
    if not fr: sys.exit()
    need = {('F' if f / FPS >= 97.5 else 'D' if f / FPS >= 52.5 else 'C' if f / FPS >= 22.5 else 'B') for f in fr}
    S = build(need); r = S['sc'].render; r.resolution_x, r.resolution_y = W, W * 9 // 16; S['sc'].cycles.samples = spp
    for f in fr:
        frame(S, f / FPS); tmp = f'{out}/.tmp{off}_{f}.png'; r.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f'{out}/{f:05d}.png')
