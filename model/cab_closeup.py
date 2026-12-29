"""Close-up parts of the cab, only for the nearest detail level (issue 16). Run by build_kat1.py with its variables, after outside_details.py.
Every part here carries 'fine'; the part it takes the place of carries 'coarse' and stays in the farther levels, which stay as light as before. Places and sizes are those of the coarse parts.
Checked against the full-size photos refs/commons front_left and front_right; what they do not show is listed in PLAN.md under Estimates."""
DRIVE = re.compile(r'(Frame|Cross|Engine|Gearbox|Transfer|Shaft|Axle|Diff|Track_Rod|Drum|Spring|Arm_|Damper|Wheel_House|Tyre|Tread|Rim|Hub|Spare_\d|Winch|Battery_Step|Tank_|Mark_|Seam_|In_|Door_In_|Steering_|Needle_|Windscreen|Door_Glass|Mirror_Glass|Kerb_Mirror_Glass)')
OLD = {o.name: o for o in col.objects if o.type != 'EMPTY'}


def near(o): return min((o.matrix_world @ Vector(c)).y for c in o.bound_box) > .90
def new_name(n): m = re.match(r'(.+)_([LR])$', n); return f'{m[1]}_Fine_{m[2]}' if m else n + '_Fine'      # the side stays at the end: it decides the bone
def fine(o, *old):
    o['fine'] = 1; o['size'] = 9
    for n in old: OLD[n]['coarse'] = 1
    return o


def smooth(o, angle=35):
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angle)); return o


def join(name, parts, m, *old):
    """(corners, faces) of many pieces in one mesh"""
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o)      # not mesh(): it would weld pieces that touch
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return fine(smooth(o), *old)


def turned(prof, c, d, n=16):
    """turned piece about the direction d; prof: (radius, height)"""
    q = Vector(d).to_track_quat('Z', 'Y'); k = len(prof); v = [Vector(c) + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h)) for i in range(n) for r, h in prof]
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]


def swept(pts, prof, out, closed=True):
    """profile along a line that lies in a plane; prof: (across, outwards)"""
    P = [Vector(p) for p in pts]; P = [p for i, p in enumerate(P) if (p - P[i - 1]).length > 1e-5]; n, k = len(P), len(prof); v = []; out = Vector(out).normalized()
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); w = (b - a).normalized().cross(out).normalized(); v += [p + w * x + out * h for x, h in prof]
    f = [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n if closed else n - 1) for j in range(k)]
    return v, f + ([] if closed else [tuple(range(k)), tuple(range((n - 1) * k, n * k))])


def bead(pts, r=.004, closed=False, pitch=.006):
    """weld: a round bead whose thickness goes up and down like laid drops"""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else []); q = []
    for a, b in zip(P, P[1:]): m = max(1, round((b - a).length / pitch)); q += [a.lerp(b, i / m) for i in range(m)]
    q += [] if closed else [P[-1]]; n = len(q); v, f = [], []
    for i, p in enumerate(q):
        t = (q[(i + 1) % n] - q[i - 1] if closed else q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized(); k = t.to_track_quat('Z', 'Y'); e = r * (1 if i % 2 else .72); v += [p + k @ Vector((e * math.cos(j * math.pi / 3), e * math.sin(j * math.pi / 3), 0)) for j in range(6)]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) % n * 6 + (j + 1) % 6, (i + 1) % n * 6 + j) for i in range(n if closed else n - 1) for j in range(6)]; return v, f + ([] if closed else [tuple(range(6)), tuple(range((n - 1) * 6, n * 6))])


circle = lambda c, r, n=20: [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2]) for i in range(n)]
# ---- bolts: hexagon with chamfer on a washer; the flat round ones become press studs with a dished top
def refine_studs(o):
    par = list(range(len(o.data.vertices)))
    def find(a):
        while par[a] != a: a = par[a]
        return a
    for e in o.data.edges: a, b = (find(i) for i in e.vertices); par[max(a, b)] = min(a, b)
    G = {}
    for v in o.data.vertices: G.setdefault(find(v.index), []).append(v.co.copy())
    parts = []
    for p in G.values():
        n = len(p) // 2; c, t = sum(p[:n], Vector()) / n, sum(p[n:], Vector()) / n; d = (t - c).normalized(); h = (t - c).length; r = (p[0] - c).length
        if o.name.startswith('Door_Hinge_Bolts'): parts.append(turned([(r, 0), (r, h * .7), (r * .8, h), (r * .3, h)], c, d, 12))      # small and painted with the door
        elif n == 6: parts += [turned([(r * 1.45, 0), (r * 1.45, h * .16), (r * 1.36, h * .24), (r * .6, h * .24)], c, d, 18), turned([(r, h * .2), (r, h * .86), (r * .86, h * 1.05), (r * .5, h * 1.05)], c, d, 6)]
        else: parts.append(turned([(r, 0), (r, h * .55), (r * .86, h * .9), (r * .62, h), (r * .48, h * .8), (r * .40, h * .45)], c, d, 18))
    return join(new_name(o.name), parts, GREEN if o.name.startswith('Door_Hinge_Bolts') else o.data.materials[0], o.name)


ROUND = re.compile(r'(Arch_Bolts|Roof_Grille_Bolts|Roof_Lever_Bolts|Door_Hinge_Bolts)')
for n, o in OLD.items():
    if ROUND.match(n): refine_studs(o)
# ---- fittings for the camouflage net: oblong ring pressed into the sheet metal, a staple standing in it
def oblong(c, out, along, a=.0255, b=.0135):
    out, u = Vector(out).normalized(), Vector(along); u = (u - out * u.dot(out)).normalized(); w = out.cross(u); c = Vector(c); v = []; n = 20; prof = [(0, -.002), (0, .0028), (-.0022, .0042), (-.0050, .0036), (-.0058, .0008), (-.0058, -.002)]
    for i in range(n):
        q = 2 * math.pi * (i + .5) / n; k = Vector((math.cos(q), math.sin(q))); m = Vector(((a - b) * (1 if k.x > 0 else -1), 0))
        v += [c + u * (m.x + k.x * (b + d)) + w * (k.y * (b + d)) + out * h for d, h in prof]
    k = len(prof); ring = v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + [tuple(i * k + k - 1 for i in range(n))]
    P = [c + u * x + out * h for x, h in ((-.0145, -.004), (-.0145, .010), (-.011, .0145), (.011, .0145), (.0145, .010), (.0145, -.004))]; return [ring, swept(P, [(.0026 * math.cos(q * math.pi / 3), .0026 * math.sin(q * math.pi / 3)) for q in range(6)], w, False)]


def on_front(x, z):
    """point and normal of the sheet metal of the cab at this place: it bulges under the windscreen"""
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for m, o in OLD.items():      # the panel under the windscreen is not always the shell of the cab
        if o.type != 'MESH' or not near(o) or not re.match(r'(Cab|Front|Cowl|Nose|Panel|Screen_Frame)', m) or m.startswith(('Cab_Eyelets', 'Cab_Hinge')): continue
        q = o.matrix_world.inverted(); hit, p, d, _ = o.evaluated_get(dg).ray_cast(q @ Vector((x, CF + 1, z)), q.to_3x3() @ Vector((0, -1, 0)))
        if hit and (best is None or (o.matrix_world @ p).y > best[0].y): best = o.matrix_world @ p, (o.matrix_world.to_3x3() @ d).normalized(), m
    print('CLOSE-UP fitting', round(x, 2), best[2], round(best[0].y - CF, 4)); return best[:2]


for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; side = lambda y, z, up: oblong((s * (sx(z) - .001), y, z), (s, 0, .13), (0, 0, 1) if up else (0, 1, 0))
    join('Cab_Eyelets_Fine_' + n, [p for x in (.17, .42, .72, .92, 1.10) for p in oblong(*on_front(s * x, 1.895), (1, 0, 0))], DARK, 'Cab_Eyelets_' + n)
    join('Door_Eyelets_Fine_' + n, [p for y, z, up in ((F + .52, 1.90, 0), (CF - .27, 1.90, 0), (F + .52, 2.57, 0), (CF - .27, 2.57, 0), (F + .32, 2.06, 1), (F + .32, 2.41, 1), (CF - .105, 2.06, 1), (CF - .105, 2.41, 1)) for p in side(y, z, up)], DARK, 'Door_Eyelets_' + n)
    # feet of the mirror arm: plate with two cheeks and a pin, sleeves on both ends of the tube; round clamp with three screws in the middle
    box_ = lambda x, y, z: ([Vector((s * a, b, c)) for a in x for b in y for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); W = []
    for z, z1 in ((2.51, 2.535), (2.00, 2.00)):
        W += [box_((1.100, 1.158), (CF - .03, CF + .007), (z - .040, z + .040))] + [box_((1.108, 1.160), (CF, CF + .032), (z + h - .003, z + h + .003)) for h in (-.017, .017)] + [turned([(.006, -.026), (.006, .026)], (s * 1.146, CF + .019, z), (0, 0, 1), 12)] + [turned([(.0075, 0), (.0075, .005), (.006, .0065), (.002, .0065)], (s * 1.115, CF + .007, z + h), (0, 1, 0), 6) for h in (-.029, .029)]
        a, b = Vector((s * 1.150, CF + .013, z)), Vector((s * 1.205, CF + .025, z1)); W.append(turned([(.0145, 0), (.0155, .002), (.0155, (b - a).length - .004), (.0125, (b - a).length)], a, b - a, 16))
    o = join('Mirror_Feet_Fine_' + n, W, DARK, 'Mirror_Feet_' + n); m = o.modifiers.new('Bevel', 'BEVEL'); m.width = .0015; m.segments = 2; m.limit_method = 'ANGLE'
    q = OLD['Mirror_Clamp_' + n]; a, b = (q.matrix_world @ Vector(p.co[:3]) for p in (q.data.splines[0].points or q.data.splines[0].bezier_points)[:2]); d = (b - a).normalized(); e = d.orthogonal().normalized()
    join('Mirror_Clamp_Fine_' + n, [turned([(.013, 0), (.014, .008), (.026, .011), (.030, .017), (.030, .024), (.024, .033), (.010, .038)], a, d, 28)] + [turned([(.0045, 0), (.0045, .003), (.0018, .003)], a + d * .031 + Matrix.Rotation(i * 2.0944, 3, d) @ e * .019, d, 6) for i in range(3)], BLACK, 'Mirror_Clamp_' + n)
    join('Indicator_Flange_' + n, [turned([(.044, 0), (.053, 0), (.054, .002), (.054, .007), (.052, .009), (.040, .009)], (s * 1.176, CF + .005, 1.44), (s, 0, 0), 32)] + [turned([(.0055, 0), (.0055, .003), (.0045, .004), (.0015, .004)], (s * 1.185, CF + .005 + .048 * math.cos(q), 1.44 + .048 * math.sin(q)), (s, 0, 0), 6) for q in (0, math.pi / 2, math.pi, -math.pi / 2)], GREEN)
# ---- tubes rounder, bevelled boxes with rounder edges, sharp plates with an edge. The shells of cab and doors stay as they are: the three types share the sheet of their inside
OWN = re.compile(r'(Mirror_Feet|Mirror_Clamp|Cab|Door_[LR]|Headlight|Screen_Seal|Door_Seal|Wiper|Lamp_Cage_[VH])')
SHARP = re.compile(r'(Door_Hinge_[LR]|Cab_Hinges_Front|Roof_Bar_Feet|Roof_Bar_Soles|Roof_Lever$|Roof_Grille_Frame|Roof_Catch|Ladder_Bearings|Tow_Hook)')
for n, o in OLD.items():
    if not near(o) or DRIVE.match(n) or OWN.match(n) and not n.startswith('Cab_Step') or 'coarse' in o or n.startswith(('MG3_', 'Mount_', 'Hatch_', 'Canvas', 'Bench', 'Fuel_')): continue      # models of their own; the plate Fuel_Plate_Front belongs to the tank unit
    bev = [m for m in o.modifiers if m.type == 'BEVEL']
    if o.type == 'CURVE' or bev or SHARP.match(n):
        q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q, n)
        if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .009 else 1
        elif bev: bev = q.modifiers[bev[0].name]; bev.segments = 4
        else: m = q.modifiers.new('Bevel', 'BEVEL'); m.width = .002; m.segments = 2; m.limit_method = 'ANGLE'
        if o.type == 'MESH': smooth(q, 30)
for x, m in (('Roof_Ring', GREEN),): fine(lathe('Roof_Ring_Fine', [(.42, -.02), (.42, .046), (.416, .05), (.364, .05), (.36, .046), (.36, -.06)], (0, RY, 2.83), m, 96, 'z', False), x)
# ---- rubber of windows: lip outside, groove for the locking strip, lip on the glass
LIP = [(-.019, -.010), (-.019, .004), (-.015, .012), (-.008, .0155), (-.003, .014), (-.001, .008), (.002, .008), (.004, .014), (.010, .0155), (.016, .011), (.0185, .002), (.0185, -.010)]
WINDOW_Y, WINDOW_Z = (F + .38, CF - .16), (1.97, 2.52)      # as in build_kat1.py, whose WY and WZ another script has taken
SCREEN2 = fillet([(.055, 1.95), (1.10, 1.95), (1.055, 2.50), (.88, 2.69), (.055, 2.69)], [.09, .09, .07, .07, .09], 14); WINDOW2 = fillet([(y, z) for y, z in ((WINDOW_Y[0], WINDOW_Z[0]), (WINDOW_Y[1], WINDOW_Z[0]), (WINDOW_Y[1], WINDOW_Z[1]), (WINDOW_Y[0], WINDOW_Z[1]))], .06, 12)
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; lean = (s, 0, .095 / .73)
    join('Screen_Seal_Fine_' + n, [swept([(s * x, CF + .002, z) for x, z in SCREEN2], LIP, (0, 1, 0))], BLACK, 'Screen_Seal_' + n)
    join('Door_Seal_Fine_' + n, [swept([(s * (sx(z) - .004), y, z) for y, z in WINDOW2], [(a * .78, h * .85) for a, h in LIP], lean)], BLACK, 'Door_Seal_' + n)
    # ---- wipers: two arms side by side on their shafts, a yoke between their tips, blade with holder and rubber
    ya, yb, yg = CF + .030, CF + .035, CF - .0195; pivots = [(s * .640, 1.918), (s * .585, 1.918)]; tips = [(s * .240, 2.250), (s * .190, 2.250)]; W = []
    for (x0, z0), (x1, z1) in zip(pivots, tips):
        W.append(turned([(.012, -.028), (.012, -.004), (.010, 0)], (x0, ya, z0), (0, 1, 0), 18)); a, b = Vector((x0, ya, z0)), Vector((x1, yb, z1)); d = (b - a).normalized(); k = a + d * .17
        W.append(swept([a - d * .016, k], [(-.0105, -.007), (-.0105, .004), (-.007, .009), (.007, .009), (.0105, .004), (.0105, -.007)], (0, 1, 0), False)); W.append(swept([k - d * .01, b - d * .03], [(-.0050, -.0025), (-.0050, .0035), (.0050, .0035), (.0050, -.0025)], (0, 1, 0), False)); W.append(swept([b - d * .034, b + d * .010], [(-.0075, -.004), (-.0075, .005), (.0075, .005), (.0075, -.004)], (0, 1, 0), False)); W.append(turned([(.005, .006), (.005, .011), (.003, .012)], a + d * .02, (0, 1, 0), 10))
    W.append(swept([(tips[0][0] + s * .008, yb, 2.25), (tips[1][0] - s * .012, yb, 2.25)], [(-.009, -.009), (-.009, -.003), (.009, -.003), (.009, -.009)], (0, 1, 0), False)); W += [turned([(.007, -.010), (.007, .007), (.004, .009)], (x, yb, z), (0, 1, 0), 12) for x, z in tips]
    b0, b1 = Vector((s * .19, yg, 2.025)), Vector((s * .19, yg, 2.475)); L_ = b1 - b0      # stands upright, held in its middle
    W.append(swept([b0, b1], [(-.0008, 0), (-.0016, .006), (-.0045, .009), (-.0045, .013), (.0045, .013), (.0045, .009), (.0016, .006), (.0008, 0)], (0, 1, 0), False)); W.append(swept([b0 + L_ * .01, b1 - L_ * .01], [(-.0055, .012), (-.0055, .017), (-.003, .019), (.003, .019), (.0055, .017), (.0055, .012)], (0, 1, 0), False))
    for a, b, h in ((.04, .30, .026), (.70, .96, .026), (.17, .83, .036)): W.append(swept([b0 + L_ * a + Vector((0, .016, 0)), b0 + L_ * (a + .05) + Vector((0, h, 0)), b0 + L_ * (b - .05) + Vector((0, h, 0)), b0 + L_ * b + Vector((0, .016, 0))], [(-.004, -.0015), (-.004, .0015), (.004, .0015), (.004, -.0015)], (0, 1, 0), False))
    m_ = b0 + L_ * .5; W.append(turned([(.008, .030), (.008, yb - yg - .004), (.005, yb - yg)], (m_.x, yg, m_.z), (0, 1, 0), 14)); join('Wiper_Fine_' + n, W, BLACK, 'Wiper_' + n, 'Wiper_Arm_' + n, 'Wiper_Blade_' + n)
    # ---- headlamp: pot, reflector, bulb with its shade, fluted lens, ring with screws. The lens lies behind the old one, whose copy is the glow in the game
    c = (s * .81, F0 - .12, .98); fine(lathe('Headlight_Pot_Fine_' + n, [(.03, -.16), (.058, -.150), (.078, -.128), (.092, -.075), (.096, -.04), (.096, .006), (.086, .006), (.086, -.04), (.070, -.118), (.03, -.145), (.03, -.16)], c, BLACK, 56, 'y', False), 'Headlight_Pot_' + n)
    para = [(r, -.070 + .084 * (r / .083) ** 2) for r in (.010, .022, .034, .046, .058, .070, .083)]; fine(lathe('Headlight_Bowl_Fine_' + n, para + [(.085, .014)] + [(r + .002, h - .003) for r, h in reversed(para)] + para[:1], c, bpy.data.materials.get('Chrome') or mat('Chrome', (.5, .5, .5), .3), 56, 'y', False), 'Headlight_' + n)
    fine(lathe('Headlight_Bulb_Fine_' + n, [(.004, -.070), (.010, -.066), (.010, -.040), (.0085, -.034), (.004, -.031), (.001, -.0305)], c, LAMP, 20, 'y')); fine(lathe('Headlight_Shade_Fine_' + n, [(.001, -.018), (.012, -.020), (.0145, -.028), (.013, -.028), (.011, -.0215), (.001, -.0195)], c, bpy.data.materials['Chrome'], 20, 'y'))
    fine(lathe('Headlight_Ring_Fine_' + n, [(.0835, .004), (.0835, .017), (.087, .0205), (.093, .0195), (.0985, .012), (.0985, -.012), (.096, -.014), (.096, .004), (.0835, .004)], c, DARK, 64, 'y', False)); join('Headlight_Screws_Fine_' + n, [turned([(.0045, 0), (.0045, .003), (.003, .0042), (.0008, .0042)], (c[0] + .0925 * math.cos(a), c[1] + .018, c[2] + .0925 * math.sin(a)), (0, 1, 0), 10) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)], DARK)
    q = 26; v, f = [], []; ring_ = 48      # lens: flat dome with upright flutes
    for i in range(1, 11):
        r = .0838 * i / 10
        for j in range(ring_ * 2): a = math.pi * j / ring_; x, z = r * math.cos(a), r * math.sin(a); v.append((c[0] + x, c[1] + .013 + .012 * (1 - (r / .0838) ** 2) + (.0011 * math.cos(x * 2 * math.pi / .0105) if i < 10 else 0), c[2] + z))
    v.append((c[0], c[1] + .0255, c[2])); k = ring_ * 2; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(9) for j in range(k)] + [(len(v) - 1, (j + 1) % k, j) for j in range(k)]; join('Headlight_Lens_Fine_' + n, [(v, f)], GLASS)
    # ---- stone guard: two upright bars and three across, a weld at every crossing
    X_, Z_ = (.745, .870), (1.0, .92, .84); path = lambda pts: [Vector(front_(x, z)) for x, z in pts]
    front_ = lambda x, z: (s * x, F0 - .035 - .14 * ((1.08 - z) / .32) ** 2, z); R_ = [[Vector(front_(x, 1.08 - .32 * i / 14)) for i in range(15)] for x in X_] + [[Vector(front_(.636, z)), Vector(front_(1.0, z))] for z in Z_]
    round_ = lambda P, r, w=10: ([p + (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).to_track_quat('Z', 'Y') @ Vector((r * math.cos(2 * math.pi * j / w), r * math.sin(2 * math.pi * j / w), 0)) for i, p in enumerate(P) for j in range(w)], [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(len(P) - 1) for j in range(w)] + [tuple(range(w)), tuple(range((len(P) - 1) * w, len(P) * w))])
    drop = lambda p, r: turned([(r * .5, -r * .85), (r, -r * .3), (r, r * .3), (r * .5, r * .85)], p, (0, 1, .2), 8)
    join('Lamp_Cage_Bars_Fine_' + n, [round_(P, .005) for P in R_] + [drop(front_(x, z), .0064) for x in X_ for z in Z_], DARK, *[f'Lamp_Cage_V{i}_{n}' for i in range(2)], *[f'Lamp_Cage_H{i}_{n}' for i in range(3)])
    # ---- hinges of the doors: three knuckles on a pin
    K_ = [(.004, -.056), (.0075, -.055), (.0075, -.051), (.0115, -.050), (.0115, -.018), (.0085, -.0172), (.0085, -.0158), (.0115, -.015), (.0115, .015), (.0085, .0158), (.0085, .0172), (.0115, .018), (.0115, .050), (.0075, .051), (.0075, .055), (.004, .056)]
    join('Cab_Hinge_Pins_Fine_' + n, [turned(K_, (s * (sx(z) + .009), CF - .061, z), (0, 0, 1), 20) for z in (1.93, 1.32)], GREEN, 'Cab_Hinge_Pins_' + n)
    # welds of the frames that carry step and roof ring
    join('Cab_Step_Welds_' + n, [bead(circle((s * x, F + y, .946), .013, 14), .0035, True) for x, y in ((1.20, .90), (1.20, 1.14))] + [bead([(s * x, F + .87, .681), (s * x, F + 1.17, .681)], .003) for x in (1.152, 1.248)], DARK)
    lip = [(s * 1.0605, y, 2.7055) for y in (CB + .02 if s < 0 else F + .07, CF - .06)]; join('Roof_Lip_Weld_' + n, [bead(lip, .0035, pitch=.007)], GREEN)
join('Roof_Frame_Welds', [bead(circle((x * .4, RY + y * .4, 2.803), .0155, 16), .004, True) for x in (-1, 1) for y in (-1, 1)] + [bead(circle((x * .4, RY + y * .4, 2.943), .0155, 16), .003, True) for x in (-1, 1) for y in (-1, 1)], GREEN)
# ---- left side: hinges of engine door and battery box: leaves with bolts on a barrel; the catches behind stay blocks with rounded edges
leaf, barrel, bolts, catch = [], [], [], []
cubes = lambda x, y, z: ([Vector((a, b, c)) for a in x for b in y for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
for y, z in ((-.40, 2.40), (-.40, 1.93), (-.80, 1.42), (-.80, 1.08)):
    X = sx(z); Y = F + y; lx = (-X - .007, -X + .012); E_ = [(-.006, -.031), (-.045, -.031), (-.066, -.014), (-.066, .014), (-.045, .031), (-.006, .031)]; leaf += [([Vector((x, Y + a, z + b)) for x in lx for a, b in E_], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]), cubes(lx, (Y + .006, Y + .030), (z - .031, z + .031))]; barrel.append(turned([(a * .95, b * .54) for a, b in K_], (-X - .010, Y, z), (0, 0, 1), 18)); bolts += [turned([(.0065, 0), (.0065, .004), (.0052, .0055), (.002, .0055)], (-X - .007, Y + a, z + b), (-1, 0, 0), 6) for a, b in ((-.030, .018), (-.030, -.018), (-.055, 0))]
for z in (2.36, 1.80, 1.36, 1.05): catch.append(cubes((-sx(z) - .03, -sx(z) + .02), (F - 1.29, F - 1.17), (z - .012, z + .012)))
o = join('Cab_Hinge_Leaves_Fine', leaf + catch, DARK, 'Cab_Hinges_L'); m = o.modifiers.new('Bevel', 'BEVEL'); m.width = .003; m.segments = 3; m.limit_method = 'ANGLE'; join('Cab_Hinge_Barrels_Fine', barrel + bolts, DARK)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
print('CLOSE-UP new', sum(count(o) for o in col.objects if 'fine' in o), 'in place of', sum(count(o) for o in col.objects if 'coarse' in o))
