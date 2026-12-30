"""Close-up parts of the tank unit, only for the nearest detail level (issue 16). Run by build_kat1.py for 7 t and 10 t after chassis_closeup.py, with a copy of the variables; helpers from there, cab_closeup.py and miv_details.py.
After refs "019 ... MAN 10to 1" (_DSC2655 to 2709), numbers in square brackets. Places are those of the coarse parts in tank.py. The names of firms on the real unit are left out on purpose.
What no photo shows is listed in PLAN.md under Estimates"""
import ast
for n_ in ast.parse(open(os.path.join(HERE, 'miv_details.py'), encoding='utf8').read()).body:
    if isinstance(n_, ast.FunctionDef) and n_.name in ('sweep', 'even', 'cuboid', 'toggle'): exec(compile(ast.Module([n_], []), 'miv_details.py', 'exec'), globals())
for n_ in ast.parse(open(os.path.join(HERE, 'miv_closeup.py'), encoding='utf8').read()).body:
    if isinstance(n_, ast.FunctionDef) and n_.name == 'edges': exec(compile(ast.Module([n_], []), 'miv_closeup.py', 'exec'), globals())
V = Vector; X_, Y_, Z_ = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); globals().update(TANK); D, E = PY0, PY1; CH = bpy.data.materials['Chrome']
PARTS = {o.name: o for o in col.objects if o.name.startswith('Fuel_') and o.type != 'EMPTY'}; OLD = {**OLD, **PARTS}; DONE = set()
hexbolt = lambda c, d, r, h: [turned([(r * 1.5, 0), (r * 1.5, h * .22), (r * 1.4, h * .3)], c, d, 10), turned([(r, h * .25), (r, h * .95), (r * .84, h * 1.15)], c, d, 6)]
nut = lambda c, d, r, h: turned([(r, 0), (r, h * .85), (r * .85, h)], c, d, 6)
ringed = lambda c, d, r, k, e=0.: [c + d.orthogonal().normalized() * (r * math.cos(2 * math.pi * i / k + e)) + d.cross(d.orthogonal().normalized()) * (r * math.sin(2 * math.pi * i / k + e)) for i in range(k)]


def put(name, parts, m): return smooth(join(name, parts, m), 35)


def add(name, parts, m=GREEN, *old, bevel=0):
    o = put(name + '_Fine', parts, m); DONE.update(old)
    for n in old: PARTS[n]['coarse'] = 1
    if bevel: edges(o, bevel, 1)
    return o


def links(a, b, sag=0., r=.0046, pitch=.034):
    """chain of round links from a to b"""
    a, b = V(a), V(b); n = max(2, round((b - a).length / pitch)); P = [a.lerp(b, k / n) - Z_ * (sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]; out = []
    for k, (p, q) in enumerate(zip(P, P[1:])):
        d = (q - p).normalized(); u = d.orthogonal().normalized(); u = d.cross(u) if k % 2 else u; c = (p + q) / 2; h = pitch * .5 - .002
        out.append(sweep([c + d * (h * math.copysign(1, math.cos(t)) + .011 * math.cos(t)) * 1. + u * (.011 * math.sin(t)) for t in (2 * math.pi * (j + .5) / 10 for j in range(11))], r, 5))
    return out


def tensioner(name, a, b):
    """chain, spring tensioner with eye bolts, hook in the ring of the bed [2664, 2668, 2683]"""
    a, b = V(a), V(b); d = (b - a).normalized(); full = (b - a).length; h = min(.10, full * .27); c = a + d * (full * .60); u = d.orthogonal().normalized()
    add(name + '_Drum', [turned([(.010, -h), (.030, -h), (.0335, -h + .004), (.0335, h - .004), (.030, h), (.010, h)], c, d, 24)] + [turned([(.0345, e - .004), (.0345, e + .004)], c, d, 24) for e in (-h + .02, h - .02)] + [turned([(.004, 0), (.004, .0015)], c + d * e + u * .0335, u, 8) for e in (-h * .6, h * .6)], CH, name)
    DONE.add(name + '_Buckle'); PARTS[name + '_Buckle']['coarse'] = 1; eye = lambda p, s: [sweep([p + d * (s * -.045), p], .0075, 8), sweep([p + d * (s * .014) + (d * math.cos(t) + u * math.sin(t)) * .014 for t in (2 * math.pi * j / 12 for j in range(13))], .006, 6)]
    e0, e1 = c - d * (h + .035), c + d * (h + .035); add(name + '_Eyes', eye(e0, -1) + eye(e1, 1) + [nut(e1 - d * .03, d, .013, .012)], CH); w = b - e1
    add(name + '_Links', links(a + d * .02, e0 - d * .02) + links(a + d * .03 + Y_ * .02, a + V((0, .06, -.12))) + [sweep(even(bend([e1 + d * .02, b + V((0, 0, .03)), b + V((0, 0, -.005)), b + V((0, .03, 0)), b + V((0, .032, .03))], .014), .006), .0075, 8)], DARK)
    add(name + '_Ring', [sweep(bend([V((b.x + e, b.y + .014, z)) for e, z in ((-.024, FL - .004), (-.024, b.z + .009), (.024, b.z + .009), (.024, FL - .004))], .012), .0055, 8), cuboid((b.x, b.y + .014, FL + .002), (.080, .060, .006))] + [q for e in (-.032, .032) for q in hexbolt((b.x + e, b.y - .006, FL + .004), Z_, .005, .005)], DARK)      # ring in the floor that the hook holds on to


def web(x, y, d, z, w=.012, n=20):
    """sloped plate behind the hook with two round holes: a ring of faces between each hole and its part of the plate"""
    up = lambda t: .108 - .32 * (t - .02); out = []
    for t0, t1, c, r in ((.02, .145, .080, .024), (.145, .32, .200, .015)):
        h = .012 + (up(c) - .012) * .48; v = []
        for q in range(n):
            a = 2 * math.pi * (q + .5) / n; u, k = math.cos(a), math.sin(a); e = min([((t1 if u > 0 else t0) - c) / u] + [-h / k if k < 0 else 9] + [(up(c) - h) / (k + .32 * u) if k + .32 * u > 1e-6 else 9])      # edge of the plate in this direction
            v += [V((x + b, y + d * (c + m * u), z + h + m * k)) for b in (-w / 2, w / 2) for m in (r, e)]
        out.append((v, [(q * 4 + a, q * 4 + b, (q + 1) % n * 4 + b, (q + 1) % n * 4 + a) for q in range(n) for a, b in ((0, 1), (1, 3), (3, 2), (2, 0))]))
    return out


for i, (y0, y1) in enumerate(TANKS, 1):
    yc = (y0 + y1) / 2; n = 96; R_ = [(.0, y0 + .022), (.955, y0 + .022), (.972, y0 + .001), (.990, y0), (1., y0 + .010), (1., y1 - .010), (.990, y1), (.972, y1 - .001), (.955, y1 - .022), (.0, y1 - .022)]      # ends set back behind a rolled rim [2661]
    v = [V((TA * k * math.cos(2 * math.pi * j / n), y, TZ + TB * k * math.sin(2 * math.pi * j / n))) for k, y in R_[1:-1] for j in range(n)]; m_ = len(R_) - 2
    add(f'Fuel_Shell_{i}', [(v, [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(m_ - 1) for j in range(n)] + [tuple(range(n)), tuple(range((m_ - 1) * n, m_ * n))])], GREEN, f'Fuel_Shell_{i}')
    loop = lambda y, k: [V((TA * k * math.cos(2 * math.pi * j / 72), y, TZ + TB * k * math.sin(2 * math.pi * j / 72))) for j in range(73)]
    add(f'Fuel_Seams_{i}', [sweep(loop(y0 + .030, 1.0), .0045, 6), sweep(loop(y1 - .030, 1.0), .0045, 6), sweep(loop(yc - .33, 1.0), .0035, 6), sweep([(0, y0 + .03, TZ - TB), (0, y1 - .03, TZ - TB)], .004, 6)], GREEN, f'Fuel_Seam_{i}0', f'Fuel_Seam_{i}1')
    # lifting hooks: horn on a sloped web with holes [2661, 2662]
    F, zs = [], TZ + TB * math.sqrt(1 - (.35 / TA) ** 2)
    for x in (-.35, .35):
        for y, d in ((y0 + .04, 1), (y1 - .04, -1)):
            F += [sweep([V((x, y, zs - .02)), V((x, y, zs + .05)), V((x, y - d * .004, zs + .095)), V((x, y + d * .012, zs + .125)), V((x, y + d * .040, zs + .130)), V((x, y + d * .062, zs + .112))], [.020, .019, .018, .017, .015, .012], 12), *web(x, y, d, zs)]
            F.append(cuboid((x, y + d * .16, zs + .004), (.030, .30, .008)))
    add(f'Fuel_Hooks_{i}', F, GREEN, f'Fuel_Hooks_{i}')
    # ring around the manhole, its posts with feet, elbow with a cam coupling for the hose [2660]
    add(f'Fuel_Guard_{i}', [sweep([V((.30 * math.cos(a), yc + .30 * math.sin(a), 2.93)) for a in (2 * math.pi * k / 56 for k in range(57))], .024, 14)], GREEN, f'Fuel_Guard_{i}')
    F = []
    for c_, d_ in ((.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)): e = V((c_, d_, 0)).normalized(); p = V((.286 * e.x, yc + .286 * e.y, 0)); F += [cuboid(p + Z_ * 2.77, (.010, .070, .30), e, e.cross(Z_)), cuboid(p + Z_ * 2.77 - e * .022, (.044, .010, .30), e, e.cross(Z_)), cuboid(p + Z_ * 2.632 - e * .01, (.09, .10, .008), e, e.cross(Z_))]
    add(f'Fuel_Guard_Posts_{i}', F, GREEN, f'Fuel_Guard_Posts_{i}')
    h_ = TZ + TB + .17; c = V((-.36 if len(TANKS) > 1 else -.36, yc, h_)); F = [turned([(.070, .10), (.070, .115), (.044, .118), (.044, .16)], (-.02, yc, TZ + TB - .02), Z_, 24), sweep(even(bend([(-.02, yc, TZ + TB + .13), (-.02, yc, h_), (-.24, yc, h_)], .05), .02), .040, 16)] + [turned([(.046, a), (.052, a + .004), (.052, a + .022), (.046, a + .026)], (-.24, yc, h_), -X_, 24) for a in (-.02, .03)]
    F += [cuboid((-.27, yc + s * .058, h_ + .01), (.070, .010, .018)) for s in (-1, 1)] + [q for p in ringed(V((-.02, yc, TZ + TB + .095)), Z_, .057, 8) for q in hexbolt(p, Z_, .006, .006)]
    add(f'Fuel_Elbow_{i}', F)
    if len(TANKS) == 1: add('Fuel_Elbow_Cap', [turned([(.040, -.09), (.040, .115), (.050, .117), (.050, .135), (.044, .139)], (-.36, yc, TZ + TB + .17), Y_, 24)])      # one tank: the second branch is closed [2661]
    # frames of the openings for the fork, lugs where the chains hold [2683, 2664]
    add(f'Fuel_Fork_Rims_{i}', [q for s in (-1, 1) for q in ([cuboid((.803, yc + s * .36, z), (.006, .216, .008)) for z in (FL + .027, FL + .103)] + [cuboid((.803, yc + s * .36 + e * .104, FL + .065), (.006, .008, .078)) for e in (-1, 1)])])
    for s, n_ in ((-1, 'L'), (1, 'R')):
        for e, y in enumerate((y0 + .22, y1 - .22)):
            a = V((s * .74, y, 1.88)); tensioner(f'Fuel_Chain_{i}{n_}{e}', a, (s * 1.12, y + (.34 if e else -.34) * (1 if SIX or (i, e) not in ((1, 0), (2, 1)) else .55), 1.60))
            add(f'Fuel_Lug_{i}{n_}{e}', [cuboid(a + V((-s * .02, 0, .012)), (.075, .110, .010)), cuboid(a + V((-s * .045, 0, -.02)), (.010, .110, .070)), sweep([a + V((s * .010 * 0, 0, 0)) + V((s * .012 * math.cos(t), 0, .018 * math.sin(t))) for t in (2 * math.pi * j / 12 for j in range(13))], .006, 6)] + [q for d in (-.038, .038) for q in hexbolt(a + V((-s * .015, d, .017)), Z_, .008, .007)])
# ---- hose on top: a wound ply shows as shallow rings [2656, 2660]
wound = lambda pts, r: (lambda P: sweep(P, [r * (1 if k % 4 else .955) for k in range(len(P))], 14))(even(pts, .012)); line = lambda n: [V(p.co[:3]) for p in PARTS[n].data.splines[0].points]; bands = lambda c, d, r: [turned([(r, a), (r + .004, a + .001), (r + .004, a + .013), (r, a + .014)], c, d, 24) for a in (.0, .030)] + [cuboid(V(c) + V(d).orthogonal().normalized() * (r + .008) + V(d) * a, (.016, .014, .012), V(d).orthogonal(), d) for a in (.007, .037)]
p = line('Fuel_Hose_Top'); add('Fuel_Hose_Top', [wound(p, .036)], BLACK, 'Fuel_Hose_Top'); add('Fuel_Hose_Couplings', [q for y in (sum(TANKS[-1]) / 2,) for s in (-1, 1) for q in ([turned([(.040, .06), (.047, .062), (.047, .115), (.040, .117)], (-.36, y, TZ + TB + .17), Y_ * s, 24), cuboid((-.36, y + s * .085, TZ + TB + .222), (.018, .060, .008)), cuboid((-.412, y + s * .085, TZ + TB + .17), (.008, .060, .018))])] + bands(p[1], (p[2] - p[1]).normalized(), .037), GREEN, 'Fuel_Hose_Couplings')
p = line('Fuel_Suction_Hose'); add('Fuel_Suction_Hose', [wound(p, .045)], BLACK, 'Fuel_Suction_Hose'); add('Fuel_Suction_Clamps', bands(p[1], (p[2] - p[1]).normalized(), .046) + bands(p[-2], (p[-3] - p[-2]).normalized(), .046) + [turned([(.045, -.03), (.056, -.028), (.056, .012), (.050, .014)], p[0], (p[1] - p[0]).normalized(), 24)] + [cuboid(p[0] + V((0, s * .062, 0)), (.060, .010, .018)) for s in (-1, 1)], CH, 'Fuel_Suction_Clamps')
for s in (-1, 1): add(f'Fuel_Nozzle_Hose_{s}', [wound(line(f'Fuel_Nozzle_Hose_{s}'), .024)], BLACK, f'Fuel_Nozzle_Hose_{s}')
# ---- valve box below the first tank: slotted lip, manometer on a bracket, push buttons, block with nipples, leads [2668]
y0, y1 = TANKS[0]; gy = y0 if EIGHT else y1 - .76; f = -1.004; yb = gy + .38
add('Fuel_Gauge_Frame', [cuboid((f - .008, yb, 1.840), (.030, .49, .060)), cuboid((f - .004, yb, FL + .015), (.022, .49, .030))] + [cuboid((f - .004, yb + s * .230, 1.72), (.022, .030, .28)) for s in (-1, 1)], bevel=.002)
add('Fuel_Gauge_Slots', [cuboid((f - .024, yb + s * .15, 1.842), (.003, .085, .022)) for s in (-1, 1)], BLACK); add('Fuel_Gauge_Slot_Rims', [sweep([V((f - .024, yb + s * .15 + a, 1.842 + b)) for a, b in ((-.045, -.013), (.045, -.013), (.045, .013), (-.045, .013), (-.045, -.013))], .0025, 5) for s in (-1, 1)])
F = [cuboid((f - .003, gy + .48, 1.74), (.006, .135, .080))]
for y, r in ((gy + .48, .050), (gy + .33, .026), (gy + .25, .026)): F.append(turned([(r, .004), (r + .006, .004), (r + .006, .020), (r + .001, .022), (r - .002, .014)], (f, y, 1.74), -X_, 28))
F += [q for k in range(4) for q in (nut((f - .006, gy + .24 + .055 * k, 1.660), Z_, .012, .012), turned([(.009, .012), (.009, .034), (.012, .035), (.012, .046), (.004, .048)], (f - .006, gy + .24 + .055 * k, 1.660), Z_, 12))]
add('Fuel_Gauge_Fittings', F, CH); add('Fuel_Gauge_Needles', [cuboid((f - .0135, y + r * .25, 1.74 + r * .25), (.001, r * .9, .003), X_, (0, 1, 1)) for y, r in ((gy + .48, .050), (gy + .33, .026), (gy + .25, .026))], BLACK)
add('Fuel_Gauge_Block', [cuboid((f - .008, gy + .32, 1.638), (.034, .26, .040))] + [turned([(.013, 0), (.013, .016), (.010, .019)], (f - .025, gy + .24 + .055 * k, 1.636), -X_, 16) for k in range(4)], DARK)
add('Fuel_Leads', [sweep(even(bend([(f + .02, gy + .14, 1.70 + .022 * k), (f + .03, gy + .04 - .02 * k, 1.72 + .020 * k), (f + .07, gy - .06, 1.66 + .02 * k), (f + .12, gy - .20, 1.70)], .06), .02), .005, 6) for k in range(4)], BLACK); add('Fuel_Leads_Plug', [cuboid((f + .12, gy - .215, 1.70), (.07, .04, .06))], DARK, bevel=.004)
if EIGHT:
    y_ = TANKS[-1][1]; add('Fuel_Tool_Lid', [cuboid((-.875, y_ - .485, 1.868), (.366, .546, .012)), cuboid((-1.054, y_ - .485, 1.850), (.006, .546, .030))]); add('Fuel_Tool_Lock', [turned([(.020, 0), (.022, .002), (.022, .008), (.012, .010), (.010, .004)], (-1.050, y_ - .34, 1.800), -X_, 20)], CH)
v_ = (-.86, y1 - .62, 1.74) if EIGHT else (.93, (y0 + y1) / 2, 1.74); add('Fuel_Vessel', [turned([(.02, -.215), (.05, -.208), (.085, -.188), (.106, -.155), (.110, -.125), (.110, .125), (.106, .155), (.085, .188), (.05, .208), (.02, .215)], v_, Y_, 36)] + [turned([(.1115, a - .002), (.1135, a), (.1115, a + .002)], v_, Y_, 36) for a in (-.125, .125)] + [turned([(.115, a - .014), (.115, a + .014)], v_, Y_, 36) for a in (-.07, .07)] + [nut(V(v_) + Y_ * .212, Y_, .018, .018)], GREEN, 'Fuel_Vessel')
# round flanges with their bolts, body of the valve with a bonnet [2674]
yy = TANKS[-1][0], TANKS[-1][1]; F = []
for y in ((yy[1] - .82,) * EIGHT + (yy[1] - 1.12, yy[1] - 1.18, yy[0] + .10)): F += [turned([(.040, -.012), (.078, -.012), (.078, .012), (.040, .012)], (-.80, y, 1.70), Y_, 28)] + [q for p in ringed(V((-.80, y + .012, 1.70)), Y_, .060, 8, .39) for q in hexbolt(p, Y_, .008, .008)]
add('Fuel_Pipe_Flanges', F, GREEN, 'Fuel_Pipe_Flanges'); add('Fuel_Valve', [turned([(.040, -.105), (.056, -.100), (.056, -.080)] + [(.092 * math.cos(a), .092 * math.sin(a)) for a in (math.radians(-54 + 9 * k) for k in range(13))] + [(.056, .080), (.056, .100), (.040, .105)], (-.80, yy[1] - .98, 1.72), Y_, 36)], GREEN, 'Fuel_Valve')
add('Fuel_Pipe', [sweep(even(bend(line('Fuel_Pipe'), .001), .03), .042, 24)], GREEN, 'Fuel_Pipe'); add('Fuel_Valve_Bonnet', [turned([(.050, .06), (.050, .072), (.030, .076), (.026, .110), (.014, .112), (.014, .150)], (-.80, yy[1] - .98, 1.72), Z_, 24)] + [q for p in ringed(V((-.80, yy[1] - .98, 1.792)), Z_, .040, 6) for q in hexbolt(p, Z_, .006, .006)])
# ---- pump unit [2655, 2656, 2657]
for s in (-1, 1):
    c = V((s * .74, (D + E) / 2, 1.99)); add(f'Fuel_Reel_{s}', [turned([(.03, -.19), (.10, -.19), (.11, -.182), (.33, -.182), (.345, -.192), (.360, -.192), (.367, -.182), (.360, -.170), (.33, -.170), (.14, -.165), (.14, .165), (.33, .170), (.360, .170), (.367, .182), (.360, .192), (.345, .192), (.33, .182), (.11, .182), (.10, .19), (.03, .19)], c, X_, 56)] + [cuboid(c + X_ * (e * .187) + V((0, math.cos(a), math.sin(a))) * .22, (.008, .20, .022), X_, (0, math.cos(a), math.sin(a))) for e in (-1, 1) for a in (2 * math.pi * k / 6 + .52 for k in range(6))], GREEN, f'Fuel_Reel_{s}')
    turns = [(.20, -.158)] + [(.285 + .0305 * math.sin(math.pi * k / 8), -.155 + .062 * j + .00775 * k) for j in range(5) for k in range(9)] + [(.20, .158)]; add(f'Fuel_Reel_Hose_{s}', [turned(turns, c, X_, 48)], BLACK, f'Fuel_Reel_Hose_{s}')
    add(f'Fuel_Frame_Gussets_{s}', [([V((s * .985 + a, y + d * p, z - q)) for a in (0, .006) for p, q in ((0, 0), (.09, 0), (0, .09))], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]) for y, d in ((D, 1), (E, -1)) for z in (2.27,)] + [q for y in (D, E) for q in hexbolt((s * 1.024, y, FL + .025), X_ * s, .011, .009)] + [sweep([V((s * 1.0 + .026 * math.cos(t), y + .026 * math.sin(t), FL + .05)) for t in (2 * math.pi * j / 10 for j in range(11))], .0035, 5) for y in (D, E)])
F = [q for x in (-.31, .33) for z in (2.16, 2.40, 2.64, 2.82) for q in hexbolt((x, D + .018, z), -Y_, .006, .005)] + [turned([(.008, -.05), (.008, .05)], (-.325, D + .004, z), Z_, 10) for z in (2.26, 2.66)] + [cuboid((.01, D + .010, 2.852), (.70, .030, .014)), cuboid((.175, D + .006, 2.46), (.010, .010, .56))]
add('Fuel_Cabinet_Fittings', F); add('Fuel_Cabinet_Louvre', [cuboid((.01, D + .010, 2.785 + .012 * k), (.60, .022, .003), X_, (0, 1, -.6)) for k in range(4)], GREEN, 'Fuel_Cabinet_Louvre'); toggle('Fuel_Cabinet_Latch', (.27, D + .010, 2.52), -Y_, -Z_, GREEN, 1.1)
for x, z in ((-.90, 2.67), (-.78, 2.67), (.50, 2.59), (.74, 2.59)): toggle(f'Fuel_Latch_{x}', (x, D + .018, z), -Y_, -Z_, GREEN, .9)
for n in ('Fuel_Latches',): PARTS[n]['coarse'] = 1; DONE.add(n)
F = [turned([(.043, 0), (.052, 0), (.052, .012), (.047, .016), (.044, .008)], (x, D + .018, 2.25), -Y_, 28) for x in (-.60, -.47)]; add('Fuel_Pressure_Rims', F, CH); add('Fuel_Pressure_Needles', [cuboid((x + .010, D + .012, 2.262), (.036, .001, .003), (1, 0, 1), Y_) for x in (-.60, -.47)] , BLACK); add('Fuel_Pressure_Tag', [cuboid((-.535, D + .027, 2.335), (.13, .003, .030))], bpy.data.materials['Plate_White'])
F, B = [], []
for x in (-.17, .20):      # counter in a frame, cover of the meter with a ring of bolts, coupling below
    F += [cuboid((x, D + .055, 2.015 + s * .052), (.25, .014, .012)) for s in (-1, 1)] + [cuboid((x + s * .120, D + .055, 2.015), (.012, .014, .112)) for s in (-1, 1)] + [turned([(.060, 0), (.070, .003), (.098, .004), (.104, .010), (.098, .016), (.074, .018), (.070, .026), (.030, .032), (.004, .033)], (x, D + .102, 1.80), -Y_, 36)]; B += [q for p in ringed(V((x, D + .086, 1.80)), -Y_, .087, 10) for q in hexbolt(p, -Y_, .006, .006)]
    F += [turned([(.034, 0), (.040, .003), (.040, .030), (.030, .034)], (x, D + .20, 1.655), Z_, 20)]
add('Fuel_Meter_Covers', F); add('Fuel_Meter_Cover_Bolts', B, CH)
add('Fuel_Pump_Levers', [q for x in (-.32, .02) for q in (turned([(.016, 0), (.016, .020), (.008, .024)], (x, D + .10, 1.70), -Y_, 16), sweep([V((x, D + .08, 1.70)), V((x, D + .075, 1.80))], .006, 8), turned([(.004, -.016), (.012, -.012), (.014, 0), (.012, .012), (.004, .016)], (x, D + .075, 1.81), Z_, 14))], DARK)
add('Fuel_Pump_Pipes', [sweep(even(bend(p, .05), .02), r, 10) for p, r in (([(-.17, D + .20, 1.90), (-.17, D + .28, 1.93), (-.30, D + .30, 1.96), (-.42, D + .30, 2.10)], .018), ([(.20, D + .20, 1.90), (.20, D + .28, 1.93), (.36, D + .30, 1.96), (.44, D + .30, 2.10)], .018), ([(-.40, D + .06, 2.16), (-.40, D + .10, 1.90), (-.36, D + .12, 1.66)], .007), ([(-.44, D + .06, 2.16), (-.44, D + .12, 1.92), (-.38, D + .16, 1.64)], .007))], DARK)
# ---- everything else: rounder edges, more sides
for n, o in PARTS.items():
    if n in DONE: continue
    q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q, n)
    if o.type == 'CURVE': q.data.bevel_resolution += 2; continue
    b = [m for m in q.modifiers if m.type == 'BEVEL']; thin = min(o.dimensions)
    if b: b[0].segments = 3
    elif thin > .004 and len(o.data.polygons) < 400: edges(q, min(.002, thin * .3), 2)
    smooth(q, 35)
twice = [o.name for o in col.objects if re.search(r'^Fuel_.*_Fine(_[LR])?\.\d', o.name)]
if twice: sys.exit(f'names given twice: {twice}')
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); NEW = [o for o in col.objects if 'fine' in o and o.name.startswith('Fuel_')]
print('TANK new', sum(map(count, NEW)), 'in place of', sum(count(o) for o in PARTS.values() if 'coarse' in o), sorted(((count(o), o.name) for o in NEW), reverse=True)[:12])
