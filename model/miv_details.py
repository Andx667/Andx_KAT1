"""What the photos of the mine laying trailer show from close by and the coarse parts leave out, only for the nearest detail level (issue 16). Run by miv_closeup.py at its end, with a copy of its variables.
After refs "024 Fahrzeugprofil Minenverlegesystem MiV 85", numbers in square brackets. Places follow the coarse parts of miv.py, sizes are read against parts beside them, about 1 cm off.
The first letters of a name decide the bone, as in miv.py. Estimates: PLAN.md"""
ADDED = set(); Y_ = V((0, 1, 0)); X_ = V((1, 0, 0))


def sweep(pts, rad, n=10):
    """round piece along a line; rad: radius, or one for each point"""
    P = [V(p) for p in pts]; R_ = rad if isinstance(rad, list) else [rad] * len(P); v = []; side = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        side = (side - t * side.dot(t)).normalized() if side else t.orthogonal().normalized(); w = t.cross(side)      # carried along, or the tube would twist
        v += [p + (side * math.cos(2 * math.pi * j / n) + w * math.sin(2 * math.pi * j / n)) * R_[i] for j in range(n)]
    k = len(P); return v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n)), tuple(range((k - 1) * n, k * n))]


def even(pts, step):
    """the same line with points at even distances"""
    P = [V(p) for p in pts]; acc = [0.]
    for a, b in zip(P, P[1:]): acc.append(acc[-1] + (b - a).length)
    n = max(2, round(acc[-1] / step)); out = []; i = 0
    for k in range(n + 1):
        d = acc[-1] * k / n
        while i < len(acc) - 2 and acc[i + 1] < d: i += 1
        out.append(P[i].lerp(P[i + 1], min(1, (d - acc[i]) / max(1e-9, acc[i + 1] - acc[i]))))
    return out


def ribbed(pts, r, pitch=.013, n=8):
    """hose in a wound sleeve [604, 692, 886]"""
    P = even(pts, pitch / 2); return sweep(P, [r if i % 2 else r * .84 for i in range(len(P))], n)


def cuboid(c, size, x=(1, 0, 0), y=(0, 1, 0)):
    """box by centre and size along the directions x, y"""
    x, y = V(x).normalized(), V(y).normalized(); z = x.cross(y); c = V(c); return [c + x * (a * size[0]) + y * (b * size[1]) + z * (d * size[2]) for a in (-.5, .5) for b in (-.5, .5) for d in (-.5, .5)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def add(name, parts, m=GREEN, *old, bevel=0):
    """new part; old: coarse parts it stands for, whose close-up copies from miv_closeup.py go"""
    for n in old: bpy.data.objects.remove(bpy.data.objects[new_name(n)])
    o = put(name + '_Fine', parts, m, *old)
    if bevel: edges(o, bevel, 1)
    ADDED.add(o.name); return o


nut = lambda c, d, r, h: turned([(r, 0), (r, h * .85), (r * .85, h)], c, d, 6)
gland = lambda c, d, r: [nut(c, d, r * 1.7, r * 1.1), turned([(r * 1.45, r * 1.1), (r * 1.45, r * 2.1), (r * 1.05, r * 2.6)], c, d, 14)]      # cable gland: nut and cap
socket = lambda c, d, r, h: [turned([(r, 0), (r, h), (r * .62, h), (r * .55, h * .45)], c, d, 14)]      # head of a bolt with a hexagon socket


def toggle(name, c, out, down, m=GREEN, s=1.):
    """latch with a bow over a hook and a triangular ring to pull it [604, 660, 724]"""
    out, down, c = V(out).normalized(), V(down).normalized(), V(c); w = out.cross(down); q = lambda a, b, h: c + w * (a * s) + down * (b * s) + out * (h * s)
    add(name, [cuboid(q(0, -.030, .003), (.040 * s, .026 * s, .006 * s), w, down), cuboid(q(0, .034, .003), (.030 * s, .030 * s, .006 * s), w, down), cuboid(q(0, .032, .011), (.018 * s, .044 * s, .012 * s), w, down)] + [sweep([q(a, -.026, .010), q(a, .030, .017)], .0025 * s, 6) for a in (-.013, .013)]
        + [sweep([q(-.016, -.026, .010), q(.016, -.026, .010)], .003 * s, 6), sweep([q(0, .050, .010), q(-.016, .080, .008), q(.016, .080, .008), q(0, .050, .010)], .003 * s, 6)] + [p for a in (-.014, .014) for p in hexbolt(q(a, -.034, .006), out, .0035 * s, .003 * s)], m)


# ---- wound sleeves of the hydraulic hoses between valve box, chute and tank, with their steel fittings [692, 886]
line = lambda n: [V(p.co[:3]) for p in PARTS[n].data.splines[0].points]
H, F = [], []
for i in range(4):
    p = line(f'Hose_{i}'); H.append(ribbed(p, .0185)); d = (p[1] - p[0]).normalized(); F += [nut(p[0] - d * .035, d, .019, .018), turned([(.0155, .018), (.0155, .052), (.021, .053), (.021, .066)], p[0] - d * .035, d, 12)]; d = (p[-2] - p[-1]).normalized(); F += [nut(p[-1] - d * .02, d, .019, .018), turned([(.0155, .018), (.0155, .040)], p[-1] - d * .02, d, 12)]
for k in (0, 1):      # two more run in front around the box between the posts and meet on white couplings [604, 606]
    z = 1.105 + .034 * k; p = bend([(-.235, 1.20, z + .05), (-.225, 1.455, z), (.225, 1.455, z), (.235, 1.20, z + .05)], .10, 6); H.append(ribbed(p, .0155)); F += [nut((-.035 + .05 * k, 1.455, z), X_, .020, .022), turned([(.016, -.022), (.016, .044)], (-.035 + .05 * k, 1.455, z), X_, 12)]
add('Hoses', H, BLACK, *[f'Hose_{i}' for i in range(4)]); add('Hoses_Fittings', F, CHROME)
p = line('Hose_Blue'); F = []
for a, b in ((p[0], p[1]), (p[-1], p[-2])): d = (b - a).normalized(); F += [turned([(.030, 0), (.030, .045), (.027, .048)], a, d, 16), nut(a - d * .022, d, .032, .022)]
add('Hose_Blue_Ends', F, CHROME)
add('Hose_Return', [sweep(even(bend([(-.44, -.02, 1.22), (-.40, .16, 1.42), (-.38, .52, 1.40), (-.32, .90, 1.18), (-.315, 1.050, 1.115)], .12, 6), .03), .015)], BLACK); add('Hose_Return_End', [turned([(.022, -.045), (.022, .012)], (-.315, 1.050, 1.115), (0, 1, -.35), 6)], CHROME)      # the black one beside it [636, 652]
# ---- cylinders of the plough: glands, forks, nipples and hoses [740, 772]
P1, P2, P3 = [], [], []
for x, z0, z1 in ((-.44, .96, .92), (.42, .88, .84)):
    a, b = V((x, .90, z0)), V((x, .30, z1)); d = (b - a).normalized(); P1 += [turned([(.052, 0), (.052, .035), (.046, .038)], a, d, 24), turned([(.052, -.045), (.052, 0), (.040, .006)], b, d, 24), turned([(.024, -.018), (.024, .018)], a - d * .03, X_, 16)]
    for t in (.06, .50): P2 += [nut(a + d * t + V((0, 0, .043)), (0, 0, 1), .012, .014), turned([(.009, .014), (.009, .034)], a + d * t + V((0, 0, .043)), (0, 0, 1), 10)]
    for t in (.06, .50): c = a + d * t + V((0, 0, .077)); P3.append(ribbed(bend([c, c + V((0, .05, .035)), c + V((-.05 if x > 0 else .05, .16, .02)), c + V((-.16 if x > 0 else .16, .26, -.02))], .05, 5), .011, .009, 8))
    c = V((x, -.02, z1 - .04)); P1 += [cuboid(c + V((s * .020, -.02, 0)), (.010, .08, .05)) for s in (-1, 1)]; P2.append(turned([(.013, -.034), (.013, .034)], c + V((0, -.03, 0)), X_, 12))
add('Frame_Cylinder_Ends', P1); add('Frame_Cylinder_Nipples', P2, CHROME); add('Frame_Cylinder_Hoses', P3, BLACK)
# ---- box between the posts and socket box in front of it [604, 606]
add('Cabin_Box_Bolts', [q for x in (-.15, .15) for y in (1.19, 1.41) for q in hexbolt((x, y, 1.30), (0, 0, 1), .009, .008)], CHROME); toggle('Cabin_Box_Latch', (0, 1.441, 1.215), Y_, (0, 0, -1)); add('Cabin_Box_Lid', [cuboid((0, 1.30, 1.288), (.366, .286, .004))])
add('Cabin_Box_Bow', [sweep(bend([(.05, 1.47, 1.165), (.20, 1.47, 1.165), (.29, 1.50, 1.16), (.29, 1.50, 1.08)], .04), .010)])
add('Socket_Box_Screws', [q for x in (-.24, .24) for y in (1.50, 1.62) for q in socket((x, y, 1.079), (0, 0, 1), .010, .006)], CHROME); add('Socket_Box_Seam', [cuboid((0, 1.56, 1.058), (.526, .166, .004))])
c = V((.05, 1.64, 1.015)); add('Socket_Flange', [([c + V((x, y, z)) for y in (0, .007) for x, z in ((-.056, 0), (-.030, .030), (.030, .030), (.056, 0), (.030, -.030), (-.030, -.030))], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]), turned([(.034, .007), (.034, .022), (.028, .026), (.028, .030), (.005, .031)], c, Y_, 24), cuboid(c + V((0, .034, -.008)), (.016, .008, .070)), cuboid(c + V((0, .026, .030)), (.026, .020, .008))] + [q for s in (-1, 1) for q in hexbolt(c + V((s * .043, .007, 0)), Y_, .007, .005)], GREEN, 'Socket_Cap')
add('Socket_Gland', gland(V((-.11, 1.64, 1.015)), Y_, .018)); add('Socket_Lead', [sweep(bend([(-.11, 1.68, 1.015), (-.11, 1.76, 1.01), (-.10, 1.80, .95), (-.06, 1.92, .945)], .05), .014)], BLACK); add('Socket_Label', [cuboid((.16, 1.6405, 1.015), (.050, .002, .026))], WHITE)
# horn: rim held by six ribs over a flat dome [612]
c = V((-.355, 1.475, 1.02)); add('Horn', [turned([(.072, 0), (.080, .004), (.080, .016), (.072, .020), (.060, .020), (.058, .010), (.046, .010), (.040, .018), (.022, .024), (.004, .025)], c, Y_, 32), turned([(.040, -.045), (.052, -.03), (.052, 0)], c, Y_, 24)] + [cuboid(c + V((math.cos(a) * .052, .019, math.sin(a) * .052)), (.034, .006, .010), (math.cos(a), 0, math.sin(a))) for a in (math.pi * k / 3 for k in range(6))]
    + [q for a in (math.pi * k / 3 + .52 for k in range(6)) for q in hexbolt(c + V((math.cos(a) * .071, .020, math.sin(a) * .071)), Y_, .004, .003)], GREEN, 'Horn'); add('Horn_Bracket', [cuboid(c + V((.0, -.05, -.05)), (.05, .008, .09))])
# ---- posts: bolts of the flanges, weld seams, stiffener on the foot, plate with the warning [604, 748]
B, S = [], []
for s in (-1, 1):
    for x in (.235, .365):
        for y in (1.135, 1.24, 1.345): B += hexbolt((s * x, y, 1.17), (0, 0, 1), .008, .007)
    a, b = (.218, .382), (1.118, 1.362); S += [sweep(even([(s * a[0], b[0], 1.150), (s * a[1], b[0], 1.150), (s * a[1], b[1], 1.150), (s * a[0], b[1], 1.150), (s * a[0], b[0], 1.150)], .03), .004, 6), sweep([(s * .235, 1.14, .925), (s * .235, 1.34, .925), (s * .365, 1.34, .925), (s * .365, 1.14, .925), (s * .235, 1.14, .925)], .005, 6)]
add('Post_Bolts', B, DARK); add('Post_Welds', S); add('Post_Warning', [cuboid((.30, 1.341, 1.085), (.10, .002, .07))], WHITE)
# ---- diesel by Hatz, after the photo from above [636, 644, 652]
add('Engine_Rocker', [([V((x * k, y * k, z)) + V((-.815, 1.13, 0)) for z, k in ((1.500, 1), (1.522, 1), (1.534, .86)) for x, y in ((-.060, -.085), (.060, -.085), (.085, -.040), (.085, .040), (.060, .085), (-.060, .085), (-.085, .040), (-.085, -.040))], [tuple(range(8)), tuple(range(16, 24))] + [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in (0, 1) for i in range(8)]), turned([(.018, 0), (.018, .035), (.012, .040)], (-.80, 1.16, 1.53), (0, 0, 1), 14), sweep([(-.86, 1.07, 1.53), (-.88, 1.04, 1.575), (-.88, 1.00, 1.58)], .008, 8)] + [q for x in (-.055, .055) for q in hexbolt((-.815 + x, 1.13, 1.534), (0, 0, 1), .010, .009)], GREEN)
add('Engine_Pipes', [sweep(even(bend(p, .03), .015), .0045, 8) for p in ([(-.90, 1.10, 1.50), (-.945, 1.08, 1.47), (-.955, 1.08, 1.20), (-.94, 1.10, 1.08)], [(-.83, 1.20, 1.53), (-.90, 1.23, 1.50), (-.945, 1.22, 1.30), (-.94, 1.18, 1.12)], [(-.74, 1.03, 1.44), (-.70, .99, 1.38), (-.70, .98, 1.10)])], GREEN)
add('Engine_Pipe_Nuts', [nut(c, d, .009, .013) for c, d in (((-.90, 1.10, 1.494), (0, 0, 1)), ((-.943, 1.10, 1.075), (-1, 0, 0)), ((-.83, 1.20, 1.525), (0, 0, 1)), ((-.943, 1.18, 1.115), (-1, 0, 0)), ((-.70, .98, 1.10), (0, 0, 1)))], CHROME)
add('Engine_Fuel_Filter', [turned([(.030, 0), (.036, .006), (.036, .070), (.041, .072), (.041, .088), (.020, .092)], (-.965, 1.13, .985), (0, 0, 1), 20)]); add('Engine_Cover_Ribs', [cuboid((-.948, 1.13 + .062 * math.cos(a), 1.14 + .062 * math.sin(a)), (.012, .050, .006), (1, 0, 0), (0, math.cos(a), math.sin(a))) for a in (math.pi * k / 4 for k in range(8))] + [q for a in (math.pi * k / 4 + .39 for k in range(8)) for q in hexbolt((-.946, 1.13 + .080 * math.cos(a), 1.14 + .080 * math.sin(a)), (-1, 0, 0), .005, .004)])
F = []
for y in (.965, 1.295):      # it stands on rubber pucks
    F.append(turned([(.030, 0), (.034, .004), (.034, .022), (.030, .026)], (-.93, y, .975), (0, 0, 1), 20))
add('Engine_Mounts', F, BLACK); add('Engine_Mount_Plates', [cuboid((-.93, y, 1.004), (.085, .075, .006)) for y in (.965, 1.295)] + [q for y in (.965, 1.295) for q in hexbolt((-.93, y, 1.007), (0, 0, 1), .009, .009)] + [cuboid((-.965, y, 1.03), (.006, .07, .05)) for y in (.965, 1.295)])
W_ = even([(-.965, 1.06, 1.02), (-.965, 1.00, 1.13)], .002); u_ = (W_[-1] - W_[0]).normalized(); w_ = u_.cross(X_); add('Engine_Return_Spring', [sweep([p + (X_ * math.cos(i * 1.05) + w_ * math.sin(i * 1.05)) * .006 for i, p in enumerate(W_)], .0015, 5)], CHROME)
# black hose from tank to head with clamps, the fat elbow of the air filter, its clips and label [636]
add('Engine_Breather', [sweep(even(bend([(-.66, .99, 1.565), (-.70, .97, 1.60), (-.76, 1.02, 1.605), (-.80, 1.12, 1.60), (-.80, 1.16, 1.565)], .04), .012), .012)], BLACK); add('Engine_Clamps', [turned([(.0135, 0), (.0150, .001), (.0150, .009), (.0135, .010)], c, d, 16) for c, d in (((-.80, 1.16, 1.572), (0, 0, 1)), ((-.668, .986, 1.570), (-.6, -.3, .55)))] + [turned([(.0405, 0), (.042, .001), (.042, .011), (.0405, .012)], c, d, 24) for c, d in (((-.90, 1.32, 1.475), (0, 0, 1)), ((-.80, 1.18, 1.47), (0, 0, 1)))], CHROME)
add('Engine_Intake', [sweep(even(bend([(-.90, 1.32, 1.46), (-.90, 1.32, 1.55), (-.82, 1.22, 1.55), (-.80, 1.18, 1.45)], .06, 7), .012), .040, 18)], BLACK, 'Engine_Intake')
c = V((-.90, 1.32, 0)); add('Engine_Filter_Rings', [turned([(.069, z), (.074, z + .002), (.074, z + .008), (.069, z + .010)], c, (0, 0, 1), 28) for z in (1.195, 1.215, 1.375, 1.395)], BLACK); add('Engine_Filter_Clips', [cuboid(c + V((math.cos(a) * .0755, math.sin(a) * .0755, 1.415)), (.005, .014, .050), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)) for a in (2 * math.pi * k / 3 + .4 for k in range(3))], CHROME)
c = V((-.55, 1.13, 1.56)); add('Engine_Tank_Cap', [turned([(.036, 0), (.036, .006), (.040, .008), (.040, .030), (.034, .036), (.004, .037)], c, (0, 0, 1), 28)] + [cuboid(c + V((math.cos(a) * .040, math.sin(a) * .040, .019)), (.006, .006, .020), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)) for a in (2 * math.pi * k / 14 for k in range(14))], BLACK, 'Engine_Tank_Cap'); add('Engine_Tank_Seam', [cuboid((-.57, 1.13, 1.46), (.306, .346, .008))], BLACK, bevel=.002)
# lattice around the silencer and the exhaust pipe: flat bars with square openings, a lid with a bolt; the pipe's runs in a square shaft [636, 644, 652]
c = V((-.88, .90, 0)); L_, r = [], .083; ring = lambda z: [c + V((r * math.cos(2 * math.pi * k / 26), r * math.sin(2 * math.pi * k / 26), z)) for k in range(27)]
L_ = [sweep(ring(1.20 + i * .0205), .0028, 4) for i in range(15)] + [sweep([c + V((r * math.cos(a), r * math.sin(a), 1.20)), c + V((r * math.cos(a), r * math.sin(a), 1.487))], .0028, 4) for a in (2 * math.pi * k / 26 for k in range(26))]
for k in range(-3, 4):
    e = k * .0215; h = math.sqrt(r * r - e * e); L_ += [sweep([c + V((e, -h, 1.487)), c + V((e, h, 1.487))], .0028, 4), sweep([c + V((-h, e, 1.487)), c + V((h, e, 1.487))], .0028, 4)]
add('Engine_Muffler_Cage', L_, DARK, 'Engine_Muffler_Cage'); add('Engine_Muffler_Bolts', hexbolt(c + V((0, 0, 1.489)), (0, 0, 1), .010, .010) + [q for a in (.6, 2.7, 4.6) for z in (1.24, 1.44) for q in hexbolt(c + V((r * math.cos(a), r * math.sin(a), z)), (math.cos(a), math.sin(a), 0), .008, .008)], DARK)
X0, X1, Y0, Y1, L_ = -1.005, -.915, .775, .865, []; loop = lambda z: [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z), (X0, Y0, z)]
for i in range(27): L_ += [sweep([a, b], .0026, 4) for a, b in zip(loop(.64 + i * .019), loop(.64 + i * .019)[1:])]
for k in range(5):
    e = k / 4; L_ += [sweep([(x, y, .64), (x, y, .64 + 26 * .019)], .0026, 4) for x, y in ((X0 + (X1 - X0) * e, Y0), (X0 + (X1 - X0) * e, Y1), (X0, Y0 + (Y1 - Y0) * e), (X1, Y0 + (Y1 - Y0) * e))] + [sweep([(X0 + (X1 - X0) * e, Y0, 1.134), (X0 + (X1 - X0) * e, Y1, 1.134)], .0026, 4)] * (0 < k < 4)
add('Engine_Exhaust_Cage', L_, DARK, 'Engine_Exhaust_Cage'); add('Engine_Exhaust_Flange', [turned([(.034, 0), (.034, .010), (.028, .012), (.028, .040), (.034, .042), (.034, .052)], (-.88, .885, 1.155), (0, -.4, -1), 20)], DARK)
add('Engine_Guard_Feet', [cuboid((-.97, y, .979), (.07, .07, .008)) for y in (.96, 1.40)] + [q for y in (.96, 1.40) for d in (-.026, .026) for q in hexbolt((-.97 + d, y + d, .983), (0, 0, 1), .006, .005)])
# ---- hydraulic tank: ribbed cap, breather on its flange, pipe, gauge in a steel channel, lifting eye, brackets [652, 886]
c = V((-.64, -.18, 1.555)); add('Hydraulic_Cap', [turned([(.050, 0), (.050, .012), (.046, .014), (.046, .050), (.040, .058), (.004, .060)], c, (0, 0, 1), 32)] + [cuboid(c + V((math.cos(a) * .046, math.sin(a) * .046, .032)), (.012, .009, .034), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)) for a in (2 * math.pi * k / 16 for k in range(16))], SRED, 'Hydraulic_Cap')
c = V((-.50, -.40, 1.555)); add('Hydraulic_Filter', [turned([(.052, 0), (.052, .012), (.036, .014), (.036, .060), (.050, .062), (.050, .074), (.034, .078), (.034, .096), (.004, .098)], c, (0, 0, 1), 28)] + [q for a in (math.pi * k / 2 + .4 for k in range(4)) for q in hexbolt(c + V((math.cos(a) * .043, math.sin(a) * .043, .074)), (0, 0, 1), .006, .006)] + [sweep(even(bend([c + V((-.02, 0, .045)), c + V((-.12, -.01, .045)), c + V((-.155, -.02, .045)), c + V((-.155, -.13, -.02)), c + V((-.155, -.16, -.30))], .05, 6), .02), .016, 12), nut(c + V((-.034, 0, .045)), (-1, 0, 0), .024, .020)], GREEN, 'Hydraulic_Filter')
add('Hydraulic_Sight', [cuboid((-.391, -.445 + d, 1.25), (.022, .004, .46)) for d in (-.021, .021)] + [cuboid((-.399, -.445, 1.25), (.003, .046, .46))] + [q for z in (1.045, 1.455) for q in hexbolt((-.397, -.445, z), X_, .009, .012)], GREEN, 'Hydraulic_Sight'); add('Hydraulic_Sight_Glass', [sweep([(-.388, -.445, 1.07), (-.388, -.445, 1.43)], .008, 12)], SRED)
add('Hydraulic_Eye', [cuboid((-.57, -.30, 1.572), (.05, .012, .034)), turned([(.016, -.007), (.028, -.007), (.028, .007), (.016, .007)], (-.57, -.30, 1.60), Y_, 20)]); add('Hydraulic_Bracket', [cuboid((-.396, y, 1.02), (.008, .05, .16)) for y in (-.50, -.10)] + [q for y in (-.50, -.10) for z in (.975, 1.065) for q in hexbolt((-.392, y, z), X_, .009, .008)]); add('Hydraulic_Welds', [sweep([(-.40, y, .955), (-.40, y, 1.535)], .0035, 6) for y in (-.52, -.08)] + [sweep([(-.74, y, .955), (-.74, y, 1.535)], .0035, 6) for y in (-.52, -.08)])
# ---- junction box and valve box at the rear: glands, yellow tags, rubber latches, bolts [676, 716, 886]
F, Q = [], []
for z in (1.02, 1.08, 1.14):
    F += gland((-.46, -1.28, z), X_, .015) + gland((-.78, -1.28, z), (-1, 0, 0), .013); Q.append(turned([(.0155, 0), (.0155, .012)], (-.405, -1.28, z), X_, 12))
add('Junction_Glands', F, DARK); add('Junction_Tags', Q, ORANGE); add('Junction_Lid', [cuboid((-.62, -1.327, 1.095), (.326, .004, .256))] + [q for x in (-.755, -.485) for z in (.995, 1.195) for q in socket((x, -1.345, z), (0, -1, 0), .008, .005)], DARK)
L_ = []
for x in (-.80, -.37): L_ += [cuboid((x, -1.226, 1.225), (.030, .016, .130)), cuboid((x, -1.226, 1.145), (.046, .022, .030)), cuboid((x, -1.215, 1.300), (.064, .034, .014)), sweep([(x - .034, -1.222, 1.310), (x + .034, -1.222, 1.310)], .008, 8)]
add('Box_Left_Rubbers', L_, BLACK, bevel=.003); add('Box_Left_Bolts', [q for x in (-.82, -.59, -.36) for q in hexbolt((x, -.845, 1.265), Y_, .008, .006)] + [q for y in (-1.10, -.94) for q in hexbolt((-.297, y, 1.20), X_, .008, .006)] + [cuboid((-.294, -1.03, 1.08), (.008, .20, .16))], DARK)
F = []
for i in range(4): F += [nut((-.294, -.90 - .035 * (i % 2), 1.00 + .042 * i), X_, .013, .014), turned([(.010, .014), (.010, .040), (.013, .041), (.013, .056)], (-.294, -.90 - .035 * (i % 2), 1.00 + .042 * i), X_, 12)]
add('Box_Left_Nipples', F, CHROME); add('Box_Right_Welds', [sweep([(.62, -1.262, .985), (1.14, -1.262, .985)], .003, 6)], DARK)
# ---- desk: latches at both sides, edge of the lid, three heavy connectors below, thicker spiral lead, lever switches [660, 700, 724, 732]
dv = lambda p: D @ V(p); dd = lambda p: (D.to_3x3() @ V(p)).normalized()
for s, n in ((-1, 'L'), (1, 'R')): toggle(f'Desk_Latch_{n}', dv((s * .236, .02, -.045)), dd((s, 0, 0)), dd((0, 0, -1)), GREEN, 1.15)
fr = lambda c, size: cuboid(dv(c), size, dd((1, 0, 0)), dd((0, 1, 0))); add('Desk_Seam', [fr((0, 0, -.020), (.476, .346, .004))]); add('Desk_Screws', [q for x in (-.20, .20) for y in (-.13, .135) for q in socket(dv((x, y, .006)), dd((0, 0, 1)), .006, .004)], CHROME)
F, K_ = [], []
for x, k in ((-.11, .85), (0, 1.15), (.11, .85)):
    c, e = dv((x, -.12, -.24)), dd((0, -.25, -1)); r = .028 * k; F.append(turned([(r * .8, 0), (r * .8, .012), (r, .014), (r, .040), (r * .9, .042), (r * .9, .054), (r, .056), (r, .080), (r * .72, .086), (r * .72, .104), (r * .6, .108)], c, e, 24)); F += [cuboid(c + (e.orthogonal().normalized() * math.cos(a) + e.cross(e.orthogonal().normalized()) * math.sin(a)) * r + e * .027, (.004, .004, .022), e.orthogonal(), e.cross(e.orthogonal())) for a in (2 * math.pi * q / 18 for q in range(18))]
    K_.append(turned([(r * .66, 0), (r * .66, .014)], c + e * .125, e, 14))
add('Desk_Plugs', F, DARK, *[f'Desk_Plug_{i}' for i in range(3)]); add('Desk_Tags', K_, ORANGE)
n = 9; add('Desk_Spiral', [sweep([(.735 + .034 * math.cos(a), -.66 + .034 * math.sin(a), 1.62 - .60 * a / (2 * math.pi * n)) for a in (2 * math.pi * k / 14 for k in range(14 * n + 1))], .0085, 8)], BLACK, 'Desk_Spiral')
for i, (x, y) in enumerate(((-.095, .10), (.045, .10), (.105, .10))): add(f'Desk_Switch_{i}', [turned([(.013, .006), (.013, .013), (.008, .016)], dv((x, y, 0)), dd((0, 0, 1)), 14), sweep([dv((x, y, .012)), dv((x + .006, y - .020, .038))], [.004, .007], 10)], BLACK, f'Desk_Knob_{(1, 3, 4)[i]}')
add('Desk_Rail_Cross', [sweep([dv((-.285, .02, .030)), dv((-.238, .02, -.055))], .010, 10), sweep([dv((.285, .02, .030)), dv((.238, .02, -.055))], .010, 10)]); add('Desk_Leg_Bolts', [q for s in (-1, 1) for y, z in ((-.535, 1.27), (-.70, 1.17)) for q in hexbolt((1.0 + s * .216, y, z), (s, 0, 0), .009, .008)])
# ---- saddle: rolled rim of rubber, brackets, clamps with two ears around the balls [732]
E_ = []
for j in range(33):      # the edge of Seat_Pan, as in miv.py
    a = 2 * math.pi * j / 32; x, y = math.cos(a), math.sin(a); E_.append(SC + V((.205 * x * (1 - .16 * max(0, -x) * abs(y)), .245 * y * (1 - .16 * max(0, -x)), .060 * abs(y) + .012 + .085 * max(0, x) ** 2 * (1 - .35 * abs(y)) + .03 * max(0, -x) * max(0, 1 - 4 * abs(y)))))
add('Seat_Rim', [sweep(even([p + V((0, 0, .004)) for p in E_], .02), .0135, 10)], BLACK)
F, Q = [], []
for x, y in ((.86, .02), (1.12, -.13), (1.12, .17)):
    c = V((x, y, 1.468)); F += [turned([(.054, -.004), (.061, -.003), (.061, .003), (.054, .004)], c + V((0, 0, d)), (0, 0, 1), 24) for d in (-.004, .005)] + [cuboid(c + V((0, s * .072, d)), (.026, .032, .006)) for s in (-1, 1) for d in (-.004, .005)] + [cuboid(c + V((0, 0, .054)), (.070, .056, .006))]
    Q += [q for s in (-1, 1) for q in hexbolt(c + V((0, s * .074, .008)), (0, 0, 1), .007, .007)] + hexbolt(c + V((0, 0, .057)), (0, 0, 1), .010, .009)
add('Seat_Clamps', F, GREEN); add('Seat_Clamp_Bolts', Q, CHROME)
# ---- chocks: cord over the block, bolts of the holder [652]
e, f = V((0, -.577, .816)), V((0, .816, .577))
for s, n in ((-1, 'L'), (1, 'R')):
    c = V((s, .60, 1.13)) + f * .10 + e * .05; add(f'Chock_Cord_{n}', [sweep([c + X_ * d + e * .062 + f * .06, c + X_ * d * 1.1 + e * .071 - f * .02, c + X_ * d * 1.6 + e * .062 - f * .11], .0035, 6) for d in (-.018, .018)], BLACK); add(f'Chock_Bolts_{n}', [q for d in (-1, 1) for a in (-.04, .04) for q in hexbolt(c + X_ * (d * .150) - e * .085 + f * a, e, .008, .008)] + [cuboid(c + X_ * (d * .135) - e * .088 + f * 0, (.060, .13, .006), X_, f) for d in (-1, 1)], DARK)
# lamp at the rear of the left mudguard, its lead in a sleeve [668]; clamps of the marker lamps in front [628]
c = V((-1.19, -.822, .80)); add('Marker_R_L', [turned([(.036, 0), (.036, .006), (.030, .008), (.030, .062), (.026, .070), (.004, .072)], c, (0, -1, 0), 24), cuboid(c + V((0, -.006, 0)), (.10, .008, .10))] + [q for a in (-.04, .04) for q in hexbolt(c + V((a, -.010, a)), (0, -1, 0), .006, .005)]); add('Marker_R_Lens_L', [cuboid(c + V((-.029, -.038, 0)), (.006, .032, .036))], RED); add('Marker_R_Lead', [ribbed(bend([c + V((.03, -.03, 0)), c + V((.20, -.03, .01)), c + V((.36, -.02, -.02)), c + V((.42, -.05, .06))], .05), .010, .009, 8)], BLACK)
add('Marker_F_Clamps', [turned([(.050, 0), (.054, .002), (.054, .010), (.050, .012)], (s * .96, 1.188, .845), Y_, 24) for s in (-1, 1)] + [cuboid((s * .96, 1.196, .905), (.012, .014, .022)) for s in (-1, 1)], DARK)
# ---- latch on the catcher: clamp with a dipped red handle and a hook [902]
run = (A1 - A0).normalized(); up_ = V((0, -run.z, run.y)); at_ = lambda t, x, h: A0 + run * t + X_ * x + up_ * h
add('Chute_Latch', [cuboid(at_(1.20, -.212, .285), (.010, .050, .110), X_, run), cuboid(at_(1.20, -.226, .300), (.018, .028, .085), X_, run)] + [q_ for h in (.255, .315) for q_ in hexbolt(at_(1.20, -.236, h), -X_, .007, .006)] + [sweep(even(bend([at_(1.215, -.232, .262), at_(1.215, -.236, .130), at_(1.195, -.236, .100), at_(1.175, -.236, .125)], .02), .01), .0065, 10)], GREEN, 'Chute_Hook')
add('Chute_Latch_Handle', [sweep([at_(1.185, -.232, .270), at_(1.182, -.240, .235), at_(1.175, -.246, .150)], [.007, .011, .010], 12)], SRED)
add('Chute_Bearing_Bolts', [q_ for s in (-1, 1) for t in (1.75, 1.85) for q_ in hexbolt(at_(t, s * .208, .06), X_ * s, .011, .010)], DARK)
add('Chute_Welds', [sweep(even([at_(1.42, s * .209, h) for h in (.0, .15)], .03), .004, 6) for s in (-1, 1)] + [sweep([at_(1.10, s * .209, .205), at_(1.46, s * .209, .205)], .004, 6) for s in (-1, 1)])
# ---- rear beam: lever with its block, chain and pin, flanges of the lamps over the plate, corner welds [676, 680]
add('Rear_Lever_Block', [cuboid((-.45, -1.412, .80), (.060, .024, .090)), turned([(.014, -.045), (.018, -.042), (.018, .042), (.014, .045)], (-.45, -1.428, .79), X_, 16)] + [q_ for x in (-.022, .022) for z in (.77, .83) for q_ in hexbolt((-.45 + x, -1.424, z), (0, -1, 0), .006, .006)], DARK)
add('Rear_Lever_Chain', [sweep([V((-.415 + .010 * k, -1.425, .83 - .022 * k + .0011 * k * k)) + V((a * (k % 2 == 0), a * (k % 2), b)) for a, b in ((0, .014), (.006, .007), (.006, -.007), (0, -.014), (-.006, -.007), (-.006, .007), (0, .014))], .002, 5) for k in range(8)], CHROME)
add('Plate_Lamp_Flanges', [([V((x + a, y, 1.175 + b)) for y in (-1.366, -1.372) for a, b in ((-.058, 0), (-.030, .036), (.030, .036), (.058, 0), (.030, -.036), (-.030, -.036))], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]) for x in (-.13, .13)] + [q_ for x in (-.13, .13) for d in (-.046, .046) for q_ in hexbolt((x + d, -1.372, 1.175), (0, -1, 0), .006, .005)])
add('Frame_Welds', [sweep([(s * .55, 1.0, .905), (s * .67, 1.0, .905)], .004, 6) for s in (-1, 1)] + [sweep([(s * .67, -1.278, z), (s * .55, -1.278, z)], .004, 6) for s in (-1, 1) for z in (.925, .735)])
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); MORE = [o for o in col.objects if o.name in ADDED]; print('TRAILER details', sum(map(count, MORE)), sorted(((count(o), o.name) for o in MORE), reverse=True)[:12])
twice = [o.name for o in col.objects if re.search(r'_Fine(_[LR])?\.\d', o.name)]
if twice: sys.exit(f'names given twice, the old part is still there: {twice}')
