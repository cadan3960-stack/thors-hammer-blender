"""The worlds of the film. Each shot = one set + one camera path. world.py OUT W SPP STEPDIV worker nworkers [shot ids]"""
import bpy, sys, os, math, json, numpy as np
sys.path.insert(0, '../src')
from mathutils import Matrix, Vector
import film as F
from PIL import Image, ImageDraw, ImageFont
FPS = 24; lin = F.lin; ease = F.ease; clamp = F.clamp
COL = dict(gpt=lin("7FE3D0"), claude=lin("F0824F")); DEEP = dict(gpt=lin("1E6F66"), claude=lin("A63E17")); ICE = lin("DDF3FF"); CREAM = lin("F2E6D0")
def noise(x, y, s=0, f0=.012, oc=7):
    v = np.zeros_like(x, float); r = np.random.default_rng(s)
    for o in range(oc):
        f = f0 * 2 ** o
        for _ in range(3): a, p = r.uniform(0, 6.28, 2); v += np.sin((x * math.cos(a) + y * math.sin(a)) * f * 6.28 + p + 1.5 * np.sin(y * f * 3 + p)) * .5 ** o
    return v / 3
class W:
    def __init__(s, spp, wpx):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.anim = []; s.mats = []
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; s.bg = w.node_tree.nodes['Background']
        c = bpy.data.cameras.new('c'); c.clip_end = 4000; c.sensor_width = 36; s.cam = bpy.data.objects.new('c', c); sc.collection.objects.link(s.cam); sc.camera = s.cam
        r = sc.render; r.engine = 'CYCLES'; y = sc.cycles; y.samples = spp; y.use_denoising = True; y.use_light_tree = False; y.denoising_quality = 'FAST'; y.max_bounces = 2; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.sample_clamp_indirect = 4; y.sample_clamp_direct = 12; y.caustics_reflective = y.caustics_refractive = False; y.seed = 1
        r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 1)); r.resolution_x = wpx; r.resolution_y = int(wpx / 2.39 / 2) * 2; r.use_persistent_data = True; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 15; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    def sky(s, col, e): s.bg.inputs[0].default_value = (*col, 1); s.bg.inputs[1].default_value = e
    def sun(s, d, e, c, ang=.03):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); s.sc.collection.objects.link(o); return l
    def point(s, p, e, c, r=.5): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); o.location = p; s.sc.collection.objects.link(o); return o
    def mat(s, col=(.05, .05, .05), rough=.7, metal=0, attr=False, emit=None, es=0., fog=True, tex=None, windows=None, bump=0):
        m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit is not None: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
        if attr: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; K.new(a.outputs['Color'], b.inputs['Base Color']); K.new(a.outputs['Color'], b.inputs['Emission Color']); K.new(a.outputs['Alpha'], b.inputs['Emission Strength'])
        if bump:
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump; n.inputs['Detail'].default_value = 8; g = N.new('ShaderNodeNewGeometry'); K.new(g.outputs['Position'], n.inputs['Vector']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .5 / bump; K.new(n.outputs['Fac'], u.inputs['Height']); K.new(u.outputs['Normal'], b.inputs['Normal'])
        if tex:       # glowing inscription
            i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(tex)); c = N.new('ShaderNodeTexCoord'); K.new(c.outputs['UV'], i.inputs['Vector']); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = es * 2.6; q.inputs[2].default_value = es * .22; K.new(i.outputs['Color'], q.inputs[0]); K.new(q.outputs[0], b.inputs['Emission Strength']); m['gain'] = q.name; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = .08
        if windows is not None:    # lit windows, switched on by a travelling wave (value node 'wave' = y position)
            g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], x.inputs[0])
            def mth(op, a, b_=None, c_=None):
                q = N.new('ShaderNodeMath'); q.operation = op
                for k, v in enumerate((a, b_, c_)):
                    if v is None: continue
                    if isinstance(v, (int, float)): q.inputs[k].default_value = v
                    else: K.new(v, q.inputs[k])
                return q.outputs[0]
            h = mth('ADD', x.outputs[0], x.outputs[1]); hu, vu = mth('MULTIPLY', h, 1.6), mth('MULTIPLY', x.outputs[2], .95); cu, cv = mth('FLOOR', hu), mth('FLOOR', vu); wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '2D'; cx = N.new('ShaderNodeCombineXYZ'); K.new(mth('FLOOR', mth('DIVIDE', hu, 5)), cx.inputs[0]); K.new(cv, cx.inputs[1]); K.new(cx.outputs[0], wn.inputs['Vector'])
            run = mth('LESS_THAN', mth('FRACT', mth('DIVIDE', hu, 5)), mth('MULTIPLY', wn.outputs['Value'], .95)); fr = mth('MULTIPLY', mth('GREATER_THAN', mth('FRACT', vu), .45), mth('GREATER_THAN', mth('FRACT', hu), .16)); nz = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Normal'], nz.inputs[0]); side = mth('LESS_THAN', mth('ABSOLUTE', nz.outputs[2]), .5)
            v = N.new('ShaderNodeValue'); v.name = 'wave'; d = mth('SUBTRACT', v.outputs[0], x.outputs[1]); on = mth('SMOOTH_MIN', 1, mth('MAXIMUM', 0, mth('MULTIPLY', d, .05)), .1); front = mth('MAXIMUM', 0, mth('SUBTRACT', 1, mth('MULTIPLY', mth('ABSOLUTE', mth('SUBTRACT', d, 8)), .07)))
            K.new(mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', run, fr), side), mth('ADD', mth('MULTIPLY', on, es), mth('MULTIPLY', front, es * 5))), b.inputs['Emission Strength']); m['wave'] = 1
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*emit, 1); mx.inputs[7].default_value = (*windows, 1); K.new(mth('GREATER_THAN', wn.outputs['Value'], .78), mx.inputs[0]); K.new(mx.outputs[2], b.inputs['Emission Color'])
        if fog:      # exponential height fog baked into the surface: free, noiseless
            o = N['Material Output']; cd = N.new('ShaderNodeCameraData'); g = N.new('ShaderNodeNewGeometry'); z = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], z.inputs[0])
            den = N.new('ShaderNodeMapRange'); den.name = 'fogh'; den.inputs[1].default_value = 0; den.inputs[2].default_value = 60; den.inputs[3].default_value = .012; den.inputs[4].default_value = .004; K.new(z.outputs[2], den.inputs[0])
            a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; K.new(cd.outputs['View Distance'], a.inputs[0]); K.new(den.outputs[0], a.inputs[1]); ex = N.new('ShaderNodeMath'); ex.operation = 'POWER'; ex.inputs[0].default_value = math.exp(-1); K.new(a.outputs[0], ex.inputs[1])
            e = N.new('ShaderNodeEmission'); e.name = 'fogc'; mx = N.new('ShaderNodeMixShader'); K.new(ex.outputs[0], mx.inputs[0]); K.new(e.outputs[0], mx.inputs[1]); K.new(b.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0])
        s.mats.append(m); return m
    def fog(s, col, lo, hi, top=60):
        for m in s.mats:
            n = m.node_tree.nodes
            if 'fogh' in n: n['fogh'].inputs[2].default_value = top; n['fogh'].inputs[3].default_value = lo; n['fogh'].inputs[4].default_value = hi; n['fogc'].inputs[0].default_value = (*col, 1)
    def wave(s, y):
        for m in s.mats:
            if 'wave' in m.node_tree.nodes: m.node_tree.nodes['wave'].outputs[0].default_value = y
    def mesh(s, v, f, m, smooth=True, uv=None):
        me = bpy.data.meshes.new('g'); me.from_pydata(np.asarray(v).tolist(), [], [list(map(int, q)) for q in f]); me.polygons.foreach_set('use_smooth', [smooth] * len(f)); me.materials.append(m)
        if uv is not None: u = me.uv_layers.new(); u.data.foreach_set('uv', np.asarray(uv)[np.concatenate([np.asarray(q) for q in f]).astype(int)].ravel())
        o = bpy.data.objects.new('g', me); s.sc.collection.objects.link(o); return o
    def grid(s, x0, x1, y0, y1, nx, ny, fn, m):
        X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); v = np.stack([X, Y, fn(X, Y)], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(nx, ny); return s.mesh(v, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m)
    def boxes(s, p, size, col, e, m, rot=None, bev=0):
        v, f = F.rbox(1, 1, 1, bev, 2) if bev else (F.CUBE8 if hasattr(F, 'CUBE8') else np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        n = len(p); S = F.Swarm('b', n, m, v, f)
        if not bev: S.me.polygons.foreach_set('use_smooth', np.zeros(len(S.me.polygons), bool))
        S.set(p, np.tile(np.eye(3), (n, 1, 1)) if rot is None else F.eul(rot), size, col, np.broadcast_to(np.asarray(e, float), (n,)).copy()); return S
# ---- inscriptions ----
def tex():
    if os.path.exists('tex/slab.png'): return
    f = ImageFont.truetype('../fonts/jetbrains-mono-500-normal.ttf', 19); im = Image.new('L', (1024, 2048), 0); d = ImageDraw.Draw(im); L = [l.rstrip()[:84] for l in open('../src/film.py') if l.strip()]
    for i in range(80): d.text((40, 24 + i * 25), L[(i + 20) % len(L)], font=f, fill=int(150 + 100 * ((i * 7) % 5 == 0)))
    im.save('tex/slab.png'); im = Image.new('L', (2048, 1024), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    for k in range(34):       # the orb speaks: bands of waveform
        y = 40 + k * 28; x = np.arange(0, 2048, 6); a = 11 * np.abs(np.sin(x * .0031 * (1 + k % 4) + k)) * r.uniform(.15, 1, len(x))
        for X, A in zip(x, a): d.line([(X, y - A), (X, y + A)], fill=int(120 + 11 * A), width=3)
    im.save('tex/orb.png')
def monument(w, who, p, sc=1., es=2.0):
    if who == 'claude':
        m = w.mat(DEEP['claude'] * .25, .35, emit=COL['claude'], es=es, tex='tex/slab.png'); a, b, h = 13 * sc, 4.5 * sc, 56 * sc; v, f = F.rbox(2 * a, 2 * b, h, 2.4 * sc, 4); v = v + [0, 0, h / 2]
        o = w.mesh(v + np.array(p), f, m, True, np.stack([v[:, 0] / (2 * a) + .5, v[:, 2] / h], 1)); return m
    m = w.mat(DEEP['gpt'] * .25, .3, emit=COL['gpt'], es=es, tex='tex/orb.png'); R = 19 * sc; n, k = 96, 48; th = np.linspace(0, 2 * np.pi, n + 1); ph = np.linspace(0, np.pi, k + 1); T, H = np.meshgrid(th, ph, indexing='ij'); v = np.stack([np.sin(H) * np.sin(T), -np.sin(H) * np.cos(T), np.cos(H)], -1).reshape(-1, 3) * R; i = np.arange((n + 1) * (k + 1)).reshape(n + 1, k + 1)
    c = np.array(p) + [0, 0, 34 * sc]; o = w.mesh(v, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, True, np.stack([T / (2 * np.pi), 1 - H / np.pi], -1).reshape(-1, 2)); o.location = c; w.anim.append(lambda t: setattr(o, 'rotation_euler', (0, 0, t * .08)))
    rm = w.mat((.02, .05, .05), .3, emit=ICE, es=es * 1.6)
    for rr, tl in ((1.38, .32), (1.62, -.2)):
        bpy.ops.mesh.primitive_torus_add(major_radius=R * rr, minor_radius=R * .012, major_segments=160, minor_segments=8, location=c, rotation=(tl, tl * .6, 0)); q = bpy.context.object; q.data.materials.append(rm); w.anim.append(lambda t, q=q, tl=tl: setattr(q, 'rotation_euler', (tl + .05 * math.sin(t * .5), tl * .6, t * .2)))
    return m
def figure(w, p, yaw=0, raise_=False, s=1.):
    """hooded traveller, built from a lathe with folds and a wind-blown cloak"""
    m = w.mat((.012, .012, .015), .8, bump=6); n, k = 40, 26; a = np.linspace(0, 2 * np.pi, n, endpoint=False); z = np.linspace(0, 1, k); rad = np.interp(z, [0, .25, .6, .78, .84, .88, .95, 1], [.44, .36, .27, .25, .13, .145, .13, .02]); A, Z = np.meshgrid(a, z, indexing='ij'); R = rad[None] * (1 + .10 * np.sin(A * 7 + Z * 3) * (1 - Z) + .05 * np.sin(A * 13))
    v0 = np.stack([R * np.cos(A), R * .8 * np.sin(A), Z * 1.8], -1).reshape(-1, 3); i = np.arange(n * k).reshape(n, k); j = np.roll(i, -1, 0); f = np.stack([i[:, :-1], j[:, :-1], j[:, 1:], i[:, 1:]], -1).reshape(-1, 4); o = w.mesh(v0, f, m)
    u = np.linspace(0, 1, 26); q = np.linspace(-1, 1, 14); U, Q = np.meshgrid(u, q, indexing='ij'); ii = np.arange(26 * 14).reshape(26, 14); cm = w.mat((.03, .012, .01), .85); c0 = np.zeros((26 * 14, 3)); cl = w.mesh(c0, np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4), cm)
    def an(t):
        sag = .55 * U ** 1.3; x = -.06 - U * (1.05 + .08 * np.sin(t * 2.1)) + .05 * np.sin(t * 7 - U * 8 + Q * 2) * U; zz = 1.16 + Q * (.30 + .34 * U) - sag * .9 + .09 * U * np.sin(t * 5.5 - U * 6 + Q * 1.5); y = -.16 - .05 * np.cos(Q * 2) + .20 * U * np.sin(t * 5 - U * 7 + Q); cl.data.vertices.foreach_set('co', np.stack([x, y, zz], -1).astype(np.float32).ravel()); cl.data.update()
    w.anim.append(an); M = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4); o.matrix_world = M; cl.matrix_world = M
    if raise_:
        bpy.ops.mesh.primitive_cone_add(radius1=.085, radius2=.055, depth=.85, location=(0, 0, 0)); a_ = bpy.context.object; a_.data.materials.append(m); a_.matrix_world = M @ Matrix.Translation((.27, 0, 1.78)) @ Matrix.Rotation(.18, 4, 'Y'); root, parts = F.hammer(); root.matrix_world = M @ Matrix.Translation((.37, 0, 2.95)) @ Matrix.Rotation(.10, 4, 'Y') @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Scale(.105, 4)
# ---- sets ----
def s_plain(w, o):
    who = o.get('who'); rock = w.mat((.05, .046, .045), .8, bump=.9)
    w.grid(-320, 320, -70, 480, 360, 400, lambda x, y: noise(x, y, 1) * 2.4 * np.clip(np.hypot(x * .8, y - 60) / 70, .10, 3) * np.clip((np.abs(y - 30) + np.abs(x) - 50) / 50, .16, 1) + 1.1 * np.exp(-(x ** 2 + y ** 2) / 30) + .25 * noise(x * 5, y * 5, 6) + np.clip((np.abs(x) - 70) / 60, 0, 9) ** 1.35 * 17 * (1 + noise(x * 2, y * 2, 3)), rock)
    fz = float(noise(np.array([0.]), np.array([0.]), 1)[0] * 2.4 * np.clip(60 / 70, .10, 3) * .16 + 1.1 + .25 * noise(np.array([0.]), np.array([0.]), 6)[0]); figure(w, (0, 0, fz - .1), .5)
    for k, x in ((who, 0),) if who and who != 'both' else (('gpt', -62), ('claude', 62)) if who else (): monument(w, k, (x, 125, -2), 1, o.get('es', 1.7) * 1.5); w.point((x, 104, 26), 260000 * o.get('es', 1.7), tuple(COL[k]), 9)
    c = COL[who] if who in COL else ICE; w.sky((.12, .17, .29), .36); w.sun((.35, -.85, -.32), 1.1, (.55, .7, 1)); w.fog(tuple(np.array([.020, .030, .048]) + (c * .028 if who in COL else 0)), .0075, .0022, 70); w.off = np.array([0, 0, fz])
def s_sea(w, o):
    bpy.ops.mesh.primitive_plane_add(size=2); q = bpy.context.object; m = q.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = 4; m.repeat_y = 4; m.resolution = 13; m.spatial_size = 80; m.wave_scale = o.get('h', 5.5); m.choppiness = 1.2; m.wind_velocity = 20; q.location = (-160, -60, 0); bpy.ops.object.shade_smooth(); w.anim.append(lambda t: setattr(m, 'time', t * .9)); q.data.materials.append(w.mat((.008, .022, .03), .16)); who = o['who']; monument(w, who, (0, 150, -6), .9, 2.8)
    hull = w.mat((.05, .03, .02), .6); v = np.array([(-.9, -2, 1), (.9, -2, 1), (0, 3, 1.3), (-.45, -1.7, 0), (.45, -1.7, 0), (0, 2, .15)]); b = w.mesh(v, [(0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3), (3, 4, 5), (0, 2, 1)], hull, False); mast = w.mesh(np.array([(-.05, 0, 1), (.05, 0, 1), (0, .07, 5), (0, .1, 4.9), (0, .1, 1.7), (1.5, -1.6, 1.7)]), [(0, 1, 2), (3, 4, 5)], w.mat((.5, .42, .33), .9, emit=COL[who], es=.05), False); L = w.point((0, 0, 2), 260, (1, .7, .35), .15)
    def an(t):
        M = Matrix.Translation((o.get('bx', 3), 12 + t % 60 * .25, 1.0 + 1.3 * math.sin(t * .9))) @ Matrix.Rotation(.14 * math.sin(t * .8), 4, 'Y') @ Matrix.Rotation(.16 * math.sin(t * .9 + 1), 4, 'X') @ Matrix.Scale(1.15, 4); b.matrix_world = M; mast.matrix_world = M; L.matrix_world = M @ Matrix.Translation((0, -1, 2.2))
    w.anim.append(an); w.sky((.10, .16, .27), .30); w.sun((.15, -.9, -.30), 1.3, (.55, .7, 1)); w.fog(tuple(np.array([.020, .032, .048]) + COL[who] * .035), .007, .002, 60)
def s_paint(w, o):
    """a plaster world that fills with colour"""
    h = lambda x, y: np.clip(np.abs(x + 14 * np.sin(y * .03)) / 26, 0, 1.6) ** 1.7 * 11 * (1 + .8 * noise(x * 1.6, y * 1.6, 5)) + np.clip((y - 150) / 90, 0, 3) ** 1.6 * 34 * (1 + .9 * noise(x * 1.4, y * 1.4, 8)) - .8
    X, Y = np.meshgrid(np.linspace(-170, 170, 300), np.linspace(-40, 330, 320), indexing='ij'); Z = h(X, Y); m = w.mat(attr=True, rough=.85, bump=.7); i = np.arange(300 * 320).reshape(300, 320); g = w.mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m); g.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    z = Z.ravel(); nx = np.gradient(Z, axis=0).ravel(); sl = np.abs(nx); grass, dry, rk, snow = lin("5C8A3A"), lin("C9A24B"), lin("6B5B52"), lin("F4F6FA"); n = (noise(X * 2, Y * 2, 4).ravel()[:, None] + .5); c = grass * (1 - clamp(n)) + dry * clamp(n); c = np.where((sl > 1.1)[:, None], rk, c); c = np.where((z > 46)[:, None], snow, c); plaster = np.array([.62, .62, .63]); R0 = np.hypot(X, Y - 20).ravel()
    w.sea = w.mesh(np.array([(-170, -40, .05), (170, -40, .05), (170, 330, .05), (-170, 330, .05)]), [(0, 1, 2, 3)], w.mat((.05, .22, .30), .08)); r = np.random.default_rng(6); N = 2600; tx, ty = r.uniform(-120, 120, N), r.uniform(-20, 250, N); tz = h(tx, ty); k = (tz > 1.2) & (tz < 34); tx, ty, tz = tx[k], ty[k], tz[k]; N = len(tx); cone = np.array([(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 6.28, 8)[:-1]] + [(0, 0, 3.1)]); T = F.Swarm('t', N, m, cone, [(q, (q + 1) % 7, 7) for q in range(7)]); ts = r.uniform(.7, 1.7, N); tc = np.array([lin("2F5D34"), lin("3F7A3C"), lin("C8702E"), lin("D9A13A")])[r.choice(4, N, p=[.4, .35, .13, .12])]; RT = np.hypot(tx, ty - 20)
    bm = w.mat(attr=True, rough=.5); B = 9; bp = np.stack([r.uniform(-55, 55, B), r.uniform(45, 150, B), r.uniform(24, 52, B)], 1); bp[0] = (9, 34, 15); th = np.linspace(0, 2 * np.pi, 17)[:-1]; zz = np.linspace(0, 1, 14); rr = np.interp(zz, [0, .12, .55, .8, .95, 1], [.16, .32, 1, .9, .45, 0]); bv = np.array([(a * math.cos(q), a * math.sin(q), (u - .4) * 2.7) for q in th for a, u in zip(rr, zz)]); bi = np.arange(16 * 14).reshape(16, 14); bj = np.roll(bi, -1, 0); bf = np.stack([bi[:, :-1], bj[:, :-1], bj[:, 1:], bi[:, 1:]], -1).reshape(-1, 4).tolist(); BL = F.Swarm('bl', B, bm, bv, bf); bc = np.array([lin(x) for x in ("E4572E", "F2C14E", "2E86AB", "F78154", "4D9078", "E4572E", "F2C14E", "B5446E", "2E86AB")]); bk = F.Swarm('bk', B, bm, *F.rbox(.35, .35, .3, .03, 1))
    def an(t):
        q = t - o['t0']; rad = o.get('r0', 0) + max(0, q - o.get('dl', .6)) * o.get('v', 42); f = clamp((rad - R0) / 9)[:, None]; edge = np.exp(-((rad - R0) / 5) ** 2) * (rad > 0) * 1.6; a = np.concatenate([plaster * (1 - f) + c * f, edge[:, None]], 1).astype(np.float32); g.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); g.data.update()
        f = clamp((rad - RT) / 7)[:, None]; gr = .55 + .45 * F.back(f[:, 0], 2); T.set(np.stack([tx, ty, tz - .2], 1), np.tile(np.eye(3), (N, 1, 1)), np.stack([ts, ts, ts], 1) * gr[:, None], plaster * .9 * (1 - f) + tc * f, np.zeros(N)); P = bp + [0, 0, 1] * np.stack([0 * bp[:, 0], 0 * bp[:, 0], np.sin(t * .6 + bp[:, 0])], 1) + np.array([.5, 0, .35]) * q; fb = clamp((rad - 20 - np.hypot(bp[:, 0], bp[:, 1] - 20) * .6) / 8)[:, None]; BL.set(P, np.tile(np.eye(3), (B, 1, 1)), np.full((B, 3), 2.9), plaster * (1 - fb) + bc * fb, .25 * fb[:, 0]); bk.set(P - [0, 0, 4.0], np.tile(np.eye(3), (B, 1, 1)), np.full((B, 3), 3.), np.full((B, 3), .12), np.zeros(B)); w.sea.hide_render = rad < 12
    w.anim.append(an); w.sky((.55, .68, .95), .55); w.sun((-.75, .35, -.42), 3.6, (1, .78, .52), .02); w.fog((.50, .46, .46), .0026, .0012, 60); w.day = 1
def s_data(w, o):
    """a landscape made of live bars: charts you could walk through"""
    n, d = 110, 120; gx, gy = np.meshgrid(np.arange(n), np.arange(d), indexing='ij'); gx, gy = gx.ravel(), gy.ravel(); m = w.mat(attr=True, rough=.4); P = np.stack([(gx - n / 2) * 1.25, gy * 1.25 - 20, 0 * gx], 1).astype(float); S = w.boxes(P, np.ones((len(P), 3)), np.ones((len(P), 3)), 0, m); b0 = noise(P[:, 0] * 2.2, P[:, 1] * 2.2, 9)
    def an(t):
        q = t - o['t0']; h = .4 + 7.5 * clamp(.45 + .55 * np.sin(P[:, 0] * .07 + q * .9 + 1.6 * b0) * np.cos(P[:, 1] * .055 - q * .7)) ** 1.8 + 1.2 * np.abs(b0); gr = F.back(clamp(q * 1.1 - np.hypot(P[:, 0], P[:, 1] - 10) / 60), 1.5) if o.get('grow') else 1; h = np.maximum(.1, h * gr); u = clamp(h / 8.5)[:, None]; c = np.where(u < .5, lin("23364A") + (COL['claude'] * .5 - lin("23364A")) * u * 2, COL['claude'] * .5 + (CREAM - COL['claude'] * .5) * (u * 2 - 1)); S.set(P + np.stack([0 * h, 0 * h, h / 2], 1), np.tile(np.eye(3), (len(P), 1, 1)), np.stack([0 * h + 1.02, 0 * h + 1.02, h], 1), c, clamp(u[:, 0] * 1.5 - .75) * 2.2)
    w.anim.append(an); w.sky((.2, .25, .4), .35); w.sun((.5, .5, -.6), 1.5, (1, .8, .6)); w.fog((.05, .035, .04), .007, .004, 30)
def s_city(w, o):
    r = np.random.default_rng(12); X, Y = np.meshgrid(np.arange(-13, 14), np.arange(0, 34), indexing='ij'); X, Y = X.ravel(), Y.ravel(); k = X != 0; X, Y = X[k], Y[k]; n = len(X); H = r.gamma(2.2, 9, n) + 8 + 26 * np.exp(-((np.abs(X) - 3) / 3) ** 2) * r.random(n); p = np.stack([X * 13 + np.sign(X) * 1, Y * 13., H / 2], 1); sz = np.stack([r.uniform(7, 10.5, n), r.uniform(7, 10.5, n), H], 1); who = o['who']; m = w.mat((.018, .02, .026), .35, emit=COL[who], es=1.7, windows=ICE if who == 'gpt' else CREAM)
    w.boxes(p, sz, np.full((n, 3), .02), 0, m); t_ = r.random(n) < .55; q = p[t_].copy(); q[:, 2] = H[t_] + 2.5; w.boxes(q, np.stack([sz[t_, 0] * .5, sz[t_, 1] * .5, 0 * H[t_] + 5], 1), np.full((t_.sum(), 3), .02), 0, m); w.mesh(np.array([(-400, -80, 0), (400, -80, 0), (400, 600, 0), (-400, 600, 0)]), [(0, 1, 2, 3)], w.mat((.02, .02, .024), .22)); monument(w, who, (0, 470, 0), 2.1, 1.8)
    C = 150; cx, cy, cd = r.choice([-2.6, 2.6], C), r.uniform(-20, 440, C), r.uniform(18, 34, C); cars = w.boxes(np.zeros((C, 3)), np.ones((C, 3)), np.ones((C, 3)), 3, w.mat(attr=True))
    def an(t): w.wave(o.get('w0', -30) + (t - o['t0']) * o.get('wv', 75)); s = np.sign(cx); y = (cy + s * cd * t) % 460 - 20; cars.set(np.stack([cx, y, 0 * y + .8], 1), np.tile(np.eye(3), (C, 1, 1)), np.tile([.35, 5., .3], (C, 1)), np.where((s > 0)[:, None], lin("FF5A3C"), lin("FFF1D0")), np.full(C, 7.))
    w.anim.append(an); w.sky((.09, .13, .24), .30); w.sc.cycles.samples = 2; w.sun((.3, .7, -.5), .35, (.5, .65, 1)); w.fog(tuple(np.array([.018, .026, .042]) + COL[who] * .03), .0055, .002, 90)
def s_library(w, o):
    r = np.random.default_rng(3); P, S_, C = [], [], []; pal = np.array([lin(x) for x in ("5B2E22", "7A4A2B", "2F3E46", "3B2F4A", "8A6B3D", "27403A", "6E2F2F")])
    for sd in (-1, 1):
        for lv in range(15):
            y = -12.
            while y < 150: d = r.uniform(.35, .95); h = r.uniform(2.3, 3.3); P.append((sd * (8.6 + lv * .28 + r.uniform(-.25, .25)), y, lv * 3.9 + h / 2 + .3)); S_.append((2.2, d * .92, h)); C.append(pal[r.integers(7)] * r.uniform(.6, 1.3)); y += d
    w.boxes(np.array(P), np.array(S_), np.array(C), 0, w.mat(attr=True, rough=.6)); sh = [((sd * (8.7 + lv * .28), 69, lv * 3.9), (3.2, 166, .3)) for sd in (-1, 1) for lv in range(16)]; w.boxes(np.array([a for a, _ in sh]), np.array([b for _, b in sh]), np.tile([.05, .03, .02], (32, 1)), 0, w.mat(attr=True)); w.mesh(np.array([(-12, -20, 0), (12, -20, 0), (12, 160, 0), (-12, 160, 0)]), [(0, 1, 2, 3)], w.mat((.04, .03, .025), .18)); who = o['who']; monument(w, who, (0, 150, 0), .5, 3.2); w.boxes(np.array([(-15.5, 69, 30), (15.5, 69, 30)]), np.array([(5, 180, 66)] * 2), np.full((2, 3), .01), 0, w.mat(attr=True)); w.point((0, 138, 14), 60000, tuple(COL[who] * .7 + .3), 6); w.point((0, -6, 22), 4200, (1, .72, .42), 3); figure(w, (0, 3, 0), .4)
    N = 900; a0, r0, y0, z0, v = r.uniform(0, 6.28, N), 1.2 + 5.4 * r.random(N) ** .7, r.uniform(-10, 140, N), r.uniform(-1, 1, N), r.uniform(9, 22, N); R0 = r.normal(size=(N, 3)) * 2; pg = w.boxes(np.zeros((N, 3)), np.ones((N, 3)), np.ones((N, 3)), 0, w.mat(attr=True, rough=.8))
    def an(t): t = o['t0'] + (t - o['t0']) * .22; y = (y0 + v * t) % 150 - 12; q = clamp((138 - y) / 60); a = a0 + t * .9 + y * .03; pg.set(np.stack([r0 * q * np.cos(a), y - 2000, 13 + 9 * q * np.sin(a) + z0], 1), F.eul(R0 + np.stack([t * 2 + a0, t * 1.3 + z0, a], 1)), np.tile([.62, .012, .86], (N, 1)), np.tile(CREAM, (N, 1)), .10 + .7 * (1 - q))
    w.anim.append(an); w.sky((.25, .22, .25), .10); w.fog(tuple(COL[who] * .05 + .012), .006, .006, 60)
def s_bridge(w, o):
    rock = w.mat((.055, .048, .045), .8, bump=.5); who = o['who']; G = 46
    for sd in (-1, 1): w.grid(-150, 150, (-90 if sd < 0 else G), (0 if sd < 0 else G + 200), 200, 130, lambda x, y: np.where((y > -2.5) & (y < G + 2.5), -90., 0) + noise(x * 2, y * 2, 4) * 2.2 * np.clip((np.abs(x) - 3) / 12, 0, 3) + np.clip((np.abs(x) - 30) / 40, 0, 4) ** 1.4 * 22 * (1 + .8 * noise(x * 2, y * 2, 6)), rock)
    monument(w, who, (0, 190, -2), 1, 3.0); w.point((0, 168, 30), 900000, tuple(COL[who]), 9); w.point((-30, 22, -40), 60000, tuple(COL[who]), 8); w.mesh(np.array([(-400, -20, -88), (400, -20, -88), (400, 80, -88), (-400, 80, -88)]), [(0, 1, 2, 3)], rock); lanes = o.get('lanes', (0,)); P = []; T = []; r = np.random.default_rng(8)
    for l, x in enumerate(lanes):
        for j in range(int(G / 1.0) + 3):
            for i in range(-2, 3): P.append((x + i * 1.0, j * 1.0 - 1, -.5)); T.append(j * .075 + abs(i) * .03 + l * .25 + r.random() * .12)
            for i in (-2, 2): P.append((x + i, j - 1., .45)); T.append(j * .075 + .25 + l * .25)
            if j % 2 == 0:
                dep = 1 + int(9 * abs(j / (G / 2) - 1) ** 2)
                for q in range(dep): P.append((x - 1.5, j - 1., -1.5 - q)); P.append((x + 1.5, j - 1., -1.5 - q)); T += [j * .075 + .1 + q * .03] * 2
    P, T = np.array(P, float), np.array(T); N = len(P); C0 = np.array([lin("8A8076"), lin("A3978A"), lin("6E665F"), COL[who] * .6])[r.choice(4, N, p=[.34, .33, .25, .08])]; E0 = (C0 == COL[who] * .6).all(1) * 1.6; S0 = r.normal(size=(N, 3)); B = w.boxes(P, np.ones((N, 3)), C0, 0, w.mat(attr=True, rough=.6), bev=.06); fig = figure(w, (lanes[0], -4, .0), 1.2)
    def an(t): k = clamp((t - o['t0'] + o.get('ad', 0) - T * o.get('sp', 1)) / .9); e = F.back(k, 1.1); B.set(P + (1 - e)[:, None] * (S0 * [16, 9, 9] + [0, 0, -26]), F.eul(S0 * 3 * (1 - clamp(k))[:, None]), np.full((N, 3), .95) * (k > 0)[:, None] + 1e-4, C0, E0 + 2.2 * np.exp(-((k - .97) / .05) ** 2) * (k < 1))
    w.anim.append(an); w.sky((.14, .19, .32), .45); w.sun((.5, -.55, -.5), 2.2, (.6, .72, 1)); w.fog(tuple(np.array([.022, .030, .046]) + COL[who] * .03), .0042, .0022, 50)
def s_hammer(w, o):
    root, parts = F.hammer(); root.matrix_world = Matrix.Translation((0, 0, 1.45)) @ Matrix.Rotation(.35, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'X'); rk = w.mat((.05, .045, .045), .75, bump=1.4, fog=False); w.grid(-40, 40, -30, 60, 260, 260, lambda x, y: noise(x * 6, y * 6, 2) * .5 * np.clip(np.hypot(x, y) / 4, .15, 2.5) - .1, rk); w.sky((.12, .16, .26), .22)
    def ar(p, e, c, s):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.color = c; l.size = s; q = bpy.data.objects.new('a', l); q.location = p; q.rotation_euler = (Vector((0, 0, 2.5)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); w.sc.collection.objects.link(q)
    ar((-9, 6, 7), 1900, (1, .42, .16), 4); ar((9, 5, 9), 1700, (.45, .65, 1), 4); ar((-3, -9, 5), 260, (1, .8, .65), 5); w.sc.cycles.samples = 4
def s_peak(w, o):
    rk = w.mat((.05, .045, .045), .8, bump=1.1); pk = lambda x, y: -np.hypot(x, y * .9) ** 1.06 * 1.45 * (1 + .30 * noise(x * 5, y * 5, 2)) + 1.1 * noise(x * 9, y * 9, 5) * np.clip(np.hypot(x, y) / 3, 0, 1); w.grid(-60, 60, -60, 60, 320, 320, pk, rk); w.grid(-500, 500, 40, 900, 260, 240, lambda x, y: -90 + np.abs(noise(x * .8, y * .8, 7)) * 75, rk)
    figure(w, (0, 0, float(pk(np.array([0.]), np.array([0.]))[0]) - .05), 0, True); w.a = monument(w, 'gpt', (-150, 330, -40), 1.6, 3.4); monument(w, 'claude', (150, 330, -52), 1.6, 3.4); w.sky((.12, .17, .30), .25); w.sun((.45, -.8, -.25), 2.2, (.6, .75, 1)); w.point((.4, -.6, 5.2), 90, (.7, .85, 1), .2); w.fog((.03, .036, .052), .004, .0022, 40)
SETS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('s_')}
# ---- shots: id, start, end, set, options, camera from/to (pos, target, lens), frame step ----
V = lambda p, t, l: (p, t, l)
SHOTS = [
 ('a01', 0, 4.8, 'plain', {}, V((2.6, -12, 1.6), (0, 40, 9), 26), V((1.6, -7.5, 1.3), (0, 40, 9.5), 26), 4), ('a02', 4.8, 9.6, 'plain', dict(who='both', es=1.5), V((0, -26, 9), (0, 80, 20), 24), V((0, -19, 6), (0, 80, 20), 24), 4),
 ('a03', 9.6, 14.4, 'plain', dict(who='gpt'), V((-1.5, -5.0, .7), (0, 80, 17), 22), V((-.9, -7.5, .9), (0, 80, 22), 22), 4), ('a04', 14.4, 19.2, 'sea', dict(who='gpt'), V((22, -24, 7), (2, 90, 17), 30), V((6, -30, 11), (1, 90, 18), 30), 2), ('a05', 19.2, 26.4, 'plain', dict(who='both', es=1.7), V((34, 30, 22), (-10, 120, 22), 26), V((8, 18, 30), (0, 125, 22), 26), 4),
 ('a06', 28.8, 36.0, 'sea', dict(who='gpt', h=3.2, bx=0), V((-4, -14, 4.2), (0, 60, 11), 32), V((3, -6, 5.5), (0, 60, 13), 32), 2), ('a07', 36.0, 43.2, 'sea', dict(who='gpt', h=3.2, bx=-4), V((-50, 70, 12), (0, 150, 24), 35), V((-20, 50, 9), (0, 150, 27), 32), 2), ('a08', 43.2, 48, 'plain', dict(who='gpt', es=2.2), V((0, 62, 3), (0, 125, 32), 24), V((0, 78, 3), (0, 125, 35), 20), 3),
 ('a09', 50.4, 57.6, 'paint', dict(dl=1.0, v=34), V((-3, -26, 9), (2, 60, 12), 24), V((3, -12, 15), (2, 70, 13), 24), 2), ('a10', 57.6, 63.6, 'paint', dict(r0=400), V((30, 4, 26), (-6, 90, 20), 28), V((12, 14, 30), (-4, 100, 22), 28), 3), ('a11', 63.6, 72, 'paint', dict(r0=400), V((-22, 34, 5), (16, 130, 24), 30), V((-8, 44, 12), (10, 140, 26), 30), 3),
 ('a12', 74.4, 81.6, 'city', dict(who='gpt', w0=-60, wv=62), V((0, -34, 12), (0, 120, 18), 24), V((0, 12, 9), (0, 160, 24), 24), 2), ('a13', 81.6, 87, 'city', dict(who='gpt', w0=500), V((70, 20, 95), (0, 190, 10), 26), V((30, 50, 105), (0, 230, 20), 26), 3), ('a14', 87, 96, 'city', dict(who='gpt', w0=500), V((-4, 150, 3), (0, 300, 50), 20), V((4, 205, 14), (0, 400, 62), 22), 4),
 ('a15', 98.4, 105.6, 'library', dict(who='gpt'), V((1.4, -9, 2.2), (0, 60, 15), 22), V((.6, -3.5, 4.5), (0, 60, 15), 22), 10), ('a16', 105.6, 111.6, 'library', dict(who='gpt'), V((-4, 20, 30), (1, 90, 10), 24), V((-1, 42, 22), (0, 110, 13), 24), 10), ('a17', 111.6, 120, 'library', dict(who='gpt'), V((0, 78, 8), (0, 150, 15), 26), V((0, 104, 10), (0, 150, 16), 26), 10),
 ('a18', 122.4, 130.8, 'bridge', dict(who='gpt', sp=1.5), V((-9, -14, 5), (0, 40, 3), 26), V((-4, -12, 7), (0, 60, 7), 26), 4), ('a19', 130.8, 137, 'bridge', dict(who='gpt', sp=1, ad=.6), V((40, -2, 7), (0, 30, -3), 28), V((31, -8, 14), (0, 36, 1), 28), 4), ('a20', 137, 144, 'bridge', dict(who='gpt', ad=20), V((0, -9, 2.6), (0, 80, 14), 24), V((0, 12, 3.4), (0, 120, 22), 24), 4),
 ('a21', 144, 153.6, 'plain', dict(who='gpt', es=.55), V((-30, 40, 3), (0, 125, 26), 26), V((-22, 52, 3), (0, 125, 30), 26), 6), ('a22', 153.6, 160.8, 'plain', dict(who='both', es=.55), V((0, -6, 1.6), (0, 80, 17), 20), V((0, -4, 1.5), (0, 80, 17), 20), 6),
 ('a23', 160.8, 166.2, 'sea', dict(who='gpt', bx=4), V((-26, -8, 15), (4, 90, 17), 30), V((-12, -18, 9), (2, 90, 18), 30), 6), ('a24', 166.2, 170.2, 'paint', dict(r0=400), V((0, 10, 46), (0, 120, 18), 24), V((0, 30, 40), (0, 140, 20), 24), 4), ('a25', 170.2, 175.2, 'plain', dict(who='gpt', es=2.3), V((2, -12, 2), (0, 90, 24), 24), V((1, -7, 1.6), (0, 90, 26), 24), 6),
 ('b01', 180, 184.8, 'plain', dict(who='both', es=1.5), V((-10, 60, 30), (30, 125, 20), 26), V((20, 52, 22), (58, 125, 22), 26), 6), ('b02', 184.8, 189.6, 'plain', {}, V((1.1, -3.4, 1.8), (-.2, 20, 4), 28), V((.8, -2.8, 1.7), (-.1, 20, 4.6), 28), 6),
 ('b03', 189.6, 194.4, 'plain', dict(who='claude'), V((-1.5, -5.0, .7), (0, 80, 17), 22), V((-.9, -7.5, .9), (0, 80, 22), 22), 6), ('b04', 194.4, 199.2, 'sea', dict(who='claude'), V((-22, -24, 7), (-2, 90, 17), 30), V((-6, -30, 11), (-1, 90, 18), 30), 6), ('b05', 199.2, 206.4, 'plain', dict(who='claude', es=1.9), V((40, 50, 3), (0, 125, 26), 22), V((26, 66, 4), (0, 125, 32), 20), 8),
 ('b06', 208.8, 214, 'sea', dict(who='claude', h=3.2, bx=0), V((4, -14, 4.2), (0, 60, 11), 32), V((-3, -6, 5.5), (0, 60, 13), 32), 6), ('b07', 214, 220.8, 'sea', dict(who='both2', h=3.2) if 0 else dict(who='gpt', h=3.2, bx=5), V((40, 50, 8), (0, 150, 26), 32), V((24, 40, 11), (0, 150, 28), 32), 6), ('b08', 220.8, 228, 'plain', dict(who='claude', es=2.6), V((-3, 84, 10), (-2, 125, 26), 24), V((-1, 92, 26), (0, 125, 32), 24), 8),
 ('b09', 230.4, 236.4, 'data', dict(grow=1), V((0, -32, 9), (0, 40, 3), 24), V((0, -20, 13), (0, 50, 3), 24), 6), ('b10', 236.4, 243.2, 'data', {}, V((-44, 8, 6), (20, 70, 2), 24), V((-26, 20, 11), (20, 80, 2), 24), 6),
 ('b12', 254.4, 261.6, 'city', dict(who='claude', w0=-60, wv=62), V((0, -34, 12), (0, 120, 18), 24), V((0, 12, 9), (0, 160, 24), 24), 6), ('b13', 261.6, 267.2, 'city', dict(who='claude', w0=500), V((-70, 20, 95), (0, 190, 10), 26), V((-30, 50, 105), (0, 230, 20), 26), 6), ('b14', 267.2, 271.2, 'hammer', {}, V((-3.6, -7.5, 1.0), (.2, 0, 1.6), 42), V((-1.6, -8, 1.3), (.1, 0, 1.7), 42), 6), ('b15', 271.2, 276, 'hammer', {}, V((7, -13, 2.0), (0, 0, 4.4), 30), V((3.5, -15, 1.2), (0, 0, 4.7), 30), 6),
 ('b16', 278.4, 284.4, 'library', dict(who='claude'), V((-1.4, -9, 2.2), (0, 60, 15), 22), V((-.6, -3.5, 4.5), (0, 60, 15), 22), 10), ('b17', 284.4, 291, 'library', dict(who='claude'), V((4, 20, 30), (-1, 90, 10), 24), V((1, 42, 22), (0, 110, 13), 24), 10), ('b18', 291, 300, 'library', dict(who='claude'), V((0, 78, 8), (0, 150, 13), 26), V((0, 104, 10), (0, 150, 14), 26), 10),
 ('b19', 302.4, 309, 'bridge', dict(who='claude', sp=1.3), V((9, -14, 5), (0, 40, 3), 26), V((4, -12, 7), (0, 60, 7), 26), 5), ('b20', 309, 316, 'bridge', dict(who='claude', lanes=(0, -16, 16, 32, -32), sp=1, ad=.5), V((-50, -14, 26), (0, 30, -4), 26), V((-26, -26, 30), (2, 34, -2), 26), 5), ('b21', 316, 324, 'bridge', dict(who='claude', lanes=(0, -16, 16), ad=20), V((0, -9, 2.6), (0, 80, 14), 24), V((0, 12, 3.4), (0, 120, 22), 24), 5),
 ('b22', 324, 328.2, 'plain', dict(who='claude', es=.55), V((30, 40, 3), (0, 125, 26), 26), V((24, 48, 3), (0, 125, 29), 26), 8), ('b23', 345, 351, 'peak', {}, V((0, -44, 2), (0, 100, 8), 26), V((0, -30, 0), (0, 100, 12), 26), 8), ('b24', 351, 354.8, 'hammer', {}, V((0, -5.2, 5.6), (0, 0, 5.2), 40), V((.4, -6.2, 3.2), (0, 0, 2.6), 36), 6), ('b25', 354.8, 360, 'peak', {}, V((-1.5, -7.5, .6), (.2, 20, 7.2), 24), V((1.3, -9.5, .1), (.2, 20, 7.6), 24), 8),
]
def cam(shot, t):
    _, a, b, st, o, A, B, step = shot; k = clamp((t - a) / (b - a)); k = k * .8 + ease(k) * .2; p, q, l = (np.array(A[i], float) + (np.array(B[i], float) - np.array(A[i], float)) * k for i in range(3)); return p, q, float(l)
if __name__ == '__main__':
    out, wpx, spp, mode, wk, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); ids = sys.argv[7:]; os.makedirs(out, exist_ok=True); tex(); J = []
    for s in SHOTS:
        if ids and s[0] not in ids: continue
        a, b = round(s[1] * FPS), round(s[2] * FPS); J.append((s, [round((a * (1 - q) + b * q)) for q in map(float, mode[1:].split(','))] if mode[0] == 'p' else sorted(set(list(range(a, b, s[7])) + [b - 1]))))
    for n, (s, fr) in enumerate(J):
        if mode[0] == 'p' and n % nw != wk: continue
        if mode[0] != 'p': fr = fr[wk::nw]
        fr = [f for f in fr if not os.path.exists(f'{out}/{f:05d}.png')]
        if not fr: continue
        w = W(spp, wpx); o = dict(s[4], t0=s[1]); w.off = np.zeros(3); SETS[s[3]](w, o)
        for f in fr:
            t = f / FPS; p, q, l = cam(s, t); p = p + w.off; w.cam.location = p; w.cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); w.cam.data.lens = l
            for fn in w.anim: fn(t)
            tmp = f'{out}/.t{wk}_{f}.png'; w.sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f'{out}/{f:05d}.png')
        print('shot', s[0], flush=True)
