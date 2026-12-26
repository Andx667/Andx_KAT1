"""Rough model of the MAN KAT1 to scale: outside, hollow cab with doors, placeholder interior (no reference pictures yet). Metres, +Y forward, +X right, ground at Z=0.
Sizes: docs/PLAN.md. Measured from refs/commons/side_right, refs/ulrich/open_40 (side), canvas_36 (front), open_41 (rear).
Run: blender -b --factory-startup -P build_kat1.py [-- open]   -> kat1_5t.blend, renders/*.png"""
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
# axles (y), front of the bumper, bed from/to
TYPES = {'5t': dict(axles=(2.25, -2.25), front=3.66, bed=(.80, -4.36), panels=2)}
T = TYPES['5t']; OPEN = 'open' in sys.argv
bpy.ops.wm.read_homefile(use_empty=True); sc = bpy.context.scene
col = bpy.data.collections.new('KAT1'); sc.collection.children.link(col)


def mat(n, c, r=.8):
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    return m


GREEN = mat('Paint_Green', (.075, .105, .05)); BLACK = mat('Rubber', (.012, .012, .013)); GLASS = mat('Glass', (.02, .035, .04), .12); DARK = mat('Dark_Steel', (.03, .032, .03), .6)
CANVAS = mat('Canvas', (.085, .095, .06), .95); LAMP = mat('Lamp', (.75, .75, .7), .15); ORANGE = mat('Light_Orange', (.7, .15, .01), .3); RED = mat('Light_Red', (.5, .01, .01), .3); WHITE = mat('Plate_White', (.7, .7, .7))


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
    n = len(pts); at = lambda p, h: (h, *p) if axis == 'x' else (p[0], h, p[1])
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


def tube(name, pts, r, m=GREEN, closed=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new(name, c); col.objects.link(o); return o


def cut(o, other, op):
    q = o.modifiers.new('b', 'BOOLEAN'); q.operation = op; q.object = other; q.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(other)


# ---- wheels: 14.00 R 20, 1.26 m across
WR, WW, TX = .63, .375, 1.01


def wheel(n, x, y, z, s):
    t = [(.27, -.15), (.33, -.17), (.50, -.1875), (.585, -.18), (.63, -.15), (.63, .15), (.585, .18), (.50, .1875), (.33, .17), (.27, .15)]
    lathe('Tyre_' + n, [(r, h * s) for r, h in t + t[:1]], (x, y, z), BLACK, caps=False)
    lathe('Rim_' + n, [(r, h * s) for r, h in ((.30, -.14), (.30, .16), (.27, .165), (.25, .09), (.17, .07), (.16, .13), (.09, .15), (.02, .15))], (x, y, z), GREEN)


F = T['axles'][0]
for i, y in enumerate(T['axles']):
    for s, n in ((-1, 'L'), (1, 'R')):
        wheel(f'{n}{i + 1}', s * TX, y, WR, s)
        lathe(f'Spring_{n}{i + 1}', [(.07, -.2), (.07, .2)], (s * .62, y, .98), DARK, 16, 'z')
    lathe(f'Axle_{i + 1}', [(.075, -.9), (.075, .9)], (0, y, WR), DARK, 20); lathe(f'Diff_{i + 1}', [(.05, -.2), (.19, -.1), (.19, .1), (.05, .2)], (0, y, WR + .02), DARK, 24)
# ---- frame and drive
for s in (-1, 1): box(f'Frame_{s}', (s * .36, s * .46), (T['bed'][1] + .35, T['front'] - .2), (.98, 1.24), DARK)
for y in (-3.9, -2.9, -1.6, -.4, .7): box(f'Cross_{y}', (-.4, .4), (y - .05, y + .05), (1.02, 1.2), DARK)
box('Engine', (-.42, .42), (1.0, 2.2), (.80, 1.54), DARK); box('Gearbox', (-.22, .22), (-.35, .9), (.72, 1.0), DARK)
tube('Shaft', [(0, -2.1, .66), (0, -.3, .85), (0, 2.1, .66)], .045, DARK)
# ---- cab: side outline cut with the front outline
F0 = T['front']; CF = F0 - .04; CB = F0 - 2.71
side = [(CF, 1.10), (F + .80, 1.10), (F + .44, 1.55), (F - .48, 1.55), (F - .75, .92), (CB, .92), (CB, 2.95), (CF, 2.95)]
sx = lambda z: 1.245 - .095 * (z - 1.86) / .73      # side of the cab above the belt
half = [(1.245, .85), (1.245, 1.86), (1.15, 2.59), (1.07, 2.70), (.65, 2.80)]
section = lambda d: [(x - d, z if z < 2.5 else z - d) for x, z in half] + [(d - x, z if z < 2.5 else z - d) for x, z in reversed(half)]
cab = prism('Cab', side, 'x', -1.4, 1.4); cut(cab, prism('t', section(0), 'y', CB - .1, CF + .1), 'INTERSECT')
cut(cab, box('t', (-.78, .78), (CB - .1, F + .42), (.5, 1.54), bevel=0), 'DIFFERENCE')      # engine tunnel
cut(cab, box('t', (.74, 1.5), (CB - .1, F + .05), (1.64, 3.2), bevel=0), 'DIFFERENCE')        # place of the spare wheel, right
FLOOR, STEP, WALL, BACK = 1.36, 1.60, .05, F + .12      # footwell, floor above the wheels, thickness of the walls, rear wall of the room. Fits the crew pose of the Ural
room = prism('t', [(BACK, STEP), (F + .50, STEP), (F + .50, FLOOR), (CF - WALL, FLOOR), (CF - WALL, 3), (BACK, 3)], 'x', -1.4, 1.4)
cut(room, prism('t2', section(WALL), 'y', CB, CF + .1), 'INTERSECT'); cut(cab, room, 'DIFFERENCE')
WY, WZ = (F + .38, CF - .16), (1.97, 2.52)      # side windows
SCREEN = [(.07, 1.95), (1.09, 1.95), (1.05, 2.50), (.88, 2.68), (.07, 2.68)]
for s in (-1, 1):
    cut(cab, prism('t', [(s * x, z) for x, z in SCREEN], 'y', CF - .2, CF + .1), 'DIFFERENCE'); cut(cab, box('t', (s * .95, s * 1.5), WY, WZ, bevel=0), 'DIFFERENCE')
DY, DZ = (F + .27, CF - .04), (1.12, 2.62)
for s, n in ((-1, 'L'), (1, 'R')):
    d = cab.copy(); d.data = cab.data.copy(); d.name = 'Door_' + n; col.objects.link(d); g = .004
    cut(d, box('t', (s * 1.0, s * 1.5), (DY[0] + g, DY[1] - g), (DZ[0] + g, DZ[1] - g), bevel=0), 'INTERSECT'); cut(cab, box('t', (s * 1.0, s * 1.5), DY, DZ, bevel=0), 'DIFFERENCE')
q = cab.modifiers.new('Bevel', 'BEVEL'); q.width = .012; q.segments = 2; q.limit_method = 'ANGLE'
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'
    box('Wheel_House_' + n, (s * .70, s * .72), (CB + .05, CF - .1), (1.0, 1.56), DARK, 0)
    mesh('Windscreen_' + n, [(s * x, CF - .02, z) for x, z in SCREEN], [tuple(range(5))], GLASS)
    mesh('Door_Glass_' + n, [(s * (sx(z) - .02), y, z) for y, z in ((WY[0], WZ[0]), (WY[1], WZ[0]), (WY[1], WZ[1]), (WY[0], WZ[1]))], [(0, 1, 2, 3)], GLASS)
    box('Door_Handle_' + n, (s * 1.245, s * 1.27), (F + .33, F + .47), (1.76, 1.80), BLACK, .005)
    tube('Mirror_Arm_' + n, [(s * 1.16, CF, 2.52), (s * 1.42, CF + .06, 2.55), (s * 1.42, CF + .06, 2.02), (s * 1.2, CF, 1.98)], .012, BLACK)
    box('Mirror_' + n, (s * 1.36, s * 1.48), (CF + .03, CF + .09), (2.1, 2.46), BLACK, .02)
    tube('Cab_Step_' + n, [(s * 1.15, CF - .1, 1.08), (s * 1.22, CF - .1, .68), (s * 1.22, CF - .5, .68), (s * 1.15, CF - .5, 1.08)], .014)
    lathe('Headlight_' + n, [(.085, -.05), (.085, .02), (.02, .035)], (s * .81, F0 - .12, .98), LAMP, 24, 'y')
    box('Indicator_' + n, (s * 1.22, s * 1.27), (CF - .10, CF - .02), (1.40, 1.48), ORANGE); tube('Wiper_' + n, [(s * .55, CF + .02, 1.93), (s * .12, CF + .02, 2.22)], .012, BLACK)
box('Bumper', (-1.25, 1.25), (F0 - .22, F0), (1.07, 1.29), GREEN, .02); box('Plate_Front', (-.27, .27), (F0, F0 + .006), (1.12, 1.24), WHITE, 0)
box('Tow_Bracket', (-.3, .3), (F0 - .2, F0 - .06), (.86, 1.07), DARK)
lathe('Roof_Ring', [(.42, -.02), (.42, .05), (.36, .05), (.36, -.02)], (0, F + .75, 2.83), GREEN, 40, 'z'); lathe('Roof_Hatch', [(.35, -.02), (.35, .02), (.1, .04)], (0, F + .75, 2.82), DARK, 40, 'z')
# ---- interior: placeholder until there are pictures; positions estimated from refs/ulrich/open_31
SX = -.62; SY = F + .45; SZ = 1.67      # driver's seat
for n, x, w in (('Driver', SX, .50), ('Bench', .50, 1.10)):
    box('Seat_' + n, (x - w / 2, x + w / 2), (SY - .24, SY + .24), (STEP, SZ), BLACK, .03); box('Seat_Back_' + n, (x - w / 2, x + w / 2), (SY - .32, SY - .22), (SZ - .02, 2.34), BLACK, .03)
    box('Seat_Base_' + n, (x - w / 2 + .05, x + w / 2 - .05), (F + .50, SY + .18), (FLOOR, STEP), DARK)
box('Dash', (-1.13, 1.13), (CF - .27, CF - .05), (1.56, 1.93), DARK, .03)
SW = Vector((SX + .02, SY + .42, SZ + .47)); TILT = math.radians(28)
bpy.ops.mesh.primitive_torus_add(major_radius=.235, minor_radius=.014, major_segments=36, minor_segments=8); o = bpy.context.active_object; o.name = 'Steering_Rim'; o.data.materials.append(BLACK)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o); spokes = [o] + [box(f'Steering_Spoke_{i}', (-.012, .012), (0, .23), (-.008, .008), BLACK, 0) for i in range(3)]
for i, q in enumerate(spokes): q.matrix_world = Matrix.Translation(SW) @ Matrix.Rotation(TILT, 4, 'X') @ Matrix.Rotation(math.radians(120 * max(i - 1, 0)), 4, 'Z')
tube('Column', [SW, (SX, F + 1.22, 1.55), (SX, F + 1.26, FLOOR)], .03, BLACK)
# ---- points and pivots for the export
def point(name, p):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .1; e.location = p; col.objects.link(e)


for n, p in {'P_driver_idle': (SX, SY, SZ), 'P_passenger_m_idle': (.24, SY, SZ), 'P_passenger_r_idle': (.78, SY, SZ), 'P_getin_l': (-1.75, F + .85, 0), 'P_getin_r': (1.75, F + .85, 0), 'P_door_l': (-1.22, DY[1], 1.8), 'P_door_r': (1.22, DY[1], 1.8),
             'P_steering': SW, 'P_fuel': (1.25, F - .6, 1.5), 'P_exhaust': (-.95, -.86, .80), 'P_com': (0, .34, 1.10)}.items(): point(n, p)
# ---- right side behind the door: spare wheel with ladder, tank; left: silencer
wheel('Spare', .99, F - .61, 2.27, 1)
tube('Ladder', [(1.21, F - .36, 1.66), (1.21, F - .36, 2.78), (1.21, F - .86, 2.78), (1.21, F - .86, 1.66)], .02)
for z in (1.9, 2.15, 2.42): tube(f'Rung_{z}', [(1.21, F - .36, z), (1.21, F - .86, z)], .015)
BF, BR = T['bed']
for s in (-1, 1): box(f'Storage_{s}', (s * .62, s * 1.19), (-.86, .14), (.98, 1.42), GREEN, .015)
lathe('Silencer', [(.02, -.46), (.13, -.44), (.13, .44), (.02, .46)], (-.95, -.34, .80), DARK, 24, 'y')
# ---- bed
box('Bed_Floor', (-1.22, 1.22), (BR + .03, BF - .03), (1.50, 1.58), GREEN); box('Board_Front', (-1.25, 1.25), (BF - .05, BF), (1.42, 2.53), GREEN); box('Board_Rear', (-1.19, 1.19), (BR, BR + .04), (1.50, 2.32), GREEN)
L = (BF - .06 - BR - .06) / T['panels']
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; box('Bed_Beam_' + n, (s * 1.17, s * 1.25), (BR, BF), (1.42, 1.50), GREEN)
    for i in range(T['panels']):
        a = BF - .06 - i * L; b = a - L
        box(f'Board_{n}{i}', (s * 1.20, s * 1.235), (b + .05, a - .03), (1.50, 2.32), GREEN)
        for z in (1.62, 1.90, 2.16): box(f'Rib_{n}{i}{z}', (s * 1.23, s * 1.25), (b + .06, a - .04), (z - .045, z + .045), GREEN, .012)
        tube(f'Rail_{n}{i}', [(s * 1.2, a - .1, 2.3), (s * 1.2, a - .1, 2.49), (s * 1.2, b + .12, 2.49), (s * 1.2, b + .12, 2.3)], .016)
        box(f'Post_{n}{i}', (s * 1.18, s * 1.25), (b - .04, b + .04), (1.42, 2.36), GREEN)
    box('Mudflap_' + n, (s * .82, s * 1.2), (T['axles'][-1] - .80, T['axles'][-1] - .78), (.62, 1.4), BLACK, 0)
    # lamp bar from open_41: indicator outside, tail and brake light inside, reflector below
    box('Rear_Turn_' + n, (s * 1.05, s * 1.17), (BR + .02, BR + .12), (1.32, 1.40), ORANGE); box('Rear_Light_' + n, (s * .84, s * 1.045), (BR + .02, BR + .12), (1.32, 1.40), RED); box('Light_Bracket_' + n, (s * .86, s * 1.12), (BR + .06, BR + .09), (1.38, 1.51), DARK, 0)
    lathe('Reflector_' + n, [(.045, -.01), (.045, .01), (.01, .012)], (s * 1.12, BR + .07, 1.265), RED, 20, 'y')
# ---- tailgate from open_02, open_33, open_34: hangs down 180 degrees when open, steps on the inside fold out
point('P_tailgate', (0, BR, 1.47))
for n, x, z in (('Side_L', (-1.19, -1.14), (1.50, 2.32)), ('Side_R', (1.14, 1.19), (1.50, 2.32)), ('Bottom', (-1.14, 1.14), (1.50, 1.54)), ('Top', (-1.14, 1.14), (2.28, 2.32)), ('Mid', (-1.14, 1.14), (1.90, 1.93)), ('Swage', (-1.14, 1.14), (2.08, 2.13)), ('Rib_L', (-.45, -.39), (1.54, 1.90)), ('Rib_R', (.39, .45), (1.54, 1.90))):
    box('Gate_' + n, x, (BR - .015, BR + .002), z, GREEN, .004)
tube('Gate_Bar', [(-.88, BR + .02, 2.46), (.88, BR + .02, 2.46)], .013)
for x in (-.85, 0, .85): lathe(f'Gate_Hinge_{x}', [(.02, -.07), (.02, .07)], (x, BR, 1.47), DARK, 12)
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; X = s * .65; HZ, HY = 2.13, BR + .06
    tube('Gate_Hoop_' + n, [(s * 1.12, BR + .02, 2.30), (s * 1.12, BR + .02, 2.46), (s * 1.09, BR + .02, 2.49), (s * .91, BR + .02, 2.49), (s * .88, BR + .02, 2.46), (s * .88, BR + .02, 2.30)], .016)
    box('Gate_Reflector_' + n, (s * .93, s * 1.13), (BR + .038, BR + .043), (2.11, 2.15), RED, 0); box('Gate_Latch_' + n, (s * 1.02, s * 1.16), (BR - .035, BR - .015), (1.64, 1.68), DARK, .006)
    for e in (-1, 1): box(f'Gate_Bracket_{n}{e}', (X + e * .205, X + e * .215), (BR + .04, BR + .085), (1.92, 2.17), DARK, 0)
    point('P_step_' + n.lower(), (X, HY, HZ))
    for i in range(11): box(f'Step_{n}_Bar_{i}', (X - .195 + i * .038, X - .185 + i * .038), (HY - .01, HY + .01), (HZ - .19, HZ - .01), DARK, 0)
    for i, z in enumerate((HZ - .20, HZ - .01)): box(f'Step_{n}_Edge_{i}', (X - .2, X + .2), (HY - .012, HY + .012), (z, z + .012), DARK, 0)
box('Plate_Rear', (-1.10, -.80), (T['axles'][-1] - .82, T['axles'][-1] - .81), (.98, 1.16), WHITE, 0)
lathe('Tow_Coupling', [(.05, -.16), (.09, -.1), (.09, .1), (.05, .16)], (0, BR + .45, 1.08), DARK, 20, 'y')
# ---- benches for troops: own part, dimensions are estimates (no photo shows them)
SEATS, PITCH, BENCH = 7, .68, 2.03
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; y1 = BF - .12; y0 = y1 - SEATS * PITCH
    for i in range(3): box(f'Bench_Slat_{n}{i}', (s * (.76 + i * .14), s * (.88 + i * .14)), (y0, y1), (BENCH - .03, BENCH), GREEN, .006)
    for i in range(5):
        y = y0 + .15 + i * (y1 - y0 - .3) / 4; box(f'Bench_Leg_{n}{i}', (s * .79, s * .82), (y - .02, y + .02), (1.58, BENCH - .03), DARK, 0); box(f'Bench_Arm_{n}{i}', (s * .79, s * 1.19), (y - .02, y + .02), (BENCH - .06, BENCH - .03), DARK, 0)
    for i in range(SEATS): point(f'S_{n}{i + 1}', (s * .95, y1 - (i + .5) * PITCH, BENCH))
point('S_rear', (0, BR, 1.5))
# ---- canvas on bows
if not OPEN:
    arc = [(1.235, 2.10), (1.235, 2.72)] + [(1.235 * math.cos(a), 2.72 + .75 * math.sin(a) ** .85) for a in (math.radians(d) for d in range(12, 90, 13))]
    around = lambda d: [(x - d, z - (d if z > 2.8 else 0)) for x, z in arc] + [(0, 3.47 - d)] + [(d - x, z - (d if z > 2.8 else 0)) for x, z in reversed(arc)]
    cover = prism('Canvas', around(0), 'y', BR - .01, BF + .01, CANVAS); inner = around(.02); inner[0] = (inner[0][0], 1.9); inner[-1] = (inner[-1][0], 1.9)
    cut(cover, prism('t', inner, 'y', BR - .1, BF - .02), 'DIFFERENCE')      # open at the rear, as in canvas_43
    for i in range(5): tube(f'Canvas_Bow_{i}', [(x, BR + .06 + i * (BF - BR - .14) / 4, z) for x, z in around(.045)], .018, DARK)

# ---- report ----
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()


def size(names):
    P = [o.matrix_world @ v.co for o in col.objects if o.type != 'EMPTY' and o.name.startswith(names) for v in o.evaluated_get(dg).to_mesh().vertices]
    return [round(max(p[i] for p in P) - min(p[i] for p in P), 2) for i in range(3)], round(max(p.z for p in P), 2)


print('SIZE length', size(('Bumper', 'Board_Rear'))[0][1], 'width', size(('Bumper',))[0][0], 'cab top', size(('Cab', 'Roof'))[1], 'canvas top', size(('Canvas',))[1] if not OPEN else '-', 'bed inside', round(BF - BR - .09, 2), 'x', 2.4)
print('TRIS', sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons) for o in col.objects if o.type != 'EMPTY'))
if not OPEN: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'kat1_5t.blend'))
# ---- pictures ----
g = bpy.data.objects.new('Ground', bpy.data.meshes.new('g')); g.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g.data.materials.append(mat('Ground', (.32, .31, .29))); sc.collection.objects.link(g)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.55, .62, .7, 1)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2; sun.data.angle = .05; sun.rotation_euler = (.75, .25, .6); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1000, 560; os.makedirs(os.path.join(HERE, 'renders'), exist_ok=True)
for n, p, t, lens in (('front', (-6.5, 9.5, 2.2), (0, .1, 1.45), 45), ('rear', (6.5, -10, 2.6), (0, -.2, 1.5), 45), ('right', (17, -.3, 1.6), (0, -.35, 1.6), 62), ('left', (-17, -.3, 1.6), (0, -.35, 1.6), 62)):
    cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', n + ('_open' if OPEN else '') + '.png'); bpy.ops.render.render(write_still=True)
cam.location = (-1.6, 4.9, 2.7); cam.data.lens = 30; cam.rotation_euler = (Vector((-.2, 2.9, 1.8)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(HERE, 'renders', 'cab.png')
for o in col.objects:
    if o.name.startswith(('Windscreen', 'Wiper', 'Mirror', 'Door')): o.hide_render = True
bpy.ops.render.render(write_still=True)
