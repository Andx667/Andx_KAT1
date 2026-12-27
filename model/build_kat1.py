"""Model of the MAN KAT1: detailed outside, hollow cab with doors; inside of the cab: cab_interior.py. Metres, +Y forward, +X right, ground at Z=0.
Sizes: model/PLAN.md. Measured from refs/commons/side_right, refs/ulrich/open_40 (side), canvas_36 (front), open_41 (rear), pigrp_03 (wheel), canvas_32 and canvas_34 (boxes, exhaust).
Small parts carry the property 'size': the export leaves them out of the far detail levels by it.
Run: blender -b --factory-startup -P build_kat1.py [-- 7t|10t|miv] [open|fast]   -> kat1_<type>.blend, renders/*.png (7 t and 10 t in folders of their own)"""
import bpy, bmesh, math, os, re, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
# axles (y), front of the bumper, bed from/to, seats per bench, rear plate, centre of mass. The front axle is at the same place in every type, so that cab, gun, camouflage and action points fit all of them
TYPES = {'5t': dict(axles=(2.25, -2.25), front=3.66, bed=(.80, -4.36), panels=2, seats=7, plate=-3.512, com=.34), '7t': dict(axles=(2.25, -1.55, -2.95), front=3.66, bed=(.80, -4.96), panels=2, seats=8, plate=-3.752, com=-.15),
         '10t': dict(axles=(2.25, .32, -3.35, -4.75), front=3.66, bed=(.80, -6.46), panels=3, seats=10, plate=-5.70, com=-1.12),
         'miv': dict(axles=(0,))}      # the mine laying trailer: miv.py
TYPE = next((k for k in TYPES if k in sys.argv), '5t'); T = TYPES[TYPE]; SIX, EIGHT = TYPE == '7t', TYPE == '10t'; pick = lambda a, b, c: c if EIGHT else b if SIX else a; STEER = pick(1, 1, 2); DR = T['axles'][-1] + 2.25; OPEN = 'open' in sys.argv      # DR: how far the rearmost axle moves against the 5 t
bpy.ops.wm.read_homefile(use_empty=True); sc = bpy.context.scene
col = bpy.data.collections.new('KAT1'); sc.collection.children.link(col)


def mat(n, c, r=.8):
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    return m


GREEN = mat('Paint_Green', (.075, .105, .05)); BLACK = mat('Rubber', (.012, .012, .013)); GLASS = mat('Glass', (.02, .035, .04), .12); DARK = mat('Dark_Steel', (.03, .032, .03), .6)
WOOD = mat('Wood', (.16, .11, .065), .85); CANVAS = mat('Canvas', (.085, .095, .06), .95); LAMP = mat('Lamp', (.75, .75, .7), .15); ORANGE = mat('Light_Orange', (.7, .15, .01), .3); RED = mat('Light_Red', (.5, .01, .01), .3); WHITE = mat('Plate_White', (.7, .7, .7))


def mesh(name, v, f, m, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if bevel:
        q = o.modifiers.new('Bevel', 'BEVEL'); q.width = bevel; q.segments = 2; q.limit_method = 'ANGLE'
    return o


def box(name, x, y, z, m=GREEN, bevel=.008):
    """x, y, z: from/to"""
    v = [(a, b, c) for a in x for b in y for c in z]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bevel)


def prism(name, pts, axis, lo, hi, m=GREEN, bevel=0):
    """pts: outline in the two other axes, (y,z) for axis x and (x,z) for axis y"""
    n = len(pts); at = lambda p, h: (h, *p) if axis == 'x' else (*p, h) if axis == 'z_' else (p[0], h, p[1])
    return mesh(name, [at(p, h) for h in (lo, hi) for p in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, bevel)


def lathe(name, prof, c, m, n=48, axis='x', caps=True):
    """prof: (radius, offset along the axis)"""
    k = len(prof); v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, h in prof:
            q, w = r * math.cos(a), r * math.sin(a); v.append(Vector({'x': (h, q, w), 'y': (q, h, w), 'z': (q, w, h)}[axis]) + Vector(c))
    f = [(i * k + q, (i + 1) % n * k + q, (i + 1) % n * k + q + 1, i * k + q + 1) for i in range(n) for q in range(k - 1)] + ([tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))] if caps else [])
    o = mesh(name, v, f, m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o


def tube(name, pts, r, m=GREEN, closed=False, res=2):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new(name, c); col.objects.link(o); return o


def cut(o, other, op):
    q = o.modifiers.new('b', 'BOOLEAN'); q.operation = op; q.object = other; q.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(other)


def fillet(pts, r, n=5):
    """outline with rounded corners; r: one radius or one per corner"""
    out = []; P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        k = r[i] if isinstance(r, (list, tuple)) else r
        if not k: out.append(tuple(p)); continue
        a, b = (P[i - 1] - p).normalized(), (P[(i + 1) % len(P)] - p).normalized(); h = a.angle(b) / 2; d = min(k / math.tan(h), (P[i - 1] - p).length * .49, (P[(i + 1) % len(P)] - p).length * .49)
        for j in range(n + 1): w = j / n; out.append(tuple((p + a * d) * (1 - w) ** 2 + p * 2 * w * (1 - w) + (p + b * d) * w ** 2))
    return out


def rect(a, b, r=.05): return fillet([(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])], r)


def small(o, s=.05): o['size'] = s; return o


def boxes(name, rs, m=GREEN, s=None):
    """many plain boxes in one mesh"""
    v, f = [], []
    for x, y, z in rs:
        k = len(v); v += [(a, b, c) for a in x for b in y for c in z]; f += [tuple(k + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o = mesh(name, v, f, m); return small(o, s) if s else o


def studs(name, items, r, h, m=DARK, n=6, s=.03):
    """bolt heads: (centre, direction)"""
    v, f = [], []
    for c, d in items:
        q = Vector(d).to_track_quat('Z', 'Y'); k = len(v)
        for e in (0, h): v += [Vector(c) + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), e)) for i in range(n)]
        f += [tuple(k + n + i for i in range(n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    return small(mesh(name, v, f, m), s)


def bend(pts, r, n=5):
    """open line with rounded corners, for tubes"""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, p, b in zip(P, P[1:], P[2:]):
        u, w = a - p, b - p; d = min(r, u.length * .49, w.length * .49); u, w = p + u.normalized() * d, p + w.normalized() * d
        out += [u * (1 - k / n) ** 2 + p * 2 * k / n * (1 - k / n) + w * (k / n) ** 2 for k in range(n + 1)]
    return out + [P[-1]]


def coil(name, c, r, z, turns=5, wire=.014):
    n = turns * 14; return tube(name, [(c[0] + r * math.cos(2 * math.pi * i / 14), c[1] + r * math.sin(2 * math.pi * i / 14), z[0] + (z[1] - z[0]) * i / n) for i in range(n + 1)], wire, DARK, res=0)


# ---- wheels: 14.00 R 20, 1.26 m across
WR, WW, TX = .63, .375, 1.01


def tread(name, c, s, N=34):
    """blocks in the pattern of refs/commons/front_left: two interlocking rows in the middle, open shoulders"""
    v, f = [], []; step = 2 * math.pi / N
    MID = [(.005, .14), (.040, .02), (.074, .16), (.074, .62), (.040, .76), (.005, .64)]; SHO = [(.086, .10), (.125, 0), (.172, .05), (.172, .58), (.125, .54), (.086, .64)]
    for i in range(N):
        for side in (-1, 1):
            for row, off, top in ((MID, 0, .630), (SHO, .38, .627)):
                k = len(v); n = len(row)
                for low in (0, 1):
                    for h, q in row:
                        a = (i + q + off + (.5 if side > 0 else 0)) * step; r = (.575 if h > .17 else .594) if low else (top - (.010 if h > .17 else 0)); w = h + (.014 if low and h > .17 else 0)
                        v.append(Vector(c) + Vector((side * w * s, r * math.cos(a), r * math.sin(a))))
                f += [tuple(range(k, k + n))] + [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)]
    me = mesh(name, v, f, BLACK); return me


def wheel(n, x, y, z, s):
    c = (x, y, z); t = [(.295, -.145), (.325, -.172), (.40, -.186), (.50, -.189), (.575, -.183), (.600, -.165), (.603, -.08)]; t = t + [(r, -h) for r, h in reversed(t)]
    lathe('Tyre_' + n, [(r, h * s) for r, h in t + t[:1]], c, BLACK, 56, caps=False); tread('Tread_' + n, c, s)
    lathe('Rim_' + n, [(r, h * s) for r, h in ((.29, -.15), (.325, -.158), (.325, -.172), (.30, -.165), (.275, -.10), (.265, .03), (.17, .035), (.165, .04), (.275, .045), (.29, .11), (.30, .165), (.327, .176), (.327, .158), (.29, .15))], c, GREEN, 56, caps=False)['size'] = 2      # green to the last detail level
    lathe('Hub_' + n, [(r, h * s) for r, h in ((.20, -.16), (.20, -.02), (.18, .036), (.150, .040), (.150, .115), (.138, .130), (.060, .134), (.052, .150), (.02, .150))], c, GREEN, 40)
    ring = lambda r, k, h, e=0: [((x + h * s, y + r * math.cos(2 * math.pi * (i + e) / k), z + r * math.sin(2 * math.pi * (i + e) / k)), (s, 0, 0)) for i in range(k)]
    studs('Hub_Nuts_' + n, ring(.212, 10, .044), .017, .035); studs('Hub_Bolts_' + n, ring(.118, 12, .131, .5), .010, .010, GREEN); studs('Hub_Cap_' + n, [((x + .149 * s, y, z), (s, 0, 0))], .024, .012, RED, 12)


if TYPE == 'miv':
    wheel('L1', -TX, 0, WR, -1); wheel('R1', TX, 0, WR, 1); exec(compile(open(os.path.join(HERE, 'miv.py'), encoding='utf8').read(), 'miv.py', 'exec')); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    print('TRIS', sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons) for o in col.objects if o.type != 'EMPTY')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'kat1_miv.blend')); sys.exit()
F = T['axles'][0]
for i, y in enumerate(T['axles']):
    for s, n in ((-1, 'L'), (1, 'R')):
        wheel(f'{n}{i + 1}', s * TX, y, WR, s)
        coil(f'Spring_{n}{i + 1}', (s * .60, y, 0), .085, (.74, 1.16)); lathe(f'Spring_Seat_{n}{i + 1}', [(.11, .70), (.11, .74)], (s * .60, y, 0), DARK, 20, 'z'); box(f'Spring_Top_{n}{i + 1}', (s * .44, s * .72), (y - .13, y + .13), (1.16, 1.21), DARK)
        q = -1 if i < STEER else 1      # the arms run from the axle towards the middle of the truck
        tube(f'Arm_{n}{i + 1}', [(s * .52, y, .52), (s * .50, y + q * 1.05, .84)], .035, DARK); lathe(f'Arm_Eye_{n}{i + 1}', [(.055, -.05), (.055, .05)], (s * .50, y + q * 1.05, .84), DARK, 16); box(f'Arm_Hanger_{n}{i + 1}', (s * .43, s * .47), (y + q * 1.05 - .09, y + q * 1.05 + .09), (.80, 1.05), DARK)
        tube(f'Damper_{n}{i + 1}', [(s * .66, y - q * .16, .60), (s * .56, y - q * .24, 1.0)], .036, DARK); tube(f'Damper_Rod_{n}{i + 1}', [(s * .56, y - q * .24, 1.0), (s * .52, y - q * .27, 1.16)], .018, DARK)
        lathe(f'Drum_{n}{i + 1}', [(.12, .70), (.21, .73), (.21, .85), (.12, .86)], (0, y, WR), DARK, 28) if s > 0 else lathe(f'Drum_{n}{i + 1}', [(.12, -.70), (.21, -.73), (.21, -.85), (.12, -.86)], (0, y, WR), DARK, 28)
    lathe(f'Axle_{i + 1}', [(.085, -.76), (.080, -.42), (.125, -.24), (.19, -.14), (.20, 0), (.19, .14), (.125, .24), (.080, .42), (.085, .76)], (0, y, WR), GREEN, 24); lathe(f'Diff_{i + 1}', [(.07, -.27), (.09, -.22), (.17, -.16), (.17, .10), (.13, .20), (.05, .22)], (0, y, WR + .02), GREEN, 24, 'y')
    studs(f'Diff_Bolts_{i + 1}', [((.150 * math.cos(a), y + .14, WR + .02 + .150 * math.sin(a)), (0, 1, 0)) for a in (k * math.pi / 5 for k in range(10))], .011, .035)
    tube(f'Track_Rod_{i + 1}', [(-.60, y + .24, .60), (.45, y + .24, 1.02)] if i < STEER else [(-.60, y - .24, .60), (.45, y - .24, 1.02)], .025, DARK)
# ---- frame and drive: rails as channels
F0Y = (T['bed'][1] + .35, T['front'] - .2)
for s in (-1, 1):
    box(f'Frame_{s}', (s * .43, s * .44), F0Y, (.98, 1.24), DARK, 0); boxes(f'Frame_Flanges_{s}', [((s * .36, s * .43), F0Y, z) for z in ((.98, .992), (1.228, 1.24))], DARK)
    studs(f'Frame_Bolts_{s}', [((s * .44, y, z), (s, 0, 0)) for y in [k * .42 - 3.7 for k in range(pick(0, -2, -6), 16)] if y > F0Y[0] + .03 for z in (1.04, 1.18)], .014, .012)
for y in pick((-3.9, -2.9, -1.6, -.4, .7), (-4.45, -3.6, -2.25, -1.05, -.2, .7), (-5.95, -5.25, -4.05, -2.75, -1.75, -.75, .75)): boxes(f'Cross_{y}', [((-.43, .43), (y - .05, y + .05), (1.02, 1.03)), ((-.43, .43), (y - .05, y + .05), (1.19, 1.20)), ((-.43, .43), (y - .005, y + .005), (1.03, 1.19))], DARK)
box('Engine', (-.42, .42), (1.0, 2.2), (.80, 1.54), DARK, .05); box('Gearbox', (-.22, .22), pick((-.35, .9), (-.35, .9), (.62, 1.0)), pick((.72, 1.0), (.72, 1.0), (.82, 1.10)), DARK, .05); box('Transfer_Case', (-.28, .22), pick((-.62, -.30), (-.62, -.30), (-1.35, -1.0)), (.62, pick(1.0, 1.0, 1.05)), DARK, .05)
SHAFTS = [((0, T['axles'][1] + .27, .68), (0, -.62, .82)), ((0, -.30, .72), (0, 1.98, .68)), ((0, -2.68, .68), (0, -1.82, .68))][:3 if SIX else 2]
if EIGHT: SHAFTS = [((0, -3.08, .68), (0, -1.35, .82)), ((0, -1.0, .72), (0, .05, .68)), ((0, .59, .68), (0, 1.98, .68)), ((0, -4.48, .68), (0, -3.62, .68)), ((0, -1.0, .97), (0, .62, .97))]
for i, (a, b) in enumerate(SHAFTS):
    tube(f'Shaft_{i}', [a, b], .04, DARK)
    for p in (a, b): lathe(f'Shaft_Joint_{i}{p[1]}', [(.03, -.07), (.075, -.06), (.075, -.03), (.055, 0), (.075, .03), (.075, .06), (.03, .07)], p, DARK, 16, 'y')
# ---- cab: side outline cut with the front outline
F0 = T['front']; CF = F0 - .04; CB = F0 - 2.71
side = [(CF, 1.10), (F + .80, 1.10), (F + .44, 1.55), (F - .48, 1.55), (F - .74, .90), (CB + .10, .90), (CB, 1.58), (CB, 2.95), (CF, 2.95)]
BELT = 1.86; sx = lambda z: 1.245 - .095 * max(z - BELT, 0) / .73      # side of the cab above the belt
half = [(1.245, .85), (1.245, 1.86), (1.15, 2.59), (1.07, 2.70), (.65, 2.80)]
section = lambda d: [(x - d, z if z < 2.5 else z - d) for x, z in half] + [(d - x, z if z < 2.5 else z - d) for x, z in reversed(half)]
cab = prism('Cab', side, 'x', -1.4, 1.4); cut(cab, prism('t', section(0), 'y', CB - .1, CF + .1), 'INTERSECT')
cut(cab, box('t', (-.78, .78), (CB - .1, F + .42), (.5, 1.54), bevel=0), 'DIFFERENCE')      # engine tunnel
cut(cab, box('t', (.74, 1.5), (CB - .1, F + .05), (1.64, 3.2), bevel=0), 'DIFFERENCE')        # place of the spare wheel, right
FLOOR, STEP, WALL, BACK = 1.36, 1.60, .05, F + .12      # footwell, floor above the wheels, thickness of the walls, rear wall of the room. Fits the crew pose of the Ural
room = prism('t', [(BACK, STEP), (F + .42, STEP), (F + .60, FLOOR), (CF - WALL, FLOOR), (CF - WALL, 3), (BACK, 3)], 'x', -1.4, 1.4)
cut(room, prism('t2', section(WALL), 'y', CB, CF + .1), 'INTERSECT'); cut(cab, room, 'DIFFERENCE')
WY, WZ = (F + .38, CF - .16), (1.97, 2.52)      # side windows
SCREEN = fillet([(.055, 1.95), (1.10, 1.95), (1.055, 2.50), (.88, 2.69), (.055, 2.69)], [.09, .09, .07, .07, .09]); WINDOW = rect(WY, WZ, .06)


def pocket(o, s, pts, d):
    """pressed-in field on the side of the cab; must not cross the belt"""
    n = len(pts); v = [(s * (sx(z) - d), y, z) for y, z in pts] + [(s * 1.5, y, z) for y, z in pts]
    cut(o, mesh('t', v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], GREEN), 'DIFFERENCE')


def seam(name, s, pts, r=.005, out=.0, m=BLACK, res=0):
    """line on the side of the cab: gaps and rubber seals"""
    P = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        P.append(a)
        if (a[1] - BELT) * (b[1] - BELT) < 0: w = (BELT - a[1]) / (b[1] - a[1]); P.append((a[0] + (b[0] - a[0]) * w, BELT))
    return tube(name, [(s * (sx(z) + out), y, z) for y, z in P], r, m, True, res)


for s in (-1, 1): cut(cab, prism('t', [(s * x, z) for x, z in SCREEN], 'y', CF - .2, CF + .1), 'DIFFERENCE'); cut(cab, prism('t', WINDOW, 'x', s * .95, s * 1.5), 'DIFFERENCE')
DY = (F + .25, CF - .06); DOOR = fillet([(DY[0], 2.61), (DY[0], 1.855), (F + .72, 1.16), (DY[1], 1.16), (DY[1], 2.61)], [.05, .12, .05, .05, .05])
mid = Vector((sum(p[0] for p in DOOR) / len(DOOR), sum(p[1] for p in DOOR) / len(DOOR))); inner = [tuple(mid + (Vector(p) - mid) * .991) for p in DOOR]
def opening(name, pts, s):
    """tool for the door: from the floor down only the outer skin, or the door takes a piece of floor along"""
    o = prism(name, pts, 'x', s * 1.0, s * 1.5); cut(o, box('t3', (s * .9, s * 1.195), (F, CF), (1.0, FLOOR), bevel=0), 'DIFFERENCE'); return o


for s, n in ((-1, 'L'), (1, 'R')):
    d = cab.copy(); d.data = cab.data.copy(); d.name = 'Door_' + n; col.objects.link(d)
    cut(d, opening('t', inner, s), 'INTERSECT'); cut(cab, opening('t', DOOR, s), 'DIFFERENCE')
    pocket(d, s, fillet([(F + .53, 1.66), (F + 1.20, 1.66), (F + 1.20, 1.82), (F + .42, 1.82)], .025, 3), .014); pocket(d, s, fillet([(F + .67, 1.44), (F + 1.20, 1.44), (F + 1.20, 1.62), (F + .55, 1.62)], .025, 3), .014)
    q = d.modifiers.new('Bevel', 'BEVEL'); q.width = .005; q.segments = 2; q.limit_method = 'ANGLE'
# left side behind the door, from open_40 and canvas_34: fixed panel, engine door, battery box
pocket(cab, -1, rect((F - .33, F + .15), (1.90, 2.55), .05), .012); pocket(cab, -1, rect((F - 1.12, F - .53), (1.90, 2.52), .05), .012)
seam('Seam_Engine', -1, rect((F - 1.24, F - .40), (1.655, 2.585), .05)); seam('Seam_Battery', -1, [(F - .74, 1.615), (F - 1.27, 1.615), (F - 1.215, .93), (F - .80, .93)])
boxes('Cab_Hinges_L', [((-sx(z) - .016, -sx(z) + .02), (F + y - .05, F + y + .05), (z - .025, z + .025)) for y, z in ((-.40, 2.40), (-.40, 1.93), (-.80, 1.42), (-.80, 1.08))] + [((-sx(z) - .03, -sx(z) + .02), (F - 1.29, F - 1.17), (z - .012, z + .012)) for z in (2.36, 1.80, 1.36, 1.05)], DARK, .1)
q = cab.modifiers.new('Bevel', 'BEVEL'); q.width = .008; q.segments = 2; q.limit_method = 'ANGLE'
# front: panel with crease, brow, letters, eyelets
prism('Front_Panel', [(CF - .01, 1.925), (CF + .004, 1.92), (CF + .026, 1.855), (CF + .012, 1.375), (CF - .01, 1.36)], 'x', -1.13, 1.13, GREEN, .006)
c = bpy.data.curves.new('MAN', 'FONT'); c.body = 'M\u00b7A\u00b7N'; c.size = .135; c.space_character = 1.25; c.extrude = .008; c.offset = .003; c.resolution_u = 2; c.align_x = 'CENTER'; c.materials.append(BLACK); o = bpy.data.objects.new('Front_Letters', c); o['size'] = .3
o.matrix_world = Matrix.Translation((0, CF + .022, 1.575)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'); col.objects.link(o)
tube('Front_Handle', bend([(-.10, CF + .01, 1.90), (-.10, CF + .05, 1.905), (.10, CF + .05, 1.905), (.10, CF + .01, 1.90)], .02), .008, GREEN, res=1)
top = lambda d: [(x - d, z - (d if z > 2.6 else 0)) for x, z in half[2:]]
brow = top(-.012) + [(-x, z) for x, z in reversed(top(-.012))] + [(-x, z) for x, z in top(.028)] + [(x, z) for x, z in reversed(top(.028))]; n = len(half[2:]) * 2
mesh('Roof_Brow', [(x, y, z) for y in (CF - .05, CF + .035) for x, z in brow], [f for i in range(n - 1) for j in (2 * n - 1 - i,) for f in ((i, i + 1, j - 1, j), (i + 2 * n, j + 2 * n, j - 1 + 2 * n, i + 1 + 2 * n), (i, i + 2 * n, i + 1 + 2 * n, i + 1), (j, j - 1, j - 1 + 2 * n, j + 2 * n))] + [(0, 2 * n - 1, 4 * n - 1, 2 * n), (n - 1, 3 * n - 1, 3 * n, n)], GREEN)
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; Y0 = CB if s < 0 else F + .05
    prism('Roof_Lip_' + n, [(s * x, z) for x, z in ((1.14, 2.588), (1.166, 2.578), (1.170, 2.592), (1.075, 2.712), (1.06, 2.70))], 'y', Y0, CF, GREEN, .003)
    box('Roof_Vent_' + n, (s * .20, s * .52), (CF - .01, CF + .045), (2.755, 2.80), GREEN, .01); boxes('Wheel_House_' + n, [((s * .70, s * .72), (CB + .05, F + .42), (1.0, 1.56)), ((s * .70, s * .72), (F + .42, CF - .1), (1.0, 1.30))], DARK)
    mesh('Windscreen_' + n, [(s * x, CF - .02, z) for x, z in SCREEN], [tuple(range(len(SCREEN)))], GLASS); tube('Screen_Seal_' + n, [(s * x, CF + .002, z) for x, z in SCREEN], .016, BLACK, True, 1)
    mesh('Door_Glass_' + n, [(s * (sx(z) - .02), y, z) for y, z in WINDOW], [tuple(range(len(WINDOW)))], GLASS); seam('Door_Seal_' + n, s, WINDOW, .013, -.004, res=1)
    prism('Door_Divider_' + n, [(s * (sx(WZ[0]) - .035), WZ[0]), (s * (sx(WZ[0]) - .004), WZ[0]), (s * (sx(WZ[1]) - .004), WZ[1]), (s * (sx(WZ[1]) - .035), WZ[1])], 'y', sum(WY) / 2 - .012, sum(WY) / 2 + .012, DARK)
    tube('Door_Handle_' + n, bend([(s * 1.225, F + .37, 1.775), (s * 1.275, F + .38, 1.775), (s * 1.275, F + .52, 1.785), (s * 1.255, F + .54, 1.785)], .02), .013, BLACK, res=1)
    box('Marker_Side_' + n, (s * 1.24, s * 1.272), (F - .10, F - .04), (1.69, 1.75), ORANGE, .012); box('Marker_Foot_' + n, (s * 1.24, s * 1.252), (F - .115, F - .025), (1.675, 1.765), DARK, .003)
    studs('Cab_Eyelets_' + n, [((s * x, CF, 1.895 if x > .06 else 1.90), (0, 1, 0)) for x in (.17, .42, .67, .92, 1.10)], .016, .010, DARK, 8); studs('Door_Eyelets_' + n, [((s * (sx(z) - .001), y, z), (s, 0, .13)) for y, z in ((F + .42, 1.90), (F + .80, 1.90), (F + 1.15, 1.90), (F + .30, 2.15), (F + .30, 2.42), (F + .45, 2.57), (F + .80, 2.57), (F + 1.15, 2.57))], .016, .010, DARK, 8)
    # trim around the wheel arch, bolted on
    arch = [(.86, .93), (.40, 1.635), (-.57, 1.635), (-.80, .89), (-.68, .89), (-.475, 1.495), (.325, 1.495), (.74, .93)]
    prism('Arch_' + n, [(F + y, z) for y, z in arch], 'x', s * 1.10, s * 1.268, GREEN, .006)
    studs('Arch_Bolts_' + n, [((s * 1.268, F + y, z), (s, 0, 0)) for y, z in ((.76, 1.00), (.58, 1.27), (.41, 1.53), (.28, 1.60), (-.10, 1.60), (-.46, 1.60), (-.57, 1.53), (-.66, 1.25), (-.75, .96))], .011, .008)
    # mirrors: turned so that the driver sees straight back in them. EYE is the one of the game's driver; the right one stands further ahead, or the pillar hides it
    EYE = Vector((-.65, F + .544, 2.44)); C = Vector((s * 1.43, CF + (.105 if s < 0 else .28), 2.29)); w = (EYE - C) * Vector((1, 1, 0)); face = (w.normalized() + Vector((0, -1, 0))).normalized(); turn = Matrix.Translation(C) @ Matrix.Rotation(math.atan2(face.x, -face.y), 4, 'Z')
    ax, ay = (C - face * .075).x, (C - face * .075).y
    tube('Mirror_Arm_' + n, bend([(s * 1.14, CF + .01, 2.51), (s * 1.22, CF + .03, 2.55), (ax, ay, 2.54), (ax, ay, 2.06), (s * 1.24, CF + .03, 2.00), (s * 1.16, CF + .01, 2.00)], .07), .012, BLACK)
    boxes('Mirror_Feet_' + n, [((s * 1.10, s * 1.18), (CF - .03, CF + .03), (z - .035, z + .035)) for z in (2.51, 2.00)], DARK, .1)
    for o in (box('Mirror_' + n, (-.09, .09), (.004, .054), (-.20, .20), BLACK, .025), box('Mirror_Glass_' + n, (-.075, .075), (0, .004), (-.185, .185), GLASS, 0)): o.data.transform(turn)
    tube('Mirror_Clamp_' + n, [turn @ Vector((0, y, 0)) for y in (.05, .085)], .016, BLACK, res=1)
    # corner pods that keep dirt off the door, with the indicator below
    pod = fillet([(s * 1.09, CF - .04), (s * 1.10, CF + .095), (s * 1.285, CF + .075), (s * 1.285, CF - .045)], .04, 4)
    prism('Pod_' + n, pod, 'z_', 1.50, 1.90, GREEN, .02)
    lathe('Indicator_Pod_' + n, [(.004, s * 1.00), (.030, s * 1.08), (.044, s * 1.17), (.044, s * 1.205)], (0, CF + .005, 1.44), GREEN, 20); lathe('Indicator_' + n, [(.040, s * 1.205), (.040, s * 1.245), (.015, s * 1.262)], (0, CF + .005, 1.44), ORANGE, 20)
    # step below the door
    tube('Cab_Step_Frame_' + n, bend([(s * 1.17, F + 1.31, 1.12), (s * 1.19, F + 1.20, .93), (s * 1.19, F + .84, .93)], .03), .016, DARK, res=1)
    tube('Cab_Step_Rods_' + n, [(s * 1.20, F + .90, .93), (s * 1.22, F + .90, .67), (s * 1.22, F + 1.14, .67), (s * 1.20, F + 1.14, .93)], .010, DARK, res=1); box('Cab_Step_Tread_' + n, (s * 1.15, s * 1.25), (F + .87, F + 1.17), (.655, .68), DARK, .004); box('Cab_Step_Upper_' + n, (s * 1.08, s * 1.20), (F + .84, F + 1.20), (.925, .945), DARK, .004)
    # headlight behind its cage
    lathe('Headlight_' + n, [(.085, -.05), (.085, .02), (.02, .035)], (s * .81, F0 - .12, .98), LAMP, 28, 'y'); lathe('Headlight_Pot_' + n, [(.03, -.16), (.075, -.13), (.095, -.04), (.095, .015), (.088, .018)], (s * .81, F0 - .12, .98), BLACK, 28, 'y')
    front = lambda x, z: (s * x, F0 - .035 - .14 * ((1.08 - z) / .32) ** 2, z); g = bend([front(.62, 1.08), front(.62, .76), front(1.00, .76), front(1.00, 1.08)], .05)
    tube('Lamp_Cage_' + n, g, .009, DARK, res=1)
    for i, x in enumerate((.695, .77, .85, .925)): small(tube(f'Lamp_Cage_V{i}_{n}', [front(x, z) for z in (1.08, .97, .86, .76)], .005, DARK, res=0), .3)
    for i, z in enumerate((1.0, .92, .84)): small(tube(f'Lamp_Cage_H{i}_{n}', [front(.62, z), front(1.0, z)], .005, DARK, res=0), .3)
    for e, x in enumerate((.62, 1.0)): tube(f'Lamp_Cage_Side{e}_{n}', [front(x, .80), (s * x, F0 - .36, .86), (s * x, F0 - .36, 1.06)], .009, DARK, res=1)
    # wipers: two arms and a blade
    small(tube('Wiper_' + n, [(s * .55, CF + .03, 1.925), (s * .30, CF + .035, 2.12)], .010, BLACK, res=1), .3); small(tube('Wiper_Arm_' + n, [(s * .49, CF + .03, 1.925), (s * .24, CF + .035, 2.12)], .006, BLACK, res=0), .3); small(tube('Wiper_Blade_' + n, [(s * .33, CF + .014, 1.98), (s * .16, CF + .014, 2.42)], .009, BLACK, res=0), .3)
    # tow hook
    prism('Tow_Hook_' + n, [(F0 - .24, 1.10), (F0 + .02, 1.10), (F0 + .035, 1.06), (F0 - .02, 1.02), (F0 - .05, .94), (F0 - .11, .87), (F0 - .24, .87)], 'x', s * .30, s * .345, DARK, .006)
BUMP = [(F0 - .24, 1.11), (F0 - .03, 1.11), (F0, 1.145), (F0, 1.31), (F0 - .02, 1.33), (F0 - .24, 1.33)]
prism('Bumper', BUMP, 'x', -1.25, 1.25, GREEN, .008); box('Plate_Front', (-.27, .27), (F0, F0 + .006), (1.165, 1.275), DARK, 0)
prism('Tow_Bracket', [(-.72, 1.11), (.72, 1.11), (.52, .80), (-.52, .80)], 'y', F0 - .28, F0 - .24, DARK, .005); tube('Tow_Loop', bend([(-.20, F0 - .24, .93), (-.17, F0 - .06, 1.05), (.17, F0 - .06, 1.05), (.20, F0 - .24, .93)], .05), .014, DARK, res=1)
box('Tow_Jaw', (-.05, .05), (F0 - .24, F0 - .12), (.86, .95), DARK, .01); tube('Tow_Jaw_Hook', bend([(0, F0 - .12, .92), (0, F0 - .03, .90), (0, F0 - .05, .81), (0, F0 - .12, .83)], .04), .018, DARK, res=1)
# roof: ring for the MG, hatch, square frame on posts
RY = F + .75; lathe('Roof_Ring', [(.42, -.02), (.42, .05), (.36, .05), (.36, -.06)], (0, RY, 2.83), GREEN, 40, 'z', False); cut(cab, lathe('t', [(.362, -.2), (.362, .2)], (0, RY, 2.80), GREEN, 40, 'z'), 'DIFFERENCE')      # the lid is in roof_gun.py
tube('Roof_Frame', [(x, RY + y, 2.955) for x, y in ((-.33, -.47), (.33, -.47), (.47, -.33), (.47, .33), (.33, .47), (-.33, .47), (-.47, .33), (-.47, -.33))], .015, GREEN, True, 1)
for x in (-.47, .47):
    for y in (-.47, .47): tube(f'Roof_Frame_Post_{x}{y}', [(x * .85, RY + y * .85, 2.78), (x * .85, RY + y * .85, 2.955)], .014, GREEN, res=1)
studs('Roof_Frame_Studs', [((x * .47, RY + y * .47, 2.965), (0, 0, 1)) for x, y in ((-1, -.4), (-1, .4), (1, -.4), (1, .4), (-.4, 1), (.4, 1), (-.4, -1), (.4, -1))], .012, .045)
exec(compile(open(os.path.join(HERE, 'cab_interior.py'), encoding='utf-8').read(), 'cab_interior.py', 'exec'))
# ---- points and pivots for the export
def point(name, p):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .1; e.location = p; col.objects.link(e)


for n, p in {'P_driver_idle': (SX, SY, SZ), 'P_passenger_m_idle': (.24, SY, SZ), 'P_passenger_r_idle': (.78, SY, SZ), 'P_getin_l': (-1.75, F + .85, 0), 'P_getin_r': (1.75, F + .85, 0), 'P_door_l': (-1.22, DY[1], 1.8), 'P_door_r': (1.22, DY[1], 1.8),
             'P_steering': SW, 'P_fuel': (1.17, F - 1.15, 1.80), 'P_exhaust': pick((-.95, -.86, .80), (-.95, -.76, .80), (-1.20, -1.98, .80)), 'P_com': (0, T['com'], 1.10)}.items(): point(n, p)
# ---- right side behind the door: spare wheel with ladder, tank; left: silencer
wheel('Spare', .99, F - .61, 2.27, 1)
prism('Spare_Gusset', [(F + .06, 1.93), (F - .24, 1.635), (F + .06, 1.635)], 'x', .95, 1.245, GREEN, .006); box('Tank_Lid', (.76, 1.262), (CB - .01, F - .50), (1.59, 1.665), GREEN, .012)
tube('Ladder', bend([(1.27, F - .37, 1.70), (1.27, F - .37, 2.81), (1.27, F - .85, 2.81), (1.27, F - .85, 1.70)], .12), .022)
for z in (2.17, 2.41): tube(f'Rung_{z}', [(1.27, F - .37, z), (1.27, F - .85, z)], .013, res=1)
box('Ladder_Foot', (1.24, 1.29), (F - .87, F - .35), (1.745, 1.79), GREEN, .005); tube('Ladder_Axis', [(1.25, F - 1.05, 1.70), (1.25, F - .33, 1.70)], .022); boxes('Ladder_Bearings', [((1.21, 1.275), (y - .025, y + .025), (1.655, 1.73)) for y in (F - 1.02, F - .84, F - .38)], GREEN, .2)
box('Spare_Carrier', (.76, .84), (F - .72, F - .50), (1.66, 2.80), DARK, .01)
BF, BR = T['bed']
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; X = s * 1.19; y0, y1, ribs, first, hooks, lamp = pick((-.86, .14, 11, -.80, (-.72, -.36, 0), .10), (-.55, .14, 7, -.475, (-.40, -.02), -.51) if s > 0 else (-.86, .14, 11, -.80, (-.72, -.36, 0), -.82), (-1.50, -.38, 12, -1.42, (-1.34, -.94, -.54), -1.46))
    box(f'Storage_{s}', (s * .62, X), (y0, y1), (.98, 1.42), GREEN, .012)
    for i in range(ribs): prism(f'Storage_Rib_{n}{i}', fillet([(first + i * .0835 + a, z) for a, z in ((0, 1.04), (.045, 1.04), (.045, 1.36), (0, 1.36))], .018, 2), 'x', X, X + s * .010, GREEN, .004)
    boxes(f'Storage_Latch_{n}', [((X, X + s * .028), (y - .014, y + .014), z) for y in hooks for z in ((1.24, 1.385), (.985, 1.045))], GREEN, .2)
    studs('Marker_Box_' + n, [((X, lamp, 1.0), (s, 0, 0))], .034, .012, ORANGE, 16)
SIL = pick(-.34, .03, -1.27); lathe('Silencer', [(.02, -.46), (.15, -.44), (.155, -.42), (.155, .30), (.15, .32), (.02, .34)], (-1.0, SIL, .80), DARK, 32, 'y')
if EIGHT:      # past the second axle inside the frame: that part is a guess; the open end points outwards (refs/ulrich10, 009)
    tube('Exhaust_Pipe', bend([(-.33, 1.02, .92), (-.33, -.48, .92), (-.92, -.72, .86), (-1.0, -.90, .80), (-1.0, -1.05, .80)], .12), .055, DARK); tube('Exhaust_End', bend([(-1.0, -1.70, .79), (-1.0, -1.88, .79), (-1.19, -1.98, .79)], .10), .075, DARK, res=2); studs('Exhaust_Mouth', [((-1.189, -1.9795, .79), (-.19, -.10, 0))], .064, .003, BLACK, 20, .11)
else: tube('Exhaust_Pipe', bend([(-.80, .98, 1.30), (-.92, .84, 1.24), (-.98, .62, .86), (-1.0, .30, .80), (-1.0, -.02, .80)], .12), .055, DARK)
if not EIGHT: lathe('Exhaust_Flex', [(.055, -.10)] + [(.055 + .012 * (i % 2), -.09 + i * .012) for i in range(16)] + [(.055, .10)], (0, 0, 0), DARK, 20, 'z')
if not EIGHT: o = bpy.data.objects['Exhaust_Flex']; o.data.transform(Matrix.Translation((-.955, .73, 1.05)) @ Vector((.06, .22, .38)).to_track_quat('Z', 'Y').to_matrix().to_4x4())
if not EIGHT: lathe('Exhaust_End', [(.085, -.26), (.085, 0), (.078, 0), (.078, -.26)], (-1.0, -.45 if SIX else -.79, .78), DARK, 28, 'y', False)
# the winch takes the place outside the frame on the right, so the tanks beside it are between the frame rails (their place is a guess)
for x, y in pick(((.24, (-1.50, -1.15)), (-.62, (-1.75, -1.40)), (-.24, (-1.50, -1.15))), ((.24, (-.98, -.63)), (-.62, (-2.44, -2.09)), (.62, (-2.44, -2.09))), ((.24, (-2.60, -2.25)), (-.62, (-4.24, -3.89)), (.62, (-4.24, -3.89)))): lathe(f'Air_Tank_{x}{y[0]}', [(.02, y[0]), (.08, y[0] + .015), (.10, y[0] + .05), (.10, y[1] - .05), (.08, y[1] - .015), (.02, y[1])], (x, 0, 1.10), DARK, 24, 'y')
if SIX:      # only the 7 t, from refs/ulrich7 (75, 77): second exhaust pipe behind the tank, which crosses below the gearbox to the silencer (that part is a guess), air tank below the short box, lamps between the wheels
    tube('Exhaust_Pipe_R', bend([(.72, .885, 1.62), (1.0, .885, 1.52), (1.03, .69, 1.25), (1.03, .69, .90), (.93, .87, .78), (.45, .95, .68), (-.55, .95, .68), (-.94, .74, .78), (-.985, .55, .84)], .12), .055, DARK); boxes('Exhaust_Clamp_R', [((.965, 1.095), (.625, .755), (1.12, 1.15))], DARK, .1)
if SIX or EIGHT:
    y = pick(0, 0, -.90); lathe('Air_Tank_Box', [(.02, y - .32), (.08, y - .305), (.10, y - .27), (.10, y + .02), (.08, y + .055), (.02, y + .07)], (.95, 0, .87), DARK, 24, 'y'); y = sum(T['axles'][-2:]) / 2
    for s in (-1, 1): n = 'L' if s < 0 else 'R'; box('Marker_Mid_Holder_' + n, (s * 1.0, s * 1.01), (y - .04, y + .04), (1.06, 1.30), DARK, 0); studs('Marker_Mid_' + n, [((s * 1.01, y, 1.10), (s, 0, 0))], .034, .012, ORANGE, 16)
# ---- bed
box('Bed_Floor', (-1.22, 1.22), (BR + .03, BF - .03), (1.50, 1.565), WOOD); boxes('Bed_Planks', [((-1.188 + i * .1485, -1.188 + i * .1485 + .143), (BR + .045, BF - .055), (1.56, 1.58)) for i in range(16)], WOOD, 1.2); box('Board_Front', (-1.25, 1.25), (BF - .05, BF), (1.42, 2.53), GREEN); box('Board_Rear', (-1.19, 1.19), (BR, BR + .04), (1.50, 2.32), GREEN)
boxes('Board_Front_Ribs', [((-1.25, 1.25), (BF, BF + .025), (z, z + .05)) for z in (1.42, 1.95, 2.48)] + [((x - .03, x + .03), (BF, BF + .025), (1.47, 2.48)) for x in (-1.22, -.62, 0, .62, 1.22)])
L = (BF - .06 - BR - .06) / T['panels']
# pressed side boards: section from the photo side_right, (how far in from the outer face, height)
PRESS = [(0, 2.32), (0, 2.225), (.006, 2.22), (.006, 2.085), (.024, 2.07), (.024, 1.965), (0, 1.94), (0, 1.86), (.024, 1.835), (.024, 1.60), (0, 1.565), (0, 1.50)]
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; SEAM = BF - .06 - 2 * L; [box('Bed_Beam_' + n + e, (s * 1.17, s * 1.25), y, (1.42, 1.50), GREEN) for e, y in ([('', (BR, SEAM)), ('_Front', (SEAM, BF))] if EIGHT else [('', (BR, BF))])]      # 10 t: cut where the camouflage has its seam
    for i in range(T['panels']):
        a = BF - .06 - i * L; b = a - L; y0, y1 = b + .05, a - .03; W = y1 - y0
        prism(f'Board_{n}{i}', [(s * (1.238 - d), z) for d, z in PRESS] + [(s * 1.20, 1.50), (s * 1.20, 2.32)], 'y', y0, y1, GREEN)
        boxes(f'Board_Ends_{n}{i}', [((s * 1.198, s * 1.242), (y, y + .04), (1.498, 2.322)) for y in (y0 - .003, y1 - .037)])
        tube(f'Rail_{n}{i}', bend([(s * 1.2, a - .1, 2.3), (s * 1.2, a - .1, 2.49), (s * 1.2, b + .12, 2.49), (s * 1.2, b + .12, 2.3)], .06), .016); tube(f'Rail_Mid_{n}{i}', [(s * 1.2, (a + b) / 2, 2.32), (s * 1.2, (a + b) / 2, 2.49)], .012, res=1)
        boxes(f'Rail_Foot_{n}{i}', [((s * 1.17, s * 1.23), ((a + b) / 2 - .045, (a + b) / 2 + .045), (2.318, 2.35))], GREEN, .1)
        point(f'P_board_{n.lower()}{i}', (s * 1.257, (y0 + y1) / 2, 1.490))      # hinge: the board hangs down 180 degrees when open (mns, 2673, 2693)
        box(f'Post_{n}{i}', (s * 1.18, s * 1.262), (b - .045, b + .045), (1.36, 2.36), GREEN)
    box(f'Post_Front_{n}', (s * 1.18, s * 1.262), (BF - .075, BF + .015), (1.36, 2.53), GREEN)
    # below the bed: plate with holes, mudguard with flap
    plate = prism('Subframe_' + n, [(y + pick(0, -.48, -2.28), z) for y, z in ((-2.62, 1.42), (-.92, 1.42), (-1.12, 1.27), (-2.40, 1.27))], 'x', s * 1.0, s * 1.012, DARK)
    for y in [y + pick(0, -.48, -2.28) for y in (-2.32, -2.17, -2.02, -1.50, -1.35, -1.20)]: cut(plate, prism('t', fillet([(y - .035, 1.29), (y + .035, 1.29), (y + .035, 1.40), (y - .035, 1.40)], .034, 3), 'x', s * .9, s * 1.1), 'DIFFERENCE')
    RA = T['axles'][-1]; guard = [(.10, 1.405), (-.32, 1.405), (-.50, 1.37), (-.63, 1.25), (-.70, 1.10), (-.735, .96)]
    prism('Mudguard_' + n, [(RA + y, z) for y, z in guard] + [(RA + y * .985 + .010, z - .012) for y, z in reversed(guard)], 'x', s * .80, s * 1.21, BLACK, 0); prism('Mudflap_' + n, [(RA - .735, 1.02), (RA - .775, .70), (RA - .767, .70), (RA - .725, 1.02)], 'x', s * .80, s * 1.21, BLACK, 0)
    boxes('Mudguard_Bar_' + n, [((s * .44, s * 1.19), (RA - .60, RA - .57), (1.28, 1.31))], DARK); studs('Marker_Rear_' + n, [((s * 1.21, RA - .72, 1.06), (s, 0, 0))], .034, .012, ORANGE, 16)
    # lamp bar from open_41: indicator outside, tail and brake light inside, reflector below
    box('Rear_Turn_' + n, (s * 1.05, s * 1.17), (BR + .02, BR + .12), (1.32, 1.40), ORANGE); box('Rear_Light_' + n, (s * .84, s * 1.045), (BR + .02, BR + .12), (1.32, 1.40), RED); box('Light_Bracket_' + n, (s * .82, s * 1.19), (BR + .121, BR + .15), (1.31, 1.45), DARK, .004)
    lathe('Reflector_' + n, [(.045, -.01), (.045, .01), (.01, .012)], (s * 1.12, BR + .07, 1.265), RED, 20, 'y')
for i in range(7): y = BR + .25 + i * (BF - BR - .5) / 6; boxes(f'Bed_Cross_{i}', [((-1.17, 1.17), (y - .03, y + .03), (1.488, 1.50)), ((-1.17, 1.17), (y - .005, y + .005), (1.42, 1.488)), ((-1.17, 1.17), (y - .03, y + .03), (1.41, 1.42))], DARK)
for s in (-1, 1): box(f'Bed_Rail_{s}', (s * .36, s * .44), (BR + .05, BF - .02), (1.25, 1.41), DARK, 0)
box('Fire_Box', (1.0, 1.19), (RA - 1.12, RA - .92), (1.10, 1.38), GREEN, .012); boxes('Fire_Label', [((1.19, 1.192), (RA - 1.065, RA - .975), (1.20, 1.32))], RED, .1)
# ---- tailgate from open_02, open_33, open_34: hangs down 180 degrees when open, steps on the inside fold out
point('P_tailgate', (0, BR, 1.47))
for n, x, z in (('Side_L', (-1.19, -1.14), (1.50, 2.32)), ('Side_R', (1.14, 1.19), (1.50, 2.32)), ('Bottom', (-1.14, 1.14), (1.50, 1.54)), ('Top', (-1.14, 1.14), (2.28, 2.32)), ('Mid', (-1.14, 1.14), (1.90, 1.93)), ('Swage', (-1.14, 1.14), (2.08, 2.13)), ('Rib_L', (-.45, -.39), (1.54, 1.90)), ('Rib_R', (.39, .45), (1.54, 1.90))):
    box('Gate_' + n, x, (BR - .015, BR + .002), z, GREEN, .004)
tube('Gate_Bar', [(-.88, BR + .02, 2.46), (.88, BR + .02, 2.46)], .013)
for x in (-.85, 0, .85): lathe(f'Gate_Hinge_{x}', [(.02, -.07), (.02, .07)], (x, BR, 1.47), DARK, 12)
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; X = s * .65; HZ, HY = 2.13, BR + .06
    tube('Gate_Hoop_' + n, [(s * 1.12, BR + .02, 2.30), (s * 1.12, BR + .02, 2.46), (s * 1.09, BR + .02, 2.49), (s * .91, BR + .02, 2.49), (s * .88, BR + .02, 2.46), (s * .88, BR + .02, 2.30)], .016)
    box('Gate_Reflector_' + n, (s * .93, s * 1.13), (BR + .038, BR + .043), (2.11, 2.15), RED, 0)
    for e in (-1, 1): box(f'Gate_Bracket_{n}{e}', (X + e * .205, X + e * .215), (BR + .04, BR + .085), (1.92, 2.17), DARK, 0)
    point('P_step_' + n.lower(), (X, HY, HZ))
    for i in range(11): box(f'Step_{n}_Bar_{i}', (X - .195 + i * .038, X - .185 + i * .038), (HY - .01, HY + .01), (HZ - .19, HZ - .01), DARK, 0)
    for i, z in enumerate((HZ - .20, HZ - .01)): box(f'Step_{n}_Edge_{i}', (X - .2, X + .2), (HY - .012, HY + .012), (z, z + .012), DARK, 0)
# outside of the tailgate, from open_26
prism('Gate_Swage', [(BR - .015, 2.32), (BR - .034, 2.315), (BR - .034, 2.21), (BR - .017, 2.19), (BR - .017, 2.12), (BR - .034, 2.10), (BR - .034, 2.02), (BR - .017, 2.0), (BR - .017, 1.94), (BR - .034, 1.92), (BR - .034, 1.87), (BR - .015, 1.85)], 'x', -1.15, 1.15, GREEN)
boxes('Gate_Stiffeners', [((x - .03, x + .03), (BR - .05, BR - .012), (1.42, 1.80)) for x in (-.42, .42)] + [((-1.19, 1.19), (BR - .034, BR - .012), (1.50, 1.545))])
RA = T['axles'][-1]; PY = T['plate']; box('Plate_Rear', (-1.12, -.84), (PY, PY + .010), (.735, .915), DARK, 0); box('Plate_Holder', (-1.14, -.82), (PY + .010, PY + .024), (.72, .96), DARK, .004)      # 5 t: below the carrier of the jerrycans (8399); 7 t: on the mudflap (ulrich7, 110)
# rear of the frame: cross member, coupling, shackles, couplings for the trailer, marker cross for the convoy light
YR = BR + .35; box('Rear_Member', (-.62, .62), (YR - .04, YR + .02), (.97, 1.27), DARK, .01); lathe('Tow_Coupling', [(.06, -.16), (.085, -.12), (.085, -.02), (.12, 0), (.12, .06)], (0, YR - .06, 1.08), DARK, 24, 'y')
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; prism('Rear_Bracket_' + n, [(YR - .09, 1.27), (YR - .09, 1.10), (YR - .04, .97), (YR + .30, .97), (YR + .30, 1.27)], 'x', s * .46, s * .50, DARK, .006); tube('Rear_Shackle_' + n, bend([(s * .53, YR - .05, 1.05), (s * .53, YR - .15, 1.0), (s * .43, YR - .15, 1.0), (s * .43, YR - .05, 1.05)], .04), .014, DARK, res=1)
    lathe('Rear_Reflector_Low_' + n, [(.035, 0), (.035, .012), (.005, .014)], (s * .60, YR - .052, .93), RED, 16, 'y')
for x, z in ((-.25, 1.20), (.25, 1.20), (.33, 1.12)): lathe(f'Air_Coupling_{x}', [(.035, -.05), (.035, 0), (.025, 0)], (x, YR - .04, z), RED if x > .3 else DARK, 14, 'y')
lathe('Convoy_Plate', [(.11, -.004), (.11, .004)], (-.27, YR - .06, .82), GREEN, 28, 'y'); boxes('Convoy_Cross', [((-.27 - a, -.27 + a), (YR - .068, YR - .063), (.82 - b, .82 + b)) for a, b in ((.105, .030), (.030, .105))], WHITE, .15); box('Convoy_Holder', (-.29, -.25), (YR - .055, YR - .03), (.80, 1.0), DARK, 0)
exec(compile(open(os.path.join(HERE, 'outside_details.py'), encoding='utf-8').read(), 'outside_details.py', 'exec'))
ring = RY
for n in ['winch', 'roof_gun', 'markings'] + ['tank'] * EIGHT: exec(compile(open(os.path.join(HERE, n + '.py'), encoding='utf-8').read(), n + '.py', 'exec'))
assert RY == ring and abs(bpy.data.objects['P_mount'].matrix_basis.translation.y - ring) < 1e-6, 'a script has overwritten RY, the middle of the roof ring'      # these scripts share their names
# ---- benches for troops: own part, dimensions are estimates (no photo shows them)
SEATS, PITCH, BENCH = T['seats'], .68, 2.03
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; y1 = BF - .12; y0 = y1 - SEATS * PITCH
    for i in range(3): box(f'Bench_Slat_{n}{i}', (s * (.76 + i * .14), s * (.88 + i * .14)), (y0, y1), (BENCH - .03, BENCH), GREEN, .006)
    for i in range(5):
        y = y0 + .15 + i * (y1 - y0 - .3) / 4; box(f'Bench_Leg_{n}{i}', (s * .79, s * .82), (y - .02, y + .02), (1.58, BENCH - .03), DARK, 0); box(f'Bench_Arm_{n}{i}', (s * .79, s * 1.19), (y - .02, y + .02), (BENCH - .06, BENCH - .03), DARK, 0)
    for i in range(SEATS): point(f'S_{n}{i + 1}', (s * .95, y1 - (i + .5) * PITCH, BENCH))
point('S_rear', (0, BR, 1.5))
# ---- canvas on bows; the 10 t never had one
if not OPEN and not EIGHT:
    arc = [(1.235, 2.10), (1.235, 2.72)] + [(1.235 * math.cos(a), 2.72 + .75 * math.sin(a) ** .85) for a in (math.radians(d) for d in range(12, 90, 13))]
    around = lambda d: [(x - d, z - (d if z > 2.8 else 0)) for x, z in arc] + [(0, 3.47 - d)] + [(d - x, z - (d if z > 2.8 else 0)) for x, z in reversed(arc)]
    BOWS = [BR + .06 + i * (BF - BR - .14) / 4 for i in range(5)]; NY = 33; arc0 = around(0); m = len(arc0); v = []; hem = 2.07
    for j in range(NY):      # the cloth sinks a little between the bows and flutters at the hem
        y = BR - .02 + (BF - BR + .05) * j / (NY - 1); near = min(abs(y - b) for b in BOWS); sink = min(near / .55, 1) ** 1.4 * .030
        for i, (x, z) in enumerate(arc0):
            w = .006 * math.sin(j * 2.3 + i) if z < 2.8 else 0; side = 1 if x > 0 else -1
            v.append((x + (side * (.024 + w) if z < 2.2 else -side * sink * .55 if z < 2.8 else -x * sink * .3), y, (hem + .012 * math.cos(j * math.pi)) if z < 2.2 else z - (sink if z > 2.8 else 0)))
    f = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(NY - 1) for i in range(m - 1)]; k = (NY - 1) * m; f.append(tuple(range(k, k + m)))      # closed at the front, open at the rear, as in canvas_43
    cover = mesh('Canvas', v, f, CANVAS); q = cover.modifiers.new('Thick', 'SOLIDIFY'); q.thickness = .012; q.offset = -1
    tube('Canvas_Edge', [(x + (.02 if x > 0 else -.02) * (z < 2.2), BR - .02, max(z, hem)) for x, z in arc0], .012, CANVAS, res=1); tube('Canvas_Edge_Front', [(x, BF + .03, max(z, hem)) for x, z in arc0], .014, CANVAS, res=1)
    for s in (-1, 1):
        n = 'L' if s < 0 else 'R'; k = 17 if SIX else 15; ys = [BR + .10 + i * (BF - BR - .25) / (k - 1) for i in range(k)]
        small(tube('Canvas_Rope_' + n, [p for i, y in enumerate(ys) for p in ((s * 1.272, y - .05, 2.125), (s * 1.278, y, 2.14), (s * 1.272, y + .05, 2.125), (s * 1.255, y + .16, 2.02))][:-1], .005, DARK, res=0), .3)
        studs('Canvas_Eyelets_' + n, [((s * 1.266, y, 2.14), (s, 0, 0)) for y in ys], .017, .006, DARK, 8)
    for i in range(5): tube(f'Canvas_Bow_{i}', [(x, BR + .06 + i * (BF - BR - .14) / 4, z) for x, z in around(.062)], .018, DARK, res=1)

# seen from afar: how long parts stay in the detail levels (0.5 and more: third, 1 and more: last)
for o in col.objects:
    if o.name.startswith('Needle_'): o['size'] = .3
    elif o.name.startswith(('Mirror_L', 'Mirror_R', 'Pod_', 'Headlight_L', 'Headlight_R')): o['size'] = .9
    elif o.name.startswith(('Door_Glass', 'Plate_', 'Silencer')) or re.match(r'Hub_([LR]\d|Spare)$', o.name): o['size'] = 2
    elif o.name.startswith('Roof_Frame') and 'size' not in o: o['size'] = .9

# ---- report ----
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()


def size(names):
    P = [o.matrix_world @ v.co for o in col.objects if o.type != 'EMPTY' and o.name.startswith(names) for v in o.evaluated_get(dg).to_mesh().vertices]
    return [round(max(p[i] for p in P) - min(p[i] for p in P), 2) for i in range(3)], round(max(p.z for p in P), 2)


print('SIZE length', size(('Bumper', 'Board_Rear'))[0][1], 'width', size(('Bumper',))[0][0], 'cab top', size(('Cab', 'Roof'))[1], 'canvas top', size(('Canvas',))[1] if not OPEN and not EIGHT else '-', 'bed inside', round(BF - BR - .09, 2), 'x', 2.4)
print('TRIS', sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons) for o in col.objects if o.type != 'EMPTY'))
if not OPEN: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, f'kat1_{TYPE}.blend'))
if 'fast' in sys.argv: sys.exit()      # without the pictures
# ---- pictures ----
g = bpy.data.objects.new('Ground', bpy.data.meshes.new('g')); g.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g.data.materials.append(mat('Ground', (.32, .31, .29))); sc.collection.objects.link(g)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.55, .62, .7, 1)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2; sun.data.angle = .05; sun.rotation_euler = (.75, .25, .6); sc.collection.objects.link(sun)
fill = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'SUN')); fill.data.energy = 2.2; fill.data.use_shadow = False; fill.rotation_euler = (.9, 0, 3.9); sc.collection.objects.link(fill)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1000, 560; os.makedirs(os.path.join(HERE, 'renders', *pick([], ['7t'], ['10t'])), exist_ok=True)
for n, p, t, lens in (('front', (-6.5, 9.5, 2.2), (0, .1, 1.45), 45), ('rear', (6.5, -10, 2.6), (0, -.2, 1.5), 45), ('right', (17, -.3, 1.6), (0, -.35, 1.6), 62), ('left', (-17, -.3, 1.6), (0, -.35, 1.6), 62)):
    cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', *pick([], ['7t'], ['10t']), n + ('_open' if OPEN else '') + '.png'); bpy.ops.render.render(write_still=True)
for n, p, t, lens in (('close_front', (-3.0, 7.0, 1.7), (-.3, 3.3, 1.55), 40), ('close_left', (-5.2, 3.0, 1.7), (-1.0, 1.75, 1.55), 40), ('close_right', (4.6, 3.6, 2.1), (1.0, 1.9, 1.75), 38), ('close_bed', (5.0, -1.2, 1.5), (1.0, -1.9, 1.4), 38), ('close_rear', (-1.9, -8.0, 1.5), (-.1, -4.0, 1.35), 42), ('close_roof', (-1.9, .4, 4.1), (0, 2.3, 2.75), 32), ('close_tank', (3.6, .3, 2.0), (1.1, .85, 1.35), 36), ('close_cans', (3.4, -4.4, 1.7), (1.1, -3.6, 1.45), 34), ('close_left_rear', (-3.6, -4.2, 1.5), (-1.1, -3.1, 1.3), 34), ('close_battery', (-3.2, 1.0, 1.4), (-1.1, 1.5, 1.15), 34), ('close_latch', (2.3, -4.1, 1.95), (1.2, -3.9, 1.72), 40), ('close_gun', (-1.9, 4.6, 3.75), (0, 3.2, 3.05), 38), ('close_plate', (.5, 6.3, 1.5), (-.2, 3.6, 1.45), 45), ('close_sign', (-.2, -6.8, 1.5), (-.1, -4.2, 1.3), 34), ('close_under', (-3.6, .6, .55), (-.4, -1.4, .95), 32)):
    cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', *pick([], ['7t'], ['10t']), n + '.png'); bpy.ops.render.render(write_still=True)
cam.location = (-1.6, 4.9, 2.7); cam.data.lens = 30; cam.rotation_euler = (Vector((-.2, 2.9, 1.8)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', *pick([], ['7t'], ['10t']), 'cab.png')
for o in col.objects:
    if o.name.startswith(('Windscreen', 'Wiper', 'Mirror', 'Door_Glass')): o.hide_render = True
bpy.ops.render.render(write_still=True)
light = bpy.data.objects.new('Cabin', bpy.data.lights.new('Cabin', 'POINT')); light.data.energy = 25; light.data.shadow_soft_size = .3; light.location = (0, F + .8, 2.62); sc.collection.objects.link(light)
for n, p, t, lens in (('in_driver', (-.66, 2.72, 2.42), (-.60, 3.55, 1.88), 18), ('in_right', (-.75, 2.65, 2.40), (.70, 3.45, 1.70), 17), ('in_rear', (.05, 3.48, 2.30), (-.1, 2.4, 1.95), 15), ('in_feet', (-.35, 2.95, 1.95), (-.70, 3.5, 1.42), 18), ('in_door', (.2, 2.75, 2.1), (1.2, 3.0, 1.6), 18), ('in_panel', (-.62, 3.02, 2.33), (-.60, 3.45, 1.87), 26)):
    cam.location = p; cam.data.lens = lens; cam.data.clip_start = .02; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', *pick([], ['7t'], ['10t']), n + '.png'); bpy.ops.render.render(write_still=True)
