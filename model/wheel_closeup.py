"""Close-up wheel 14.00 R 20, only for the nearest detail level (issue 16). Run by build_kat1.py with its variables, after cab_closeup.py, in a namespace of its own. The same as on the LKW 2t mil below the line, so make changes in both.
Counted and measured by eye in the full-size photos refs/commons front_left and front_right: 36 blocks around, stepped grooves, scalloped hub cover, ten long studs with painted ends. What they do not show is listed in PLAN.md under Estimates."""
import re
N, SLIT, DRAFT, EDGE = 36, .004, .0035, .0022      # blocks around; gap between columns, slope of the walls, broken edge
CROWN = [(0, .630), (.10, .6285), (.150, .624), (.183, .612)]; GROUND = [(0, .609), (.11, .606), (.150, .598), (.183, .585)]
GROOVE = [(0, .000, .009), (.020, .004, .009), (.030, .026, .012), (.050, .032, .009), (.068, .036, .010), (.079, .060, .015), (.102, .066, .011), (.126, .068, .013), (.138, .088, .021), (.183, .090, .025)]      # across, along, width
COLUMNS = [(.0025, .046, 0), (.050, .098, 0), (.102, .183, 0)]; FOOT = (.1895, .560)
SIDE = [(.297, .150), (.318, .168), (.330, .172), (.352, .1775), (.355, .1800), (.360, .1802), (.363, .1785), (.372, .1805), (.375, .1826), (.380, .1828), (.383, .1812), (.430, .1868), (.470, .1885), (.512, .1880), (.515, .1902), (.521, .1902), (.524, .1880), (.548, .1868), (.551, .1888), (.557, .1884), (.560, .1862), (.580, .1810), (.597, .1640)]      # radius, outwards: bead, two rings, side, two rings, shoulder
BACK = [SIDE[k] for k in (2, 11, 17)]; WORDS = [('14.00 R 20', .438, .030, 0, ), ('14.00 R 20', .438, .030, math.pi), ('TUBELESS', .478, .016, math.pi / 2), ('RADIAL', .478, .016, -math.pi / 2)]


def middle(spare):
    rim = [(.290, -.150), (.325, -.158), (.330, -.166), (.327, -.174), (.300, -.168), (.275, -.100), (.265, .030), (.170, .035), (.166, .038), (.166, .043), (.172, .046), (.250, .047), (.268, .053), (.278, .070), (.283, .100), (.287, .112), (.296, .118), (.299, .128), (.297, .150), (.302, .164), (.316, .171), (.326, .179), (.331, .1785), (.333, .172), (.329, .160), (.310, .152), (.290, .148)]
    out = {'Rim': ([turn(rim, 72)], GREEN)}
    if spare:      # no hub: open holes for the studs, in the middle the plate that holds it with its clamp [ulrich 008, 023, 143]
        hole = lambda r, a: turn([(.0155, .0474), (.0001, .0474)], 14); at = lambda q, r, a: ([(x, y + r * math.cos(a), z + r * math.sin(a)) for x, y, z in q[0]], q[1]); arm = lambda a, l, w, x: ([(x + e, d * math.cos(a) - s * w * math.sin(a), d * math.sin(a) + s * w * math.cos(a)) for e in (0, .012) for d, s in ((.02, -1), (l, -.6), (l, .6), (.02, 1))], [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
        out['Hub'] = ([turn([(.170, .020), (.166, .030), (.020, .030), (.0001, .030)], 40)], GREEN); out['Hub_Holes'] = ([at(hole(r, a), r, a) for r, a in [(.212, TAU * i / 10) for i in range(10)]], BLACK)
        out['Hub_Nuts'] = ([nut(.105, TAU * (i + .25) / 4, .030, .017, .010, .016, .005) for i in range(4)] + [nut(0, 0, .046, .034, .022, .040, .009)] + [arm(TAU * i / 3 + .3, .062, .011, .036) for i in range(3)], DARK); return out
    drum = [(.205, -.160), (.205, -.020), (.186, .030), (.172, .040), (.157, .042), (.155, .046), (.155, .098)]; lobes = lambda a, r: r - (.0055 * max(0, -math.cos(24 * a)) ** .6 if r > .150 else 0)
    cover = [(.1545, .098), (.1560, .100), (.1560, .112), (.1535, .1145), (.1400, .1150), (.1370, .1180), (.128, .1290), (.118, .1330), (.070, .1355), (.062, .1360), (.058, .1400), (.055, .1510), (.050, .1535), (.030, .1540)]
    out['Hub'] = ([turn(drum, 64), turn(cover, 96, lobes, True)], GREEN); ring = lambda n, r, e=0: [(r, TAU * (i + e) / n) for i in range(n)]
    out['Hub_Bolts'] = ([nut(r, a, .1148, .013, .0075, .0078, .003, .3 * i) for i, (r, a) in enumerate(ring(12, .1465, .5))] + [nut(r, a, .1352, .010, .006, .0062, .0025, .5 * i) for i, (r, a) in enumerate(ring(3, .088, .2))], GREEN)
    out['Hub_Nuts'] = ([nut(r, a, .0455, .030, .024, .058, .0105, .25 * i) for i, (r, a) in enumerate(ring(10, .212))], DARK)
    tip = lambda r, a: ([(.0455 + .0583, r * math.cos(a) + q * math.cos(TAU * i / 8), r * math.sin(a) + q * math.sin(TAU * i / 8)) for q in (.0068,) for i in range(8)] + [(.0455 + .0583 - .012, r * math.cos(a) + .0108 * math.cos(TAU * i / 8), r * math.sin(a) + .0108 * math.sin(TAU * i / 8)) for i in range(8)] + [(.0455 + .0583 - .003, r * math.cos(a) + .0108 * math.cos(TAU * i / 8), r * math.sin(a) + .0108 * math.sin(TAU * i / 8)) for i in range(8)], [tuple(range(8))] + [(i, (i + 1) % 8, 16 + (i + 1) % 8, 16 + i) for i in range(8)] + [(16 + i, 16 + (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
    out['Hub_Cap'] = ([tip(r, a) for r, a in ring(10, .212)] + [turn([(.0305, .1535), (.0305, .1590), (.0280, .1615), (.0110, .1620), (.0100, .1600)], 24, None, True)], RED)
    out['Hub_Valve'] = ([([(x, .262 + q * math.cos(TAU * i / 8), q * math.sin(TAU * i / 8)) for x, q in ((.050, .006), (.075, .006), (.076, .0045), (.092, .0045)) for i in range(8)], [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(3) for i in range(8)] + [tuple(range(24, 32))])], DARK)
    return out


extra = lambda n: {}
PLACES = {'R1': (Matrix.Translation((TX, sum(y for y in (b[1] for b in col.objects['Tyre_R1'].bound_box)) / 8, WR)), False), 'Spare': (Matrix.Translation((.99, F - .61, 2.27)), True)}


OLD = {o.name: o for o in col.objects}
TAU = 2 * math.pi


def near(xs, ys, x):
    """straight lines between points"""
    for (a, c), (b, d) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if x <= b: return c + (d - c) * max(0, min(1, (x - a) / (b - a)))
    return ys[-1]


top = lambda w: near(*zip(*CROWN), abs(w))      # radius of the tread at a distance from the middle
base = lambda w: near(*zip(*GROUND), abs(w))      # bottom of the grooves
groove = lambda w: near(*zip(*[(a, b) for a, b, _ in GROOVE]), w)      # where the groove runs, metres along the tread
gap = lambda w: near(*zip(*[(a, c) for a, _, c in GROOVE]), w)      # its width


def inset(P, d):
    """outline of a block drawn inwards by d"""
    n = len(P); out = []; turn = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(n)); q = 1 if turn > 0 else -1
    for i in range(n):
        a, p, b = (Vector(P[j % n]) for j in (i - 1, i, i + 1)); u, v = (p - a).normalized(), (b - p).normalized(); m = Vector((-u.y - v.y, u.x + v.x)) * q; k = max(m.length_squared / 2, .5); out.append(tuple(p + m * d / k))
    return out


def tread():
    """(corners, faces): every block with a broken edge. x across the tyre, outwards positive"""
    v, f = [], []; pitch = TAU * CROWN[0][1] / N; put = lambda w, t, r: v.append((w, r * math.cos(t / CROWN[0][1]), r * math.sin(t / CROWN[0][1])))
    for side in (-1, 1):
        for a, b, shift in COLUMNS:
            W = [a] + [q for q, _, _ in GROOVE if a + .003 < q < b - .003] + [b]; g = [(groove(w), gap(w) / 2) for w in W]; tilt = SLIT * .8; last = b == COLUMNS[-1][1]
            P = [(w, t + h) for w, (t, h) in zip(W, g)] + [(w, t + pitch - h) for w, (t, h) in reversed(list(zip(W, g)))]; low = inset(P, -DRAFT); in_ = inset(P, EDGE)
            for i in range(N):
                o = (i + shift + (.5 if side > 0 else 0)) * pitch; k = len(v); n = len(P)
                for (w, t), (x, y), (c, e) in zip(P, low, in_):      # foot, upper edge of the wall, top
                    r = base(w); x = min(x, b) if not last else x
                    if last and w == b: x, r = FOOT      # the outer blocks reach down the side of the tyre
                    put(side * x, o + y, r)
                for w, t in P: put(side * w, o + t, top(w) - EDGE)
                for w, t in in_: put(side * w, o + t, top(w))
                f += [tuple(range(k + 2 * n, k + 3 * n))] + [(k + j * n + q, k + j * n + (q + 1) % n, k + (j + 1) * n + (q + 1) % n, k + (j + 1) * n + q) for j in (0, 1) for q in range(n)]
    return v, f


def turn(prof, n, shape=None, lid=False):
    """turned body from (radius, x), lid: closed at the end; shape(angle, radius) changes the radius"""
    k = len(prof); v = []
    for i in range(n):
        a = TAU * i / n
        for r, x in prof: q = shape(a, r) if shape else r; v.append((x, q * math.cos(a), q * math.sin(a)))
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + ([tuple(i * k + k - 1 for i in range(n))] if lid else [])


def nut(r, a, x, across, high, stud, sr, turned=0):
    """hexagon nut on a cone, with the end of the stud"""
    c = (r * math.cos(a), r * math.sin(a)); v, f = [], []; R = across / 1.732; six = lambda q, h, n=6: [(x + h, c[0] + q * math.cos(TAU * i / n + turned + a), c[1] + q * math.sin(TAU * i / n + turned + a)) for i in range(n)]
    for L in (((R * 1.22, 0), (R * 1.0, high * .22), (R, high * .88), (R * .84, high)), ((sr, high * .9), (sr, stud - sr * .35), (sr * .65, stud))):
        n = 6 if L[0][0] > sr else 8; k = len(v)
        for q, h in L: v += six(q, h, n)
        f += [(k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i) for j in range(len(L) - 1) for i in range(n)] + [tuple(range(k + (len(L) - 1) * n, k + len(L) * n))]
    return v, f


def words(text, r, high, where, x):
    """raised letters on the side of the tyre: size and kind only, no maker. x(radius): the surface there"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.size = high / .72; c.resolution_u = 2; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_limit(b, angle_limit=.09, verts=b.verts, edges=b.edges)
    e = bmesh.ops.extrude_face_region(b, geom=b.faces[:])['geom']; up = {q for q in e if isinstance(q, bmesh.types.BMVert)}; b.verts.index_update(); v = []
    for q in b.verts: a = where + q.co.x / r; w = r + q.co.y; v.append((x(w) + (.0014 if q in up else -.001), w * math.cos(-a), w * math.sin(-a)))
    f = [tuple(q.index for q in p.verts) for p in b.faces]; b.free(); bpy.data.objects.remove(o); return v, f


def piece(name, parts, m, M, flat=False):
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.transform(M)
    if M.determinant() < 0: me.flip_normals()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35)); o = bpy.data.objects.new(name, me); col.objects.link(o); o['fine'] = 1; o['size'] = 9; return o


def tyre(spare=False):
    """name -> (parts, colour)"""
    side = lambda r: near([p[0] for p in SIDE], [p[1] for p in SIDE], r); back = [SIDE[0]] + [p for p in SIDE[1:-2] if p in BACK] + SIDE[-2:]; prof = SIDE + [(base(w), w) for w in (.6 * CROWN[-1][0], 0, -.6 * CROWN[-1][0])] + [(r, -x) for r, x in reversed(back)]; prof = prof + prof[:1]
    out = {'Tyre': ([turn(prof, 80)] + [words(t, r, h, a, side) for t, r, h, a in WORDS], BLACK), 'Tread': ([tread()], BLACK)}
    out.update(middle(spare)); return out


def wheels(places):
    """places: end of the name -> matrix"""
    for n, (M, spare) in places.items():
        for k, (parts, m) in tyre(spare).items():
            o = piece(f'{k}_Fine_{n}', parts, m, M)
            for q, w in extra(n).items(): o[q] = w
        for o in OLD.values():
            if re.match(r'(Tyre|Tread|Rim|Hub|Valve)(_[A-Z][a-z]+)?_' + n + '$', o.name): o['coarse'] = 1


wheels(PLACES)
print('WHEEL', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if re.match(r'(Tyre|Tread|Rim|Hub|Valve)\w*_Fine_', o.name)})
