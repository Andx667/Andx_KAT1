"""Canvas of the 5 t and 7 t with its bows, and the rear flap: hanging down or rolled up below the last bow. A model and a sheet of their own, no baking.
The cloth is unrolled on the sheet, so that the camouflage runs across the roof (make_canvas_textures.py draws it). After refs/ulrich canvas_38 (flap inside the tailgate), canvas_43 (open), canvas_47 (closed).
Run: blender -b --factory-startup -P model/canvas.py      -> KAT1_Canvas, KAT1_7t_Canvas, ..._Flap, ..._Flap_Up and export/manifest_canvas.json. build_kat1.py takes the pieces for its pictures"""
import json, math, os
BEDS = {'5t': (-4.36, .80, 15), '7t': (-4.96, .80, 17)}      # rear and front end of the bed, eyelets on each side
SHEET, LONG = 6.6, 5.21      # metres of the square sheet; the 7 t's cloth is drawn at the length of the 5 t's
MAIN, REAR, FRONT = (.05, .05), (4.80, .05), (4.80, 2.70)      # corners of the pieces on the sheet: roof and sides (arc, length), panels (height from LOW, width from the left)
HEM, LOW = 2.07, 1.98
ARC = [(1.235, 2.10), (1.235, 2.72)] + [(1.235 * math.cos(a), 2.72 + .75 * math.sin(a) ** .85) for a in (math.radians(d) for d in range(12, 90, 13))]


def around(d):
    """the arch from the right hem to the left one, d inside the cloth"""
    return [(x - d, z - (d if z > 2.8 else 0)) for x, z in ARC] + [(0, 3.47 - d)] + [(d - x, z - (d if z > 2.8 else 0)) for x, z in reversed(ARC)]


def roof(x):
    a = [p for p in around(0) if p[1] >= 2.72]
    for (x0, z0), (x1, z1) in zip(a, a[1:]):
        if x1 <= x <= x0: return z0 + (z1 - z0) * (x - x0) / (x1 - x0) if x0 != x1 else z1
    return 2.72


def lengths():
    s = [0.]
    for a, b in zip(around(0), around(0)[1:]): s.append(s[-1] + math.dist(a, b))
    return s


def tube(path, r, n=8):
    """round bar along a path, with ends; -> points, faces"""
    from mathutils import Vector
    P = [Vector(p) for p in path]; v, f = [], []; up = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); up = (up - d * up.dot(d)).normalized() if up else d.orthogonal().normalized(); q = d.cross(up)
        v += [tuple(p + up * r * math.cos(2 * math.pi * k / n) + q * r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for i in range(len(P) - 1): f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    return v, f + [tuple(range(n - 1, -1, -1)), tuple(range((len(P) - 1) * n, len(P) * n))]


def cover(BR, BF, step):
    arc, S = around(0), lengths(); m = len(arc); bows = [BR + .06 + i * (BF - BR - .14) / 4 for i in range(5)]; NY = 32 // step + 1; v, uv, f = [], [], []; far = step > 2
    for j in range(NY):      # the cloth sinks a little between the bows and flutters at the hem
        y = BR - .02 + (BF - BR + .05) * j / (NY - 1); sink = 0 if far else min(min(abs(y - b) for b in bows) / .55, 1) ** 1.4 * .030
        for i, (x, z) in enumerate(arc):
            w = .006 * math.sin(j * step * 2.3 + i) if z < 2.8 and not far else 0; side = 1 if x > 0 else -1
            v.append((x + (side * (.024 + w) if z < 2.2 else -side * sink * .55 if z < 2.8 else -x * sink * .3), y, HEM + .012 * math.cos(j * step * math.pi) if z < 2.2 else z - (sink if z > 2.8 else 0))); uv.append((MAIN[0] + S[i], MAIN[1] + LONG * j / (NY - 1)))
    for j in range(NY - 1): f += [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for i in range(m - 1)]
    return v, f, uv


def panel(at, y, low, wide, inset, nx, nz, legs=False):
    """hanging cloth across the arch. y: function of width and height"""
    v, uv, f = [], [], []
    for i in range(nx + 1):
        x = -wide + 2 * wide * i / nx; top = roof(x) - inset
        for k in range(nz + 1):
            z = low + (top - low) * k / nz; q = x if z > 2.62 or not legs else x * (1.145 / wide if z < 2.50 else 1.145 / wide + (1 - 1.145 / wide) * (z - 2.50) / .12)      # narrower between the legs of the bow
            v.append((q, y(x, z), z)); uv.append((at[0] + z - LOW, at[1] + x + 1.25))
    for i in range(nx): f += [(i * (nz + 1) + k, (i + 1) * (nz + 1) + k, (i + 1) * (nz + 1) + k + 1, i * (nz + 1) + k + 1) for k in range(nz)]
    return v, f, uv


def cloth(part, away):
    """outside and, 6 mm behind it, the inside; both start at the same corner, so that their quads are split along the same diagonal and never cross. away: direction from a point to the side nobody rains on"""
    from mathutils import Vector
    v, f, uv = part
    if sum((Vector(v[q[1]]) - Vector(v[q[0]])).cross(Vector(v[q[2]]) - Vector(v[q[0]])).dot(Vector(away(v[q[0]]))) for q in f) > 0: f = [(q[0], *reversed(q[1:])) for q in f]      # the camouflage belongs outside
    inner = [tuple(a + b for a, b in zip(p, away(p))) for p in v]
    return [(v, f, uv, 'Canvas'), (inner, [(q[0], *reversed(q[1:])) for q in f], uv, 'Canvas_Inside')]


def pieces(BR, BF, count, level=0):
    """-> {'Canvas': [...], 'Flap': [...], 'Flap_Up': [...]}, each piece: points, faces, places on the sheet or None, material"""
    step = (1, 2, 4, 8)[level]; n = (8, 6, 4, 3)[level]; full = level == 0; inward = lambda p: (-.006 * (1 if p[0] > 0 else -1) * (p[2] < 2.8 or abs(p[0]) > .9), 0, -.006 * (p[2] >= 2.8)); T = lambda path, r, m='Canvas_Metal', k=n: (*tube(path, r, k), None, m)
    C = cloth(cover(BR, BF, step), inward) + cloth(panel(FRONT, lambda x, z: BF + .028, HEM, 1.235, 0, 24 // step, 1), lambda p: (0, -.006, 0))
    for i in range(5):
        if level < 3: C.append(T([(x, BR + .06 + i * (BF - BR - .14) / 4, z) for x, z in around(.062)], .018))
    for y, r, o in ((BR - .02, .012, .02), (BF + .03, .014, 0)):
        if level < 2: C.append(T([(x + (o if x > 0 else -o) * (z < 2.2), y, max(z, HEM)) for x, z in around(0)], r, 'Canvas_Inside'))
    ys = [BR + .10 + i * (BF - BR - .25) / (count - 1) for i in range(count)]
    for s in (-1, 1):
        if level < 2: C.append(T([p for y in ys for p in ((s * 1.272, y - .05, 2.125), (s * 1.278, y, 2.14), (s * 1.272, y + .05, 2.125), (s * 1.255, y + .16, 2.02))][:-1], .005, k=4 if full else 3))
        if full: C += [T([(s * 1.263, y, 2.14), (s * 1.270, y, 2.14)], .017) for y in ys]
    # flap: behind the last bow at the top, further down inside the tailgate; heavy cloth in long folds
    ease = lambda a: a * a * (3 - 2 * a); inside = lambda z: ease(min(max((2.62 - z) / .14, 0), 1))
    hang = lambda x, z: BR + .014 + .080 * inside(z) + .010 * math.sin(x * 9 + .8) * math.sin(x * 4.1) * min((3.47 - z) / .5, 1) * (.4 + .6 * inside(z))
    down = cloth(panel(REAR, hang, LOW + .02, 1.222, .012, 32 // step, 12 // step + 1, True), lambda p: (0, .006, 0))
    if full: down += [T([(x, hang(x, LOW + .07) - .003, LOW + .07), (x, hang(x, LOW + .07) + .007, LOW + .07)], .017) for x in (-1.0, -.6, -.2, .2, .6, 1.0)]
    a = [(x, z) for x, z in around(.150) if z > 2.86]; roll = [(x, BR + .035 + .006 * math.sin(i * 2.1), z) for i, (x, z) in enumerate(a)]; up = [T(roll, .070, 'Canvas_Inside', (10, 8, 5, 4)[level])]
    if full:
        for i in (1, len(a) // 2, len(a) - 2):      # straps around the roll and the bow
            x, z = a[i]; r = math.hypot(x, (z - 2.72) * 1.6); c = (x / r, (z - 2.72) * 1.6 / r); up.append(T([(x + c[0] * o, BR + .035 + e, z + c[1] * o) for o, e in ((-.066, 0), (-.045, .052), (.06, .068), (.115, .05), (.115, -.012), (.06, -.05), (-.045, -.052), (-.066, 0))], .006, k=4))
    return {'Canvas': C, 'Flap': down, 'Flap_Up': up}


def main():
    import bpy
    HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1'); D = bpy.data; MAN = {}; MAT = {n: D.materials.new(n) for n in ('Canvas', 'Canvas_Inside', 'Canvas_Metal')}; assert lengths()[-1] < 4.7, lengths()[-1]
    for t, bed in BEDS.items():
        levels = [pieces(*bed, level=k) for k in range(4)]
        for part in levels[0]:
            N = ('KAT1_' if t == '5t' else f'KAT1_{t}_') + part; c = D.collections.new(N); bpy.context.scene.collection.children.link(c); m = MAN[N] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
            for k, pcs in enumerate(levels):
                v, f, uv, mi = [], [], [], []; used = [x for x in MAT if any(p[3] == x for p in pcs[part])]
                for pv, pf, pu, pm in pcs[part]: f += [tuple(i + len(v) for i in q) for q in pf]; v += pv; uv += pu or [(4.9, 5.5)] * len(pv); mi += [used.index(pm)] * len(pf)
                me = D.meshes.new(f'{N}_LOD{k}'); me.from_pydata(v, [], f); [me.materials.append(MAT[x]) for x in used]; me.polygons.foreach_set('material_index', mi); lay = me.uv_layers.new(name='UVMap').data
                for l in me.loops: lay[l.index].uv = [q / SHEET for q in uv[l.vertex_index]]
                me.update(); o = D.objects.new(me.name, me); c.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
                m['meshes'][me.name] = sum(len(p.vertices) - 2 for p in me.polygons); m['materials'] = sorted({*m['materials'], *used})
            f = os.path.join(OUT, N + '.fbx'); bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
            u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))      # no user name in shared files
            print('CANVAS', N, list(m['meshes'].values()))
    json.dump(MAN, open(os.path.join(HERE, 'export', 'manifest_canvas.json'), 'w'), indent=1)


if __name__ == '__main__': main()
