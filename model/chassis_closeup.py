"""Close-up parts of chassis and bed, only for the nearest detail level (issue 16). Run by build_kat1.py for 5 t, 7 t and 10 t, after cab_closeup.py, whose helpers it uses, with a copy of the variables: nothing here changes a name of the other scripts.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Places and sizes come from the coarse parts, shapes from refs/ulrich 034, 035, 042, 077, 079, 123, 154 and 166.
What no photo shows (brake chambers, course of the air pipes, inside of the lamps) is listed in PLAN.md under Estimates."""
BEFORE = {o.name for o in col.objects}; PARTS = {o.name: o for o in col.objects if o.type != 'EMPTY' and 'fine' not in o and 'coarse' not in o}; Z = Vector((0, 0, 1))


def span(n): P = [PARTS[n].matrix_world @ Vector(c) for c in PARTS[n].bound_box]; return [(min(p[i] for p in P), max(p[i] for p in P)) for i in range(3)]


def inset(pts, d):
    """outline moved inwards by d"""
    P = [Vector(p) for p in pts]; n = len(P); turn = sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)); out = []
    for i, p in enumerate(P):
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % n] - p).normalized(); w = lambda t: Vector((-t.y, t.x)) * (1 if turn > 0 else -1); m = w(a) + w(b); m = m.normalized() if m.length > 1e-6 else w(a); out.append(p + m * d / max(m.dot(w(a)), .5))
    return out


def raised(at, pts, steps):
    """plate, rib or boss: outline lifted in steps (how far inwards, height); at: turns (u, v, height) into a place"""
    R = [[at(p.x, p.y, h) for p in inset(pts, d)] for d, h in steps]; n = len(pts); return sum(R, []), [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]


def block(x, y, z, c=.003):
    """box with chamfered edges"""
    lo, hi = Vector([min(q) for q in (x, y, z)]), Vector([max(q) for q in (x, y, z)])
    return raised(lambda u, v, h: Vector((u, v, h)), [(lo.x, lo.y), (hi.x, lo.y), (hi.x, hi.y), (lo.x, hi.y)], [(c, lo.z), (0, lo.z + c), (0, hi.z - c), (c, hi.z)])


def pipe(pts, r, w=8, closed=False):
    P = [Vector(p) for p in pts]; n = len(P); v = []; q = None
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t.normalize(); e = (Vector((1, 0, 0)) if abs(t.x) < .9 else Z) if q is None else q; q = (e - t * e.dot(t)).normalized(); b = t.cross(q); v += [p + (q * math.cos(2 * math.pi * j / w) + b * math.sin(2 * math.pi * j / w)) * r for j in range(w)]
    return v, [(i * w + j, i * w + (j + 1) % w, (i + 1) % n * w + (j + 1) % w, (i + 1) % n * w + j) for i in range(n if closed else n - 1) for j in range(w)] + ([] if closed else [tuple(range(w)), tuple(range((n - 1) * w, n * w))])


hexa = lambda c, d, r=.011, h=.009: [turned([(r * 1.4, 0), (r * 1.4, h * .2), (r * 1.3, h * .25)], c, d, 8), turned([(r, h * .2), (r, h * .85), (r * .82, h)], c, d, 6)]      # bolt on its washer
rivet = lambda c, d, r=.005: turned([(r, 0), (r * .8, r * .45), (r * .35, r * .65)], c, d, 6)


def chain(a, b, sag, n):
    """links that stand across each other in turns"""
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i / n) - Z * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]; out = []
    for i, (p, q) in enumerate(zip(P, P[1:])):
        t = (q - p).normalized(); u = t.cross(Vector((.3, .9, .3)) if abs(t.y) < .8 else Z).normalized(); u = u if i % 2 else t.cross(u); m, h = (p + q) / 2, (q - p).length * .62; out.append(pipe([m + t * h * x + u * h * .52 * y for x, y in ((-1, .4), (-.6, 1), (.6, 1), (1, .4), (1, -.4), (.6, -1), (-.6, -1), (-1, -.4))], .0017, 4, True))
    return out


def eye(c, a, d):
    """lashing eye: diamond-shaped plate with a round loop and two rivets"""
    c, a, d = Vector(c), Vector(a), Vector(d); at = lambda u, v, h: c + a * u + Z * v + d * h
    loop = [at(0, .025 * math.cos(q), .004 + .027 * math.sin(q)) for q in (math.pi * k / 7 for k in range(8))]
    return [raised(at, [(-.030, -.010), (-.010, -.034), (.010, -.034), (.030, -.010), (.030, .010), (.010, .034), (-.010, .034), (-.030, .010)], [(0, 0), (0, .004), (.0015, .0055)]), pipe(loop, .0052, 7)]


def latch(c, a, d):
    """cast bracket and tapering lever on a bolt; pin on a chain -> (painted pieces, bare ones)"""
    c, a, d = Vector(c), Vector(a), Vector(d); at = lambda u, v, h: c + a * u + Z * v + d * h; G, S = [], []
    G.append(raised(at, fillet([(-.032, -.058), (.088, -.058), (.088, -.020), (.045, -.004), (.032, .058), (.000, .062), (-.032, .030)], .008, 2), [(0, 0), (0, .005), (.002, .007)]))
    G.append(raised(at, fillet([(-.048, -.013), (0, -.026), (.050, -.016), (.215, .009), (.215, .024), (.060, .024), (0, .027), (-.048, .013)], .005, 2), [(.002, .010), (0, .013), (0, .022), (.004, .027)])); G.append(turned([(.021, .007), (.021, .029), (.018, .033)], c, d, 16))
    S += hexa(at(0, 0, .033), d, .012, .010); S += [p for u, v in ((.016, .044), (-.016, -.042), (.040, -.042), (.070, -.042)) for p in (rivet(at(u, v, .007), d, .008),)]; G += [raised(lambda u, v, h: at(u, v, h), [(u0 - .004, -.052), (u0 + .004, -.052), (u0 + .004, -.026), (u0 - .004, -.026)], [(0, .007), (0, .028), (.0015, .030)]) for u0 in (.022, .054)]
    S.append(turned([(.005, -.014), (.005, .040), (.004, .042)], at(.022, -.039, .020), a, 8)); S += chain(at(.066, -.040, .024), at(.010, -.046, .016), .050, 9); return G, S


def hinge(c, a, d, w=.040):
    """barrel on a bolt between two cheeks; c: middle, a: along the hinge"""
    c, a, d = Vector(c), Vector(a), Vector(d); at = lambda u, v, h: c + a * u + Z * v + d * h
    G = [turned([(.013, -w), (.0165, -w + .003), (.0165, w * .35), (.013, w * .35 + .003)], c, a, 14), turned([(.0095, -w * 1.65), (.0115, -w * 1.62), (.0115, w * 1.6), (.0095, w * 1.63)], c, a, 10), turned([(.015, w * 1.25), (.0165, w * 1.27), (.0165, w * 1.55), (.0145, w * 1.6)], c, a, 6)]
    return G + [raised(lambda u, v, h: at(e + h, u, v), [(-.020, -.020), (.012, -.016), (.016, 0), (.012, .015), (-.020, .012)], [(0, -.004), (0, .004)]) for e in (-w * 1.18, w * .55, w * 1.05)]


def soft(names, width=0, seg=3, angle=30):
    """copy of a part with rounder edges (boxes) or more sides (tubes)"""
    for n in names:
        o = PARTS[n]; q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q); o['coarse'] = 1; b = [m for m in q.modifiers if m.type == 'BEVEL']
        if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .02 else 1; continue
        if b: b[0].segments = seg
        elif width: m = q.modifiers.new('Bevel', 'BEVEL'); m.width = width; m.segments = 2; m.limit_method = 'ANGLE'
        smooth(q, angle)


def put(name, parts, m, *old, angle=35):
    o = join(name, parts, m); smooth(o, angle)
    for n in old: PARTS[n]['coarse'] = 1
    return o


names = lambda r: [n for n in PARTS if re.match(r + '$', n)]
BF_, BR_ = T['bed']; PAN = T['panels']; L_ = (BF_ - .06 - BR_ - .06) / PAN; RA_ = T['axles'][-1]
# ---- side boards: pressed swages with round edges on both sides, rivets, eyes, latches, hinges
OUTER = [Vector((1.238 - d, z)) for d, z in ((0, 2.32), (0, 2.225), (.006, 2.22), (.006, 2.085), (.024, 2.07), (.024, 1.965), (0, 1.94), (0, 1.86), (.024, 1.835), (.024, 1.60), (0, 1.565), (0, 1.50))]
INNER = [Vector((x, z)) for x, z in ((1.200, 1.50), (1.200, 1.59), (1.190, 1.62), (1.190, 1.82), (1.200, 1.85), (1.200, 1.95), (1.190, 1.98), (1.190, 2.055), (1.200, 2.08), (1.200, 2.32))]
SECTION = [tuple(p) for p in fillet(OUTER + INNER, [.004] + [.011] * 10 + [.004] * 2 + [.011] * 8 + [.004], 3)]
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; d = Vector((s, 0, 0)); pins = []
    for i in range(PAN):
        a = BF_ - .06 - i * L_; y0, y1 = a - L_ + .05, a - .03; W = y1 - y0; e = f'{n}{i}'
        o = prism(f'Board_{e}_Fine', [(s * x, z) for x, z in SECTION], 'y', y0, y1, GREEN); fine(smooth(o, 40)); PARTS[f'Board_{e}']['coarse'] = 1; soft([f'Board_Ends_{e}'], .004)
        put(f'Board_{e}_Rivets', [rivet((s * x, y0 + W * k + u, z + v), d) for k in (.10, .30, .50, .70, .90) for z, x in ((2.15, 1.232), (1.90, 1.238)) for u in (-.018, .018) for v in (-.018, .018)], GREEN)
        up = [(y0 + W * (k + .5) / 7, 2.02) for k in range(7)] + [(y0 + W * (k + .5) / 7, 1.70) for k in range(1, 6)]
        put(f'Board_Eyes_{e}_Fine', [p for y, z in up for p in eye((s * 1.214, y, z), (0, s, 0), d)], GREEN, f'Board_Eyes_{e}', f'Board_Eyes_{e}_Loops')
        A, B = latch((s * 1.214, y0 + .075, 1.71), (0, 1, 0), d), latch((s * 1.214, y1 - .075, 1.71), (0, -1, 0), d); put(f'Board_Latches_{e}_Fine', A[0] + B[0], GREEN, f'Board_Latches_{e}'); put(f'Board_Latches_{e}_Fine_Chains', A[1] + B[1], DARK, f'Board_Latches_{e}_Bolts', f'Board_Latches_{e}_Chains')
        pins += [p for k in (.12, .5, .88) for p in hinge((s * 1.257, y0 + W * k + .012, 1.490), (0, 1, 0), d)]
    put(f'Board_Hinges_Fine_{n}', pins, GREEN, f'Board_Hinge_Forks_{n}', f'Board_Hinge_Pins_{n}')
    feet = [(BF_ - .06 - (i + 1) * L_) for i in range(PAN)]      # posts: gussets at the foot, welded on
    put(f'Post_Feet_Fine_{n}', [raised(lambda u, v, h: Vector((s * (1.2505 + h), u, v)), [(y - .043, 1.362), (y + .043, 1.362), (y + .100, 1.432), (y - .100, 1.432)], [(0, -.012), (0, .001), (.001, .002)]) for y in feet if y > BR_ + .12] + [bead([(s * 1.262, y - .042, 1.3605), (s * 1.262, y + .042, 1.3605)], .003, pitch=.008) for y in feet], GREEN)
soft(names(r'Post_(Front_)?[LR]\d?') + names(r'Bed_Beam_\w+') + names('Board_Front') + names(r'Rail(_Mid)?_[LR]\d') + names(r'Gate_(Bar|Hoop_[LR])'), seg=4); soft(names(r'Rail_Foot_[LR]\d') + names('Board_Front_Ribs'), .004)
# bed: bolts of the planks, one row over each cross member
put('Bed_Plank_Bolts', [raised(lambda u, v, h: Vector((u, v, 1.580 + h)), [(-1.1165 + i * .1485 + .009 * math.cos(q * math.pi / 3), y + .009 * math.sin(q * math.pi / 3)) for q in range(6)], [(0, 0), (.0025, .002)]) for y in (BR_ + .25 + k * (BF_ - BR_ - .5) / 6 for k in range(7)) for i in range(16)], DARK)
# ---- tailgate
YG_ = BR_ - .017; q = [(BR_ - .015, 2.32), (BR_ - .034, 2.315), (BR_ - .034, 2.21), (BR_ - .017, 2.19), (BR_ - .017, 2.12), (BR_ - .034, 2.10), (BR_ - .034, 2.02), (BR_ - .017, 2.0), (BR_ - .017, 1.94), (BR_ - .034, 1.92), (BR_ - .034, 1.87), (BR_ - .015, 1.85)]
fine(smooth(prism('Gate_Swage_Fine', fillet(q, [0] + [.009] * 10 + [0], 3), 'x', -1.15, 1.15, GREEN), 40))
for n in names(r'Gate_Swage\.001'): PARTS[n]['coarse'] = 1      # prism and box of the same name
at = lambda u, v, h: Vector((u, BR_ - h, v)); stiff = lambda x: [raised(at, fillet([(x - .031, 1.42), (x + .031, 1.42), (x + .031, 1.80), (x - .031, 1.80)], [.028, .028, .012, .012], 4), [(0, .010), (0, .044), (.005, .050)]), turned([(.017, 0), (.017, .004), (.013, .007)], (x, BR_ - .050, 1.450), (0, -1, 0), 16), turned([(.007, 0), (.006, .004)], (x, BR_ - .050, 1.775), (0, -1, 0), 8)]
put('Gate_Stiffeners_Fine', stiff(-.42) + stiff(.42) + [block((-1.19, 1.19), (BR_ - .034, BR_ - .012), (1.50, 1.545), .005)] + [block((x - .011, x + .011), (BR_ - .036, BR_ - .010), (1.62, 1.73)) for x in (-.125, .125)] + [rivet((x, BR_ - .036, z), (0, -1, 0), .007) for x in (-.125, .125) for z in (1.64, 1.71)], GREEN, 'Gate_Stiffeners')
put('Gate_Hooks_Fine', [p for x in (-.80, -.62, -.21, 0, .21, .62, .80) for p in eye((x, YG_, 1.68), (1, 0, 0), (0, -1, 0))], GREEN, 'Gate_Hooks', 'Gate_Hooks_Loops')
A, B = (latch((s * 1.08, YG_, 1.70), (-s, 0, 0), (0, -1, 0)) for s in (-1, 1)); put('Gate_Latches_Fine', A[0] + B[0], GREEN, 'Gate_Latches'); put('Gate_Latches_Fine_Chains', A[1] + B[1], DARK, 'Gate_Latches_Bolts', 'Gate_Latches_Chains')
put('Gate_Hinges_Fine', [p for x in (-.85, 0, .85) for p in hinge((x, BR_, 1.47), (1, 0, 0), (0, -1, 0), .045)], DARK, *names(r'Gate_Hinge_\S+'))
put('Gate_Rivets_Fine', [rivet((x + u, BR_ - .034, z + v), (0, -1, 0)) for x in (-.95, -.48, 0, .48, .95) for z in (2.262, 2.06) for u in (-.018, .018) for v in (-.018, .018)], GREEN)
# ---- lockers: lid with lip, pressed ribs, strap latches that stand off, hinge plates at the bottom
for s, k in ((-1, 'Storage_-1'), (1, 'Storage_1')):
    n = 'L' if s < 0 else 'R'; (x0, x1), (y0, y1), _ = span(k); X = s * max(abs(x0), abs(x1)); at = lambda u, v, h: Vector((X + s * h, u, v)); soft([k], seg=3)
    R = [raised(at, fillet([(y0 + .010, .992), (y1 - .010, .992), (y1 - .010, 1.408), (y0 + .010, 1.408)], .008, 2), [(0, -.002), (0, .003), (.002, .005)])]; ribs = names(f'Storage_Rib_{n}\\d+')
    for r in ribs: a, b = span(r)[1]; R.append(raised(at, fillet([(a, 1.045), (b, 1.045), (b, 1.345), (a, 1.345)], (b - a) * .49, 4), [(0, .004), (.004, .008), (.010, .0125), (.016, .0135)]))
    put(f'Storage_Lid_Fine_{n}', R, GREEN, *ribs); P = [PARTS[f'Storage_Latch_{n}'].matrix_world @ v.co for v in PARTS[f'Storage_Latch_{n}'].data.vertices]; hooks = sorted({round(p.y, 3) for p in P}); hooks = [(a + b) / 2 for a, b in zip(hooks[::2], hooks[1::2])]; G, S = [], []
    for y in hooks:
        G += [raised(at, fillet([(y - .017, 1.325), (y + .017, 1.325), (y + .017, 1.395), (y - .017, 1.395)], .006, 2), [(0, .004), (0, .014), (.0015, .016)]), block((X + s * .014, X + s * .040), (y - .0155, y + .0155), (1.245, 1.380), .005), turned([(.006, -.019), (.006, .019)], at(y, 1.375, .026), (0, 1, 0), 10)]
        G += [raised(at, fillet([(y - .036, .984), (y + .036, .984), (y + .036, 1.018), (y + .016, 1.052), (y - .016, 1.052), (y - .036, 1.018)], .007, 2), [(0, .004), (0, .0075), (.0015, .009)]), turned([(.0085, -.034), (.0085, .034)], at(y, .984, .008), (0, 1, 0), 10)] + [turned([(.0095, e - .006), (.0095, e + .006)], at(y, .984, .008), (0, 1, 0), 10) for e in (-.022, 0, .022)]
        S += [rivet(at(y + u, 1.018, .009), (s, 0, 0), .006) for u in (-.017, .017)] + [pipe([at(y, 1.250, .027), at(y, 1.232, .028), at(y + .007, 1.216, .024), at(y, 1.204, .019), at(y - .007, 1.214, .019)], .0028, 5)] + chain(at(y, 1.212, .021), at(y + .010, 1.145, .018), .0, 5)
    put(f'Storage_Latches_Fine_{n}', G, GREEN, f'Storage_Latch_{n}'); put(f'Storage_Chains_Fine_{n}', S, DARK)
# ---- marker lamps: domed lens in a rubber rim
for k in names(r'Marker_(Box|Rear|Mid)_[LR]'):
    q = [sum(r) / 2 for r in span(k)]; s = 1 if q[0] > 0 else -1; q[0] -= s * .006; put(new_name(k), [turned([(.028, .004), (.028, .009), (.022, .013), (.010, .015)], q, (s, 0, 0), 24)], ORANGE, k); put(k.replace('Marker_', 'Marker_Rim_') + '_Fine', [turned([(.034, 0), (.0345, .004), (.0345, .010), (.031, .0115), (.0275, .010), (.0275, .004)], q, (s, 0, 0), 24)], BLACK)
# ---- exhaust
c = [sum(r) / 2 for r in span('Silencer')]; y0, y1 = span('Silencer')[1]; H = (y1 - y0) / 2
put('Silencer_Fine', [turned([(.02, -H), (.120, -H + .004), (.146, -H + .012), (.157, -H + .022), (.159, -H + .030), (.157, -H + .038), (.155, -H + .044), (.155, H - .044), (.157, H - .038), (.159, H - .030), (.157, H - .022), (.146, H - .012), (.120, H - .004), (.02, H)], c, (0, 1, 0), 48)] + [turned([(.1545, e - .020), (.1585, e - .019), (.1585, e + .019), (.1545, e + .020)], c, (0, 1, 0), 48) for e in (-H * .55, H * .55)] + [bead([(c[0] + .110, c[1] + e, c[2] + .110) for e in (-H + .05, H - .05)], .003, pitch=.012)], DARK, 'Silencer')
S = []
for e in (-H * .55, H * .55): S += [block((c[0] + .045, c[0] + .075), (c[1] + e - .018, c[1] + e + .018), (c[2] + .13, .985))] + hexa((c[0] + .060, c[1] + e - .018, c[2] + .165), (0, -1, 0), .008, .007)
put('Silencer_Hangers_Fine', S, DARK)
if 'Exhaust_Flex' in PARTS:
    m = Vector((-.955, .73, 1.05)); d = Vector((.06, .22, .38)).normalized(); clamp = lambda e, r: [turned([(r - .004, e - .012), (r + .003, e - .011), (r + .003, e + .011), (r - .004, e + .012)], m, d, 28), *hexa(m + d * e + Vector((-1, 0, 0)) * (r + .003), (-1, 0, 0), .007, .010)]
    put('Exhaust_Flex_Fine', [turned([(.055, -.10)] + [(.057 + .008 * (i % 2), -.088 + i * .0044) for i in range(41)] + [(.055, .10)], m, d, 20)] + clamp(-.098, .062) + clamp(.098, .062) + [turned([(.055, .150), (.086, .151), (.086, .162), (.086, .175), (.055, .176)], m, d, 28)] + [p for k in range(4) for p in hexa(m + d * .176 + (Matrix.Rotation(k * math.pi / 2, 3, d) @ d.orthogonal().normalized()) * .072, d, .008, .008)], DARK, 'Exhaust_Flex')
if 'Exhaust_End' in PARTS and PARTS['Exhaust_End'].type == 'MESH':
    q = span('Exhaust_End'); c = [sum(r) / 2 for r in q]; h = (q[1][1] - q[1][0]) / 2; put('Exhaust_End_Fine', [(lambda v, f: (v, f[:-2]))(*turned([(.076, h), (.085, h - .004), (.085, -h + .003), (.0835, -h), (.0795, -h), (.078, -h + .003), (.078, h)], c, (0, 1, 0), 40))], DARK, 'Exhaust_End')
soft(names(r'Exhaust_(Pipe|Pipe_R|End)') if 'Exhaust_End' in PARTS and PARTS['Exhaust_End'].type == 'CURVE' else names(r'Exhaust_Pipe(_R)?'))
# ---- air tanks: domed ends, weld seams, straps, drain valve and pipe
for k in names(r'Air_Tank_\S+'):
    q = span(k); c = [sum(r) / 2 for r in q]; h, r = (q[1][1] - q[1][0]) / 2, (q[0][1] - q[0][0]) / 2; dome = [(r * math.sin(a), h - .045 + .045 * math.cos(a)) for a in (math.radians(g) for g in (12, 30, 48, 66, 82))]
    A = [turned([(x, -z) for x, z in dome] + [(r, -h + .052), (r + .0022, -h + .055), (r + .0022, -h + .060), (r, -h + .063), (r, h - .063), (r + .0022, h - .060), (r + .0022, h - .055), (r, h - .052)] + dome[::-1], c, (0, 1, 0), 24)]
    for e in (-h * .5, h * .5): A += [turned([(r - .001, e - .012), (r + .003, e - .0115), (r + .003, e + .0115), (r - .001, e + .012)], c, (0, 1, 0), 24), block((c[0] - .020, c[0] + .020), (c[1] + e - .012, c[1] + e + .012), (c[2] + r, c[2] + r + .035))] + hexa((c[0] + .012, c[1] + e, c[2] + r + .020), (1, 0, 0), .007, .008)
    A += [turned([(.013, -.004), (.013, .010), (.008, .012), (.008, .026), (.004, .028)], (c[0], c[1] - h * .72, c[2] - r + .002), (0, 0, -1), 10), turned([(.014, -.004), (.014, .012), (.010, .014)], (c[0], c[1] + h - .004, c[2] + .02), (0, 1, 0), 6), pipe(bend([(c[0], c[1] + h, c[2] + .02), (c[0], c[1] + h + .055, c[2] + .02), (c[0], c[1] + h + .075, c[2] + .13), (c[0], c[1] + h + .16, c[2] + .14)], .035, 4), .0065, 7)]
    put(k + '_Fine', A, DARK, k)
# ---- frame: channel with round corners, bolts, air pipes with clips
for s in (-1, 1):
    y0, y1 = span(f'Frame_{s}')[1]; C = fillet([(.44, .98), (.44, 1.24), (.36, 1.24), (.36, 1.231), (.431, 1.231), (.431, .989), (.36, .989), (.36, .98)], [.014, .014, .002, .002, .007, .007, .002, .002], 3)
    fine(smooth(prism(f'Frame_Fine_{s}', [(s * x, z) for x, z in C], 'y', y0, y1, DARK), 40)); PARTS[f'Frame_{s}']['coarse'] = PARTS[f'Frame_Flanges_{s}']['coarse'] = 1; k = PARTS[f'Frame_Bolts_{s}']; ys = sorted({round(sum(v.co.y for v in k.data.vertices[i:i + 12]) / 12, 3) for i in range(0, len(k.data.vertices), 12)})
    put(f'Frame_Bolts_Fine_{s}', [p for y in ys for z in (1.04, 1.18) for p in hexa((s * .44, y, z), (s, 0, 0), .013, .012)], DARK, f'Frame_Bolts_{s}')
    ya, yb = y0 + .12, T['axles'][0] - .9; R = [pipe([(s * .449, ya, z), (s * .449, yb, z)], .0055, 6) for z in (1.105, 1.121, 1.137)[:2 if s < 0 else 3]]; y = ya + .15
    while y < yb: R.append(block((s * .440, s * .457), (y - .010, y + .010), (1.094, 1.148), .002)); R += [rivet((s * .457, y, 1.121), (s, 0, 0), .005)]; y += .62
    put(f'Frame_Pipes_Fine_{s}', R, BLACK)
soft(names(r'Cross_\S+'), 0)
# ---- winch: rounder drum and cover, bolts on washers
if 'Winch_Drum' in PARTS:
    c = [sum(r) / 2 for r in span('Winch_Drum')]; put('Winch_Drum_Fine', [turned([(.03, -.135), (.219, -.135), (.225, -.131), (.225, -.126), (.219, -.122)] + [(.163 + .007 * (-1) ** i, -.115 + i * .0115) for i in range(21)] + [(.219, .122), (.225, .126), (.225, .131), (.219, .135), (.03, .135)], c, (1, 0, 0), 44)], DARK, 'Winch_Drum')
    o = PARTS['Winch_Bolts']; V = [o.matrix_world @ v.co for v in o.data.vertices]; put('Winch_Bolts_Fine', [p for i in range(0, len(V), 12) for p in hexa((min(v.x for v in V[i:i + 12]), sum(v.y for v in V[i:i + 12]) / 12, sum(v.z for v in V[i:i + 12]) / 12), (1, 0, 0), .013, .011)], DARK, 'Winch_Bolts')
    fine(smooth(prism('Winch_Cover_Fine', [(c[1] + r * math.cos(math.radians(a)), c[2] + r * math.sin(math.radians(a))) for r, A in ((.252, range(28, 153, 4)), (.240, range(152, 27, -4))) for a in A], 'x', .505, .765, DARK))); PARTS['Winch_Cover']['coarse'] = 1; soft(names(r'Winch_Plate_\w+')); soft(['Winch_Arms'], .003)
# ---- axles: cast housing with ribs, cover with flange, brake chambers on their brackets
for i, y in enumerate(T['axles'], 1):
    half = [(.088, .76), (.088, .745), (.083, .738), (.080, .60), (.080, .42), (.090, .345), (.108, .285), (.130, .235), (.160, .185), (.183, .145), (.196, .085), (.200, 0)]; A = [turned([(r, -x) for r, x in half] + [(r, x) for r, x in half[-2::-1]], (0, y, WR), (1, 0, 0), 32)]
    for s in (-1, 1): A += [turned([(.080, x - .010), (.098, x - .008), (.098, x + .008), (.080, x + .010)], (0, y, WR), (s, 0, 0), 24) for x in (.44, .69)] + [raised(lambda u, v, h: Vector((s * u, y + h, WR + v)), [(.10, .15), (.40, .075), (.40, .095), (.22, .17)], [(0, -.006), (0, .006)])]
    put(f'Axle_{i}_Fine', A, GREEN, f'Axle_{i}')
    c = (0, y, WR + .02); B = [turned([(.05, -.275), (.068, -.270), (.072, -.225), (.090, -.215), (.125, -.190), (.155, -.165), (.170, -.145), (.170, .085), (.178, .088), (.178, .108), (.168, .112), (.155, .140), (.135, .175), (.105, .203), (.060, .220), (.02, .222)], c, (0, 1, 0), 36)] + [turned([(.016, 0), (.016, .008), (.012, .010)], (.07, y + .195, WR + .09), (0, .9, .4), 6)]; put(f'Diff_{i}_Fine', B, GREEN, f'Diff_{i}')
    put(f'Diff_Bolts_{i}_Fine', [p for k in range(12) for p in hexa((.158 * math.cos(k * math.pi / 6), y + .112, WR + .02 + .158 * math.sin(k * math.pi / 6)), (0, 1, 0), .009, .010)], DARK, f'Diff_Bolts_{i}')
    q = -1 if i <= STEER else 1
    for s, n in ((-1, 'L'), (1, 'R')):
        D = [turned([(.12, .700), (.150, .703), (.158, .712), (.196, .716), (.208, .726), (.213, .735), (.213, .800), (.209, .806), (.213, .812), (.213, .850), (.12, .860)], (0, y, WR), (s, 0, 0), 40)] + [p for k in range(8) for p in hexa((s * .708, y + .136 * math.cos(k * math.pi / 4 + .2), WR + .136 * math.sin(k * math.pi / 4 + .2)), (-s, 0, 0), .009, .009)]; put(f'Drum_{n}{i}_Fine', D, DARK, f'Drum_{n}{i}')
        c = Vector((s * .47, y + q * .205, .80)); K = [turned([(.02, -.062), (.045, -.060), (.066, -.046), (.074, -.020), (.074, -.010), (.081, -.009), (.081, .009), (.074, .010), (.074, .026), (.064, .046), (.040, .056), (.02, .057)], c, (s, 0, 0), 24), turned([(.010, .05), (.010, .14)], c, (s, 0, 0), 8), block((c.x - .012, c.x + .012), sorted((y + q * .05, c.y - q * .03)), (.665, .735)), block((c.x - .012, c.x + .012), sorted((c.y - q * .035, c.y + q * .035)), (.71, .735))] + hexa(c + Vector((0, 0, .081)), (0, 0, 1), .006, .006)
        put(f'Brake_Chamber_{n}{i}', K, DARK); put(f'Brake_Hose_{n}{i}', [pipe(bend([c + Vector((-s * .060, 0, .02)), c + Vector((-s * .10, 0, .03)), c + Vector((-s * .11, q * .05, .20)), (s * .449, c.y + q * .10, 1.105)], .05, 5), .0085, 8), turned([(.012, 0), (.012, .016), (.009, .018)], c + Vector((-s * .058, 0, .02)), (-s, 0, 0), 6)], BLACK)
soft(names(r'(Arm|Damper|Damper_Rod|Spring|Track_Rod)_[LR]?\d')); soft(names(r'Spring_Top_[LR]\d') + names(r'Arm_Hanger_[LR]\d'), .004)
# ---- mudguards: rolled edge, bracket, metal strip with bolts, grooved rubber flap
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; g = [Vector((RA_ + y, z)) for y, z in ((.10, 1.405), (-.32, 1.405), (-.50, 1.37), (-.63, 1.25), (-.70, 1.10), (-.735, .96))]; P = bend([(0, *p) for p in g], .16, 4); Q = [(p.y, p.z) for p in P]; N = len(Q)
    v, f = [], []; PROF = [(.80, 0), (1.200, 0), (1.207, -.002), (1.211, -.008), (1.209, -.015), (1.203, -.016), (1.202, -.009), (1.196, -.0045), (.80, -.0045)]; k = len(PROF)
    for i, (y, z) in enumerate(Q):
        t = Vector(Q[min(i + 1, N - 1)]) - Vector(Q[max(i - 1, 0)]); t.normalize(); w = Vector((-t.y, t.x)) * -1; v += [Vector((s * x, y + w.x * h, z + w.y * h)) for x, h in PROF]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(N - 1) for j in range(k)] + [tuple(range(k)), tuple(range((N - 1) * k, N * k))]; put(f'Mudguard_Fine_{n}', [(v, f)], GREEN, f'Mudguard_{n}', angle=50)
    ay = lambda z, h=0: RA_ - .735 - .040 * (1.02 - z) / .32 + h; flap = [(.80, 0), (1.21, 0)]; w = .41 / 20; pts = [(1.21, .004)] + [(1.21 - (i + e) * w, -.0035 - g_) for i in range(20) for e, g_ in ((.12, 0), (.28, .0045), (.72, .0045), (.88, 0))] + [(.80, .004)]      # grooves on the rear side
    m = len(pts); v = [Vector((s * x, ay(z, h if abs(h) < .0036 or h == .004 or z < .915 else -.0035), z)) for z in (.70, .905, .915, 1.02) for x, h in pts]; f = [(r * m + j, r * m + (j + 1) % m, (r + 1) * m + (j + 1) % m, (r + 1) * m + j) for r in range(3) for j in range(m)] + [tuple(range(m)), tuple(range(3 * m, 4 * m))]; put(f'Mudflap_Fine_{n}', [(v, f)], BLACK, f'Mudflap_{n}')
    at = lambda u, v, h: Vector((s * u, ay(v, -.0035 - h), v)); put(f'Mudflap_Strip_Fine_{n}', [raised(at, [(.805, .945), (1.205, .945), (1.205, .985), (.805, .985)], [(0, 0), (0, .003), (.001, .004)])] + [p for x in (.84, .92, 1.005, 1.09, 1.17) for p in hexa(at(x, .965, .004), (0, -1, 0), .007, .006)] + [pipe(bend([(s * 1.19, RA_ - .33, 1.400), (s * 1.19, RA_ - .36, 1.345), (s * 1.19, RA_ - .62, 1.225)], .03), .008, 8)], DARK)
soft(names(r'Mudguard_Bar_[LR]'), .004)
# ---- rear lamps: lens with round edges in a housing, screws; reflectors in their rubber ring
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; at = lambda u, v, h: Vector((s * u, BR_ + .12 - h, v)); W = []
    for k, a, b, m in (('Rear_Turn_', 1.05, 1.17, ORANGE), ('Rear_Light_', .84, 1.045, RED)):
        put(f'{k}Fine_{n}', [raised(at, fillet([(a, 1.32), (b, 1.32), (b, 1.40), (a, 1.40)], .010, 3), [(0, .02), (0, .092), (.0025, .098), (.007, .100)])], m, k + n); W += [turned([(.0045, 0), (.0045, .0015), (.002, .001)], at(x, 1.36, .100), (0, -1, 0), 10) for x in (a + .012, b - .012)]
    put(f'Rear_Lamp_Screws_{n}', W, DARK); put(f'Rear_Lamp_Housing_{n}', [raised(at, fillet([(.834, 1.314), (1.176, 1.314), (1.176, 1.406), (.834, 1.406)], .012, 3), [(.002, -.002), (0, .002), (0, .052), (.003, .055)])], BLACK)
    c = (s * 1.12, BR_ + .07, 1.265); put(f'Reflector_Fine_{n}', [turned([(.044, -.004), (.044, .008), (.036, .0105), (.012, .012)], c, (0, -1, 0), 32)], RED); c = (s * 1.12, BR_, 1.265); q = turned([(.0445, .062), (.056, .062), (.0565, .058), (.0565, .024), (.054, .0205), (.050, .020), (.0455, .023)], c, (0, 1, 0), 36); put(f'Reflector_Ring_Fine_{n}', [(q[0], q[1][:-2])], BLACK, f'Reflector_Ring_{n}')
soft(names(r'Light_Bracket_[LR]') + names(r'Rear_Bracket_[LR]') + names('Rear_Member') + names(r'Can_[LR]\d') + names('Chock_(Box|Lid)') + names('Convoy_Holder'), .003); soft(names(r'Rear_Shackle_[LR]') + names('Tow_(Hook_Rear|Lever)')); soft(names(r'Rear_Stop_[LR]') + names('Tow_Hook_Wings') + names(r'Can_(Lever|Band|Carrier)_\w+') + names('Spade_Clamp'), .002)
# ---- jerrycans: pressed cross on the narrow side is a pair of ribs, screw cap with lugs; fire extinguisher box with lid and catch
q = span('Fire_Box'); (x0, x1), (y0, y1), (z0, z1) = q; at = lambda u, v, h: Vector((x0 + h, u, v)); D = x1 - x0
put('Fire_Box_Fine', [raised(at, fillet([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], .022, 4), [(.006, 0), (0, .006), (0, D * .52), (.004, D * .53), (.004, D * .55), (0, D * .56), (0, D - .010), (.003, D - .003), (.010, D - .0005)]), block((x1 - .075, x1 - .030), ((y0 + y1) / 2 - .016, (y0 + y1) / 2 + .016), (z1 - .003, z1 + .012)), block((x0 - .01, x0 + .02), (y0 + .03, y0 + .05), (z1 - .02, 1.41)), block((x0 - .01, x0 + .02), (y1 - .05, y1 - .03), (z1 - .02, 1.41))], GREEN, 'Fire_Box')
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o and o.name not in BEFORE]; print('CHASSIS new', sum(map(count, NEW)), 'in place of', sum(count(o) for o in PARTS.values() if 'coarse' in o), sorted(((count(o), o.name) for o in NEW), reverse=True)[:14])
