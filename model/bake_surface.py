"""Gives every part its own place on a sheet (second UV set) and bakes edges, recesses and rounded normals. After the Fennek's script of the same name.
Six sheets: Truck (frame, drive and what hangs on them), Bed (bed with its boards, tank), Front (outside of the cab), Cab (inside of the cab), Gear (wheel, canvas, benches) and Gun (MG3 and its ring). Painted parts keep the camouflage in the first UV set, plain-colour parts take their colour from the sheet.
Run after export_kat1.py: blender -b export/kat1_export.blend -P bake_surface.py   -> export/surf_*.png, the .fbx files again, pixels per metre in manifest.json
The same with export/kat1_export_7t.blend, after the 5 t: two sheets of its own (Truck7, Bed7); the inside of the cab takes its places on the sheet Cab from the 5 t (export/cab_uv.npz). export/kat1_export_gun.blend: only the sheet Gun.
export/kat1_export.blend with -- body: only the outside of the 5 t body (Truck, Bed, Front), enough as long as the inside of the cab is unchanged. Afterwards bake 7 t and 10 t: they take the places on the sheet Front from the 5 t (export/front_uv.npz)"""
import bpy, bmesh, json, math, os, re, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
OUT = os.path.dirname(bpy.data.filepath); FBX = os.path.join(OUT, '..', '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1'); SIZE = 4096; O = bpy.data.objects; sc = bpy.context.scene; t0 = time.time()
say = lambda *a: print('SURF %5.1f s' % (time.time() - t0), *a, flush=True)
TAIL = re.search(r'kat1_export(\w*)\.blend', bpy.data.filepath)[1]; FIVE = not TAIL; GUN = TAIL == '_gun'; MANIFEST = os.path.join(OUT, f'manifest{"" if GUN else TAIL}.json'); CABUV = os.path.join(OUT, 'cab_uv.npz'); FRONTUV = os.path.join(OUT, 'front_uv.npz')
SHEETS = ('Truck', 'Bed', 'Front', 'Cab', 'Gear', 'Gun') if FIVE else ('Gun',) if GUN else ('Trailer',) if TAIL == '_miv' else ('Shelter', 'Post') if TAIL == '_shelter' else ('Workshop',) if TAIL == '_workshop' else ('Truck' + TAIL[1:-1], 'Bed' + TAIL[1:-1]); LODS = {}
ONLY = FIVE and 'body' in sys.argv      # only the outside of the 5 t body: inside of the cab, wheels and gun keep their models, places and sheets, so 7 t and 10 t need no new bake
if ONLY: SHEETS = ('Truck', 'Bed', 'Front')
for o in O:
    m = re.match(r'(KAT1_(?:\d+t_|MiV_|Shelter_|Workshop_)?(?:Body|Wheel|Canvas|Benches|Mount|MG3|Hatch|Hook|Cable|Tank|Mine|Load|Antennas|Ladder|Ladder_Rail|Door|Room))_LOD(\d)$', o.name)
    if o.type == 'MESH' and m and (not ONLY or m[1] == 'KAT1_Body'): LODS.setdefault(m[1], {})[int(m[2])] = o
BASE = {n: LODS[n][0] for k in ('Body', 'Wheel', 'Canvas', 'Benches', 'Mount', 'MG3', 'Hatch', 'Hook', 'Cable', 'Tank', 'Mine', 'Load', 'Antennas', 'Ladder', 'Ladder_Rail', 'Door', 'Room') for n in LODS if n.endswith('_' + k)}; LIFT = json.load(open(MANIFEST))['lift']; BODY = next(iter(BASE))
PICTURE = ('Glass', 'Dials', 'Radio', 'Load_Class', 'Placards', 'Text_Tank', 'Number_Plate', 'Plate_Digit', 'Sign_')      # not on the sheets
for o in bpy.context.view_layer.objects: o.hide_set(False); o.select_set(False)


def geometry(me, s=''):
    """corners, faces, normals, and which faces lie on sheet s (nothing: on any)"""
    n = len(me.polygons); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); lv = np.empty(n * 3, 'i4'); me.loops.foreach_get('vertex_index', lv); no = np.empty(n * 3, 'f4'); me.polygons.foreach_get('normal', no); mi = np.empty(n, 'i4'); me.polygons.foreach_get('material_index', mi)
    return v.reshape(-1, 3), lv.reshape(-1, 3), no.reshape(-1, 3), np.array([not m.name.startswith(PICTURE) and m.name.endswith(s) for m in me.materials])[mi]


def swatches(me): a = np.empty(len(me.polygons), 'i4'); me.attributes['swatch'].data.foreach_get('value', a); return a
def getuv(me, layer): a = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[layer].data.foreach_get('uv', a); return a.reshape(-1, 3, 2)
def setuv(me, layer, a): me.uv_layers[layer].data.foreach_set('uv', a.astype('f4').ravel())


# ---- unwrap: flat projections, all in the same scale; faces nobody can see get little room
rng = np.random.default_rng(1); D = rng.normal(size=(24, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]


def seen(me):
    v, lv, no, sh = geometry(me); cab = geometry(me, '_Cab')[3]; c = v[lv].mean(1); tree = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(k) for k in t) for t in lv[sh]]); vis = np.ones(len(lv), bool)
    for i in np.nonzero(sh)[0]:
        n = Vector(no[i]); p = Vector(c[i]) + n * .003
        vis[i] = any(tree.ray_cast(p, d if d.dot(n) > 0 else -d, .15 if cab[i] else 4)[0] is None for d in D)
    return vis


VIS = {n: seen(o.data) for n, o in BASE.items()}; say('visible', {n: round(float(v.mean()), 2) for n, v in VIS.items()})


def islands(lv, uv, sel):
    """number of the connected UV piece of every selected face"""
    par = {}
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    q = np.round(uv * 200000).astype('i8'); idx = np.nonzero(sel)[0]; key = lambda i, j: (int(lv[i, j]), int(q[i, j, 0]), int(q[i, j, 1]))
    for i in idx:
        k = [key(i, j) for j in range(3)]
        for a in k: par.setdefault(a, a)
        r = find(k[0])
        for a in k[1:]: par[find(a)] = r
    num = {}; out = np.full(len(lv), -1)
    for i in idx: out[i] = num.setdefault(find(key(i, 0)), len(num))
    return out, len(num)


area3 = lambda v, lv: np.linalg.norm(np.cross(v[lv[:, 1]] - v[lv[:, 0]], v[lv[:, 2]] - v[lv[:, 0]]), axis=1) / 2
def area2(uv): a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


# ---- twins: parts that repeat (boards left and right, planks, axles, bolts, chains) take the place of the first of their kind, so everything on the sheet gets sharper
def twins(n, s):
    """per face: the face of the other part whose place it takes (-1: none), and how the part is turned"""
    v, lv, no, sel = geometry(BASE[n].data, '_' + s); sw = swatches(BASE[n].data); ar = area3(v, lv); like = np.full(len(lv), -1); turn = np.ones((len(lv), 2)); mid = np.zeros((len(lv), 2, 3))
    w = np.unique(np.round(v * 20000).astype('i8'), axis=0, return_inverse=True)[1].ravel()[lv]; lab = np.arange(w.max() + 1)
    while True:                                                # parts: faces that hang together
        new = lab.copy(); np.minimum.at(new, w.ravel(), np.repeat(lab[w].min(1), 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    f = np.nonzero(sel)[0]; part = lab[w[f, 0]]; f = f[np.argsort(part, kind='stable')]; part = np.sort(part); kinds = {}
    for q in np.split(f, np.nonzero(np.diff(part))[0] + 1):
        X = v[lv[q]].reshape(-1, 3); a, b = X.min(0), X.max(0); kinds.setdefault((len(q), *np.round(b - a, 2), *np.unique(sw[q])), []).append((q, (a + b) / 2, ar[q].sum(), (ar * VIS[n])[q].sum()))
    count = [0, 0]
    for group in kinds.values():
        first = []                                             # those with a place of their own; the one in full view comes first
        for q, c, size, seen_ in sorted(group, key=lambda g: -g[3]):
            for one in first:
                r, c0, size0, tree, points, used = one; across = c[0] * c0[0] < 0 and not used or max(abs(c[0]), abs(c0[0])) < .06
                if abs(size - size0) > .01 * size0 or abs(c[2] - c0[2]) > .15 or size > .4 and not across: continue      # dust depends on the height; large ones share only across the truck, where nobody sees both
                for t in ((1, 1), (-1, -1), (-1, 1), (1, -1)):      # turned before mirrored
                    k = np.array((*t, 1)); X = (v[np.unique(lv[q])] - c) * k + c0
                    if any(points.find(Vector(p))[2] > .0006 for p in X): continue
                    m = [next((r[j] for _, _, j, _ in sorted(tree.find_nearest_range(Vector(p), .002), key=lambda h: h[3]) if no[r[j]] @ g > .985 and sw[r[j]] == z), -1) for p, g, z in zip((v[lv[q]].mean(1) - c) * k + c0, no[q] * k, sw[q])]
                    if min(m) < 0: continue
                    like[q] = m; turn[q] = t; mid[q] = c, c0; one[5] += 1; count[t[0] * t[1] < 0] += 1; break
                else: continue
                break
            else:
                pts = np.unique(lv[q]); points = KDTree(len(pts)); [points.insert(Vector(v[i]), j) for j, i in enumerate(pts)]; points.balance()
                at = np.searchsorted(pts, lv[q]); first.append([q, c, size, BVHTree.FromPolygons([tuple(x) for x in v[pts]], [tuple(int(k) for k in t) for t in at]), points, 0])
    say(s, n, 'twins', count[0], 'mirrored', count[1], 'of', sum(map(len, kinds.values())), 'parts, %.0f of %.0f m2' % (ar[like >= 0].sum(), ar[sel].sum())); return like, turn, mid


def planes(v, lv, uv, isl, cnt, f):
    """every piece of the sheet as a projection: corner -> place"""
    A = np.zeros((cnt, 4, 2)); order = f[np.argsort(isl[f])]; cut = np.searchsorted(isl[order], np.arange(cnt + 1))
    for i in range(cnt):
        q = order[cut[i]:cut[i + 1]]; X = v[lv[q]].reshape(-1, 3).astype('f8'); m = X.mean(0); Y = uv[q].reshape(-1, 2).astype('f8'); my = Y.mean(0); B = np.linalg.lstsq(X - m, Y - my, rcond=1e-5)[0]; A[i, :3] = B; A[i, 3] = my - m @ B
    return A


TWIN = {n: np.zeros(len(o.data.polygons), bool) for n, o in BASE.items()}; ISL, METRES = {}, {}; BOOST = {'KAT1_Wheel': 1.5, 'KAT1_Canvas': .8, 'KAT1_7t_Canvas': .8, 'KAT1_MG3': 1.5, 'KAT1_MiV_Mine': 1.6, 'KAT1_MiV_Load': .6, 'KAT1_Shelter_Room': 1.3, 'KAT1_Workshop_Room': 1.3}; LARGE = {20: .32, 21: .32, 6: .25}      # everybody looks at the wheels, and four of them share one place
for s in SHEETS:
    G = [(n, o) for n, o in BASE.items() if geometry(o.data, '_' + s)[3].any()]; bpy.ops.object.select_all(action='DESELECT')
    for n, o in G:
        sh = geometry(o.data, '_' + s)[3]; me = o.data; me.uv_layers.active = me.uv_layers['UV_Metres']; me.polygons.foreach_set('hide', ~sh); o.select_set(True)
    bpy.context.view_layer.objects.active = G[0][1]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); say(s, 'projected')
    for n, o in G:                                             # rescale every piece around its corner
        v, lv, no, sel = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres'); isl, cnt = islands(lv, uv, sel); f = isl >= 0; ar = area3(v, lv)
        vis = np.bincount(isl[f], (ar * VIS[n])[f], cnt) / np.maximum(np.bincount(isl[f], ar[f], cnt), 1e-12); k = np.where(vis > .02, 1., .2) * BOOST.get(n, 1)
        if s.startswith(('Truck', 'Bed')): k *= np.where(np.bincount(isl[f], (ar * no[:, 2])[f], cnt) < -.7 * np.bincount(isl[f], ar[f], cnt), .5, 1)      # undersides: only seen from below
        if n.endswith('_Room'): one = np.zeros(cnt, int); one[isl[f]] = swatches(o.data)[f]; k *= [LARGE.get(int(i), 1) for i in one]      # inside of the cabin: plain walls, floor and board leave their room on the sheet to everything else
        lo = np.full((cnt, 2), 1e9); np.minimum.at(lo, np.repeat(isl[f], 3), uv[f].reshape(-1, 2)); uv[f] = lo[isl[f]][:, None] + (uv[f] - lo[isl[f]][:, None]) * k[isl[f]][:, None, None]; setuv(o.data, 'UV_Metres', uv)
    LIKE = {n: twins(n, s) for n, o in G if s.startswith(('Truck', 'Bed'))}
    for n, t in LIKE.items(): TWIN[n] |= t[0] >= 0; BASE[n].data.polygons.foreach_set('hide', ~geometry(BASE[n].data, '_' + s)[3] | (t[0] >= 0))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method='CONCAVE', scale=True, margin_method='FRACTION', margin=.0006); bpy.ops.object.mode_set(mode='OBJECT'); fill = 0
    for n, o in G:
        v, lv, no, f = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres')
        if n in LIKE:
            like, turn, mid = LIKE[n]; q = np.nonzero(like >= 0)[0]; own = f & (like < 0); isl, cnt = islands(lv, uv, own); A = planes(v, lv, uv, isl, cnt, np.nonzero(own)[0]); X = (v[lv[q]] - mid[q, 0][:, None]) * np.append(turn[q], np.ones((len(q), 1)), 1)[:, None] + mid[q, 1][:, None]; B = A[isl[like[q]]]
            uv[q] = np.einsum('nij,njk->nik', X, B[:, :3]) + B[:, 3][:, None]; setuv(o.data, 'UV_Metres', uv)
        ISL[n, s] = islands(lv, uv, f); a, b = area3(v, lv), area2(uv); fill += b[f & ~TWIN[n]].sum(); w = f & VIS[n] & (a > np.median(a[f])); px = float(np.median(np.sqrt(b[w] / a[w])) * SIZE)
        say(s, n, 'pieces', ISL[n, s][1], 'pixels per metre %.0f' % px); METRES.setdefault(s, round(SIZE / px, 1)); o.data.polygons.foreach_set('hide', np.zeros(len(o.data.polygons), bool))
    say(s, 'sheet used %.0f %%' % (fill * 100))

# ---- lower detail levels: every face goes to the piece of the nearest face that looks the same way


def pattern(n, s): me = LODS[n][0].data; return *geometry(me, '_' + s), getuv(me, 'UV_Metres'), swatches(me), *ISL[n, s]


if FIVE:
    if not ONLY: np.savez(CABUV, *pattern(BODY, 'Cab'))
    np.savez(FRONTUV, *pattern(BODY, 'Front'))
SHARED = [('Cab', CABUV, .03)] * (ONLY or TAIL in ('_7t', '_10t')) + [('Front', FRONTUV, .002)] * (TAIL in ('_7t', '_10t'))
if SHARED:      # the cab is the same inside and outside: take over the places face by face, by the corners. The body of the 5 t alone keeps those of its inside
    for s, file, most in SHARED:
        q = np.load(file); q = [q[f'arr_{i}'] for i in range(8)]; q[7] = int(q[7]); ISL[BODY, s] = q; me = BASE[BODY].data; v, lv, no, sh = geometry(me, '_' + s); uv = getuv(me, 'UV_Metres'); key = lambda p: tuple(int(x) for x in np.round(p * 5000)); there = {}
        for i in np.nonzero(q[3])[0]: k = [key(q[0][c]) for c in q[1][i]]; there.setdefault(tuple(sorted(k)), dict(zip(k, q[4][i])))
        miss = 0; first = {}
        for i in np.nonzero(sh)[0]:
            k = [key(v[c]) for c in lv[i]]; g = there.get(tuple(sorted(k)))
            if g: uv[i] = [g[c] for c in k]
            else: miss += 1; first.setdefault(tuple(np.round(v[lv[i]].mean(0), 1)), 0); first[tuple(np.round(v[lv[i]].mean(0), 1))] += 1
        setuv(me, 'UV_Metres', uv); say(s + ': faces', int(sh.sum()), 'without a twin on the 5 t', miss, sorted(first.items(), key=lambda x: -x[1])[:4])
        if miss > sh.sum() * most: raise SystemExit('the cab differs from that of the 5 t: run its export and bake first')
for (n, s) in ISL:
    d = LODS[n]; v0, lv0, no0, sh0, uv0, s0, isl, cnt = ISL[n, s] if len(ISL[n, s]) == 8 else pattern(n, s); f = np.nonzero(sh0)[0]
    A = planes(v0, lv0, uv0, isl, cnt, f)
    tree = BVHTree.FromPolygons([tuple(x) for x in v0], [tuple(int(k) for k in lv0[i]) for i in f])
    for k, o in d.items():
        if not k: continue
        v, lv, no, sh = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres'); c = v[lv].mean(1); sw = np.empty(len(lv), 'i4'); o.data.attributes['swatch'].data.foreach_get('value', sw)
        for i in np.nonzero(sh)[0]:
            best, w = None, 1e9
            for r in (.02, .08, .4):
                for co, _, j, dist in tree.find_nearest_range(Vector(c[i]), r):
                    cost = dist + .12 * (1 - float(no0[f[j]] @ no[i])) + .5 * (s0[f[j]] != sw[i])      # the same colour first
                    if cost < w: w, best = cost, j
                if best is not None and w < .5: break
            if best is None: best = tree.find_nearest(Vector(c[i]))[2]
            B = A[isl[f[best]]]; uv[i] = v[lv[i]] @ B[:3] + B[3]
        setuv(o.data, 'UV_Metres', np.clip(uv, -4, 4))
say('lower levels done')
for n, d in LODS.items():      # plain colours: the sheet carries the colour, so both sets are the same
    for o in d.values(): sw = np.empty(len(o.data.polygons), 'i4'); o.data.attributes['swatch'].data.foreach_get('value', sw); q = (sw != 40) & geometry(o.data)[3]; a, b = getuv(o.data, 'UVMap'), getuv(o.data, 'UV_Metres'); a[q] = b[q]; setuv(o.data, 'UVMap', a)

# ---- bake; every model stands alone so that it only shades itself
for o in O: o.hide_render = True
B = []
for i, (n, o) in enumerate(BASE.items()):
    q = O.new('bake_' + n, o.data.copy()); sc.collection.objects.link(q); q.location = (60 * i, 0, LIFT.get(n, 0)); q.data.uv_layers.active = q.data.uv_layers['UV_Metres']; q.data.uv_layers['UV_Metres'].active_render = True; B.append(q)
    if TWIN[n].any():                                          # twins only shade the others, their place is baked once
        mi = np.empty(len(q.data.polygons), 'i4'); q.data.polygons.foreach_get('material_index', mi); mi[TWIN[n]] = len(q.data.materials); q.data.materials.append(bpy.data.materials.get('Parts_Twin') or bpy.data.materials.new('Parts_Twin')); q.data.polygons.foreach_set('material_index', mi)
    k = [i for i, m in enumerate(q.data.materials) if m.name.startswith(('Dials', 'Radio') + PICTURE[3:])]; b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b, geom=[p for p in b.faces if p.material_index in k], context='FACES'); b.to_mesh(q.data); b.free()      # pictures would darken the paint behind them
    q.data.attributes.new('turns', 'FLOAT', 'FACE').data.foreach_set('value', np.full(len(q.data.polygons), float(n == 'KAT1_Wheel'), 'f4'))      # a wheel turns: no dust from below
img = {(s, k): bpy.data.images.new(f'surf_{s}_{k}', SIZE, SIZE, alpha=False, float_buffer=False) for s in SHEETS for k in 'ABN'}
for im in img.values(): im.colorspace_settings.name = 'Non-Color'
dummy = bpy.data.images.new('dummy', 16, 16); NODE = []
for m in {m for q in B for m in q.data.materials}:
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; out = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeTexImage'); t.image = dummy; T.nodes.active = t
    if m.name.startswith(PICTURE): L(N('ShaderNodeBsdfTransparent').outputs[0], out.inputs[0]); continue
    s = m.name.split('_')[1]

    def calc(op, a, b, clamp=False):
        n_ = N('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n_.inputs[i].default_value = x
            else: L(x, n_.inputs[i])
        return n_.outputs[0]
    def ao(dist): a = N('ShaderNodeAmbientOcclusion'); a.samples = 6; a.inputs['Distance'].default_value = dist; return calc('SUBTRACT', 1, a.outputs['AO'])
    def attr(name): a = N('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']
    bev = N('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = .006; geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1]); edge = calc('MULTIPLY', calc('SUBTRACT', 1, dot.outputs['Value']), 5, True)
    a = N('ShaderNodeCombineColor'); L(ao(.05), a.inputs[0]); L(edge, a.inputs[1]); L(ao(.6), a.inputs[2])
    pz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], pz.inputs[0]); nz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['True Normal'], nz.inputs[0]); w = attr('turns')
    high = calc('ADD', calc('MULTIPLY', pz.outputs[2], calc('SUBTRACT', 1, w)), calc('MULTIPLY', w, .7)); up = calc('MULTIPLY', nz.outputs[2], calc('SUBTRACT', 1, w))
    b = N('ShaderNodeCombineColor'); L(calc('DIVIDE', calc('ADD', attr('swatch'), .5), 50), b.inputs[0]); L(calc('DIVIDE', high, 3.6, True), b.inputs[1]); L(calc('ADD', calc('MULTIPLY', up, .5), .5), b.inputs[2])
    em = N('ShaderNodeEmission'); pr = N('ShaderNodeBsdfDiffuse'); L(bev.outputs[0], pr.inputs['Normal']); NODE.append((T, t, s, a, b, em, pr, out))
cp = bpy.context.preferences.addons['cycles'].preferences; sc.render.engine = 'CYCLES'
for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try: cp.compute_device_type = kind; cp.get_devices()
    except Exception: continue
    if any(x.type == kind for x in cp.devices):
        for x in cp.devices: x.use = x.type == kind
        sc.cycles.device = 'GPU'; say('baking on', kind); break
sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 4; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.render.bake.normal_space = 'TANGENT'
bpy.ops.object.select_all(action='DESELECT')
for q in B: q.hide_render = False; q.select_set(True)
bpy.context.view_layer.objects.active = B[0]; bpy.ops.object.join(); B = bpy.context.view_layer.objects.active; B.data.uv_layers.active = B.data.uv_layers['UV_Metres']
for k, samples in (('A', 8), ('B', 1), ('N', 8)):
    for T, t, s, a, b, em, pr, out in NODE:
        t.image = img.get((s, k), dummy); T.nodes.active = t
        for l in list(out.inputs[0].links) + list(em.inputs[0].links): T.links.remove(l)
        if k == 'N': T.links.new(pr.outputs[0], out.inputs[0])
        else: T.links.new((a if k == 'A' else b).outputs[0], em.inputs[0]); T.links.new(em.outputs[0], out.inputs[0])
    sc.cycles.samples = samples; bpy.ops.object.bake(type='NORMAL' if k == 'N' else 'EMIT'); say('baked', k)
for (s, k), im in img.items(): im.filepath_raw = os.path.join(OUT, f'surf_{s}_{k}.png'); im.file_format = 'PNG'; im.save()
O.remove(B)

# ---- write the models again
plain = lambda n: re.sub(r'(\.\d{3})?(_used)*(\.\d{3})?$', '', n)
for n in LODS:
    c = bpy.data.collections[n]; own = {o: plain(o.name) for o in c.all_objects}
    for o, b in own.items():
        if o.name == b: continue
        if b in O and O[b] not in own: O[b].name = b + '_used'
        o.name = b
        if o.name != b: raise SystemExit(f'name {b} is taken: {o.name}')
    for o in own:
        if o.type == 'MESH' and 'swatch' in o.data.attributes: o.data.attributes.remove(o.data.attributes['swatch']); o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True
    f = os.path.join(FBX, n + '.fbx'); bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f, collection=n, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))
f = MANIFEST; M = json.load(open(f)); M['sheets'] = {**M.get('sheets', {}), **METRES} if GUN or ONLY else METRES; json.dump(M, open(f, 'w'), indent=1); say('done', METRES)
