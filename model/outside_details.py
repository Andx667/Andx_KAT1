"""Small parts of the outside after refs/mns, "MAN 5to/1" (8303 to 8444) and the roof of a 7 t (5103 to 5125).
Run by build_kat1.py with its variables. Positions read from the photos against known lengths, about 3 cm off at most places."""


def plates(name, items, m=DARK, s=None):
    """flat shapes in one mesh: (corner points, thickness as a vector)"""
    v, f = [], []
    for pts, d in items:
        n = len(pts); k = len(v); v += [Vector(p) for p in pts] + [Vector(p) + Vector(d) for p in pts]
        f += [tuple(range(k, k + n)), tuple(range(k + n, k + 2 * n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    o = mesh(name, v, f, m); return small(o, s) if s else o


def wires(name, lines, r, m=DARK, s=.1, n=4):
    """thin bars, chains and loops in one mesh, n-sided"""
    v, f = [], []
    for pts in lines:
        P = [Vector(p) for p in pts]; k = len(v)
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); q = t.to_track_quat('Z', 'Y'); v += [p + q @ Vector((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), 0)) for j in range(n)]
        f += [(k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(k, k + n)), tuple(range(k + (len(P) - 1) * n, k + len(P) * n))]
    return small(mesh(name, v, f, m), s)


def eyes(name, places):
    """lashing eyes: diamond-shaped plate with a loop. (centre, along the board, outwards)"""
    P, W = [], []
    for c, a, d in places:
        c, a, d, u = Vector(c), Vector(a), Vector(d), Vector((0, 0, 1)); P.append(([c + a * x + u * z for x, z in ((-.030, -.010), (-.030, .010), (-.010, .034), (.010, .034), (.030, .010), (.030, -.010), (.010, -.034), (-.010, -.034))], d * .005))
        W.append([c + d * o + u * z for o, z in ((.004, .024), (.026, .016), (.030, 0), (.026, -.016), (.004, -.024))])
    plates(name, P, GREEN, .1); wires(name + '_Loops', W, .005, GREEN)


def latches(name, places):
    """cast lever with bracket, pin and chain. (pivot, direction of the lever along the board, outwards)"""
    P, W, B = [], [], []
    for c, a, d in places:
        c, a, d, u = Vector(c), Vector(a), Vector(d), Vector((0, 0, 1)); q = lambda x, z, o=0: c + a * x + u * z + d * o
        P += [([q(-.030, -.055), q(.085, -.055), q(.085, -.022), q(.045, -.005), q(.030, .055), q(.005, .060), q(-.015, .040), q(-.030, .010)], d * .007),
              ([q(-.045, -.012, .012), q(.0, -.024, .012), q(.050, -.016, .012), q(.215, .010, .012), q(.215, .026, .012), q(.060, .022, .012), q(0, .024, .012), q(-.045, .012, .012)], d * .014)]
        W += [[q(.075, .010, .032), q(.075, -.050, .032), q(.088, -.075, .020), q(.070, -.110, .014)], [q(.070, -.110, .014), q(.045, -.125, .012), q(.015, -.095, .012), q(.008, -.045, .012)]]; B += [(q(0, 0, .02), d), (q(.018, .042, .004), d), (q(-.012, -.040, .004), d), (q(.040, -.040, .004), d)]
    plates(name, P, GREEN, .2); wires(name + '_Chains', W, .0045); studs(name + '_Bolts', B, .013, .012)


# ---- boards: eyes for the ropes above, for loads below, latches at both ends, hinges
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; hin, pins = [], []; d = (s, 0, 0)
    for i in range(T['panels']):
        a = BF - .06 - i * L; y0, y1 = a - L + .05, a - .03; W = y1 - y0
        up = [((s * 1.214, y0 + W * (k + .5) / 7, 2.02), (0, 1, 0), d) for k in range(7)]; low = [((s * 1.214, y0 + W * (k + .5) / 7, 1.70), (0, 1, 0), d) for k in range(1, 6)]
        lat = [((s * 1.214, y0 + .075, 1.71), (0, 1, 0), d), ((s * 1.214, y1 - .075, 1.71), (0, -1, 0), d)]
        for k in (.12, .5, .88): y = y0 + W * k; hin += [((s * 1.236, s * 1.262), (y - .012, y + .075), (1.455, 1.468)), ((s * 1.236, s * 1.272), (y - .012, y - .004), (1.455, 1.505)), ((s * 1.236, s * 1.272), (y + .067, y + .075), (1.455, 1.505))]; pins.append([(s * 1.257, y - .055, 1.490), (s * 1.257, y + .085, 1.490)])
        eyes(f'Board_Eyes_{n}{i}', up + low); latches(f'Board_Latches_{n}{i}', lat)      # one mesh per board, which moves on its own
    boxes('Board_Hinge_Forks_' + n, hin, GREEN, .1); wires('Board_Hinge_Pins_' + n, pins, .014, n=8)
YG = BR - .017; eyes('Gate_Hooks', [((x, YG, 1.68), (1, 0, 0), (0, -1, 0)) for x in (-.80, -.62, -.21, 0, .21, .62, .80)]); latches('Gate_Latches', [((s * 1.08, YG, 1.70), (-s, 0, 0), (0, -1, 0)) for s in (-1, 1)])
# ---- roof: lid of the hatch, grille, louvres, torsion bar of the engine lid with its levers (5104, 5105, 5107, 5124)
G0, G1 = F - .16, F + .20
boxes('Roof_Grille_Frame', [((-.31, .31), (G0, G0 + .035), (2.79, 2.825)), ((-.31, .31), (G1 - .035, G1), (2.79, 2.825)), ((-.31, -.265), (G0 + .035, G1 - .035), (2.79, 2.825)), ((.265, .31), (G0 + .035, G1 - .035), (2.79, 2.825))], GREEN, .3); boxes('Roof_Grille_Hole', [((-.265, .265), (G0 + .035, G1 - .035), (2.795, 2.802))], BLACK, .3)
boxes('Roof_Grille_Bars', [((-.265 + i * .0312 - .003, -.265 + i * .0312 + .003), (G0 + .035, G1 - .035), (2.813, 2.819)) for i in range(1, 17)] + [((-.265, .265), (G0 + .035 + i * .029 - .003, G0 + .035 + i * .029 + .003), (2.815, 2.821)) for i in range(1, 10)], GREEN, .11)
studs('Roof_Grille_Bolts', [((x, y, 2.825), (0, 0, 1)) for x in (-.288, .288) for y in (G0 + .018, G1 - .018)], .012, .008)
v, f, hole = [], [], []
for x in (-.16, .13):
    for i in range(17):      # pressed louvres: open to the rear, black slot
        y = F - .27 - i * .037; k = len(v); w = .045; v += [(x - w, y, 2.8005), (x + w, y, 2.8005), (x + w * .8, y - .012, 2.810), (x - w * .8, y - .012, 2.810), (x + w * .8, y - .024, 2.811), (x - w * .8, y - .024, 2.811)]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4, k + 5)]; hole.append(((x - w * .8, x + w * .8), (y - .034, y - .020), (2.795, 2.8025)))
small(mesh('Roof_Louvres', v, f, GREEN), .11); boxes('Roof_Louvre_Slots', hole, BLACK, .3)
RB = F + .27; tube('Roof_Bar', [(-1.02, RB, 2.85), (.72, RB, 2.85)], .016, GREEN, res=1)['size'] = .3; lathe('Roof_Bar_End', [(.034, -1.05), (.034, -.88)], (0, RB, 2.85), GREEN, 14)['size'] = .11
plates('Roof_Bar_Feet', [([(x, RB - .075, z), (x, RB + .075, z), (x, RB + .028, 2.862), (x, RB, 2.878), (x, RB - .028, 2.862)], (.022, 0, 0)) for x, z in ((-.86, 2.745), (-.30, 2.795), (.33, 2.795), (.66, 2.79))], GREEN, .11)
boxes('Roof_Bar_Soles', [((x - .035, x + .057), (RB - .085, RB + .085), (z, z + .010)) for x, z in ((-.30, 2.798), (.33, 2.798))], GREEN, .11)
plates('Roof_Lever', [([(-1.03, RB + .02, 2.80), (-1.03, RB - .06, 2.72), (-1.03, F - .20, 2.71), (-1.03, F - .16, 2.735), (-1.03, RB - .10, 2.79), (-1.03, RB - .02, 2.87)], (.09, .0, .02))], GREEN, .11); studs('Roof_Lever_Bolts', [((-1.045, y, 2.725), (-.25, 0, 1)) for y in (F - .15, F - .02, F + .10)], .013, .012, s=.05)
plates('Roof_Catch', [([(.62, F - .05, 2.80), (.62, F - .05, 2.83), (.62, F - .20, 2.825), (.62, F - .22, 2.80), (.62, F - .20, 2.805)], (.018, 0, 0))], DARK, .05)
# ---- cab: hinges of the doors (8331), cage on the indicators (8321), kerb mirror (8332), handles
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; leaf = []
    for z in (1.93, 1.32):
        X = s * sx(z); YH = CF - .062; leaf.append(([(X, YH, z - .048), (X, YH, z + .048), (X, YH - .075, z + .048), (X, YH - .118, z + .012), (X, YH - .118, z - .012), (X, YH - .075, z - .048)], (s * .008, 0, 0)))
        studs(f'Door_Hinge_Bolts_{int(z * 100)}_{n}', [((X + s * .008, YH + a, z + b), (s, 0, 0)) for a, b in ((-.035, .030), (-.035, -.030), (-.095, 0))], .009, .003)
    plates('Door_Hinge_' + n, leaf, GREEN, .1); boxes('Cab_Hinges_Front_' + n, [tuple(((s * sx(z), s * (sx(z) + .008)), (CF - .060, CF - .008), (z - .048, z + .048))) for z in (1.93, 1.32)], GREEN, .1); wires('Cab_Hinge_Pins_' + n, [[(s * (sx(z) + .009), CF - .061, z - .050), (s * (sx(z) + .009), CF - .061, z + .050)] for z in (1.93, 1.32)], .010, GREEN, n=6)
    YI, ZI = CF + .005, 1.44; wires('Indicator_Cage_' + n, [[(s * 1.200, YI + a * .046, ZI + b * .046), (s * 1.248, YI + a * .042, ZI + b * .042), (s * 1.270, YI, ZI), (s * 1.248, YI - a * .042, ZI - b * .042), (s * 1.200, YI - a * .046, ZI - b * .046)] for a, b in ((.7, .7), (.7, -.7))], .0045, GREEN)
    # ends of the steel ropes that carry the step
    wires('Cab_Step_Ferrules_' + n, [[(s * (1.20 + .02 * k), F + y, z0), (s * (1.20 + .02 * k), F + y, z1)] for y in (.90, 1.14) for k, z0, z1 in ((0, .93, .875), (1, .73, .67))], .014, n=6)
prism('Kerb_Mirror', [(1.165, 2.600), (1.345, 2.545), (1.350, 2.560), (1.340, 2.580), (1.175, 2.625)], 'y', F + .47, F + .75, GREEN, .006)['size'] = .3; plates('Kerb_Mirror_Glass', [([(1.172, F + .49, 2.5965), (1.338, F + .49, 2.546), (1.338, F + .73, 2.546), (1.172, F + .73, 2.5965)], (0, 0, -.002))], GLASS, .11)
wires('Kerb_Mirror_Arm', [[(1.13, F + .61, 2.655), (1.215, F + .61, 2.665), (1.235, F + .61, 2.600)]], .009, n=6)
# ---- right side: filler neck of the tank (8337), step below the tank (8342), box of the wheel chocks (8349)
o = lathe('Tank_Filler', [(.052, -.10), (.052, .015), (.080, .018), (.082, .040), (.070, .050), (.0, .055)], (0, 0, 0), BLACK, 24, 'z'); FIL = Vector((1.10, F - 1.12, 1.76)); o.data.transform(Matrix.Translation(FIL) @ Vector((.62, -.25, .75)).to_track_quat('Z', 'Y').to_matrix().to_4x4())
boxes('Tank_Filler_Lug', [((1.17, 1.215), (F - 1.09, F - 1.01), (1.755, 1.763))], BLACK, .1); wires('Tank_Filler_Chain', [[tuple(FIL + Vector((.62, -.25, .75)).normalized() * .057), (1.185, F - 1.15, 1.775), (1.215, F - 1.15, 1.72), (1.255, F - 1.15, 1.66), (1.266, F - 1.13, 1.56), (1.262, F - 1.08, 1.655)]], .004)
boxes('Tank_Step', [((1.10, 1.21), (F - 1.05, F - .78), (.765, .790))] + [((1.13, 1.17), (y, y + .035), (.785, .92)) for y in (F - 1.02, F - .85)], DARK, .1); wires('Tank_Step_Teeth', [[(x, F - 1.05, .793), (x, F - .78, .793)] for x in (1.105, 1.205)], .006)
box('Chock_Box', (.82, 1.14), (.24, .54), (1.00, 1.22), GREEN, .01); prism('Chock_Lid', [(.78, 1.20), (1.18, 1.20), (1.19, 1.23), (1.10, 1.36), (1.06, 1.375), (.84, 1.375), (.78, 1.33)], 'y', .20, .58, GREEN, .008)
SL = lambda t, o=0: (1.19 - .09 * t + .822 * o, 1.23 + .13 * t + .569 * o)      # up the slanted front of the lid
for e in (.30, .48): plates(f'Chock_Hole_{e}', [([(SL(t, .001)[0], y, SL(t, .001)[1]) for t, y in ((.25, e - .025), (.25, e + .025), (.45, e + .040), (.75, e + .040), (.90, e + .020), (.90, e - .020), (.75, e - .040), (.45, e - .040))], (.0016, 0, .0012))], BLACK, .11)
plates('Chock_Strap', [([(SL(0, .003)[0], .375, SL(0, .003)[1]), (SL(0, .003)[0], .405, SL(0, .003)[1]), (SL(1, .003)[0], .405, SL(1, .003)[1]), (SL(1, .003)[0], .375, SL(1, .003)[1])], (.004, 0, .003)), ([(1.196, .375, 1.23), (1.196, .405, 1.23), (1.150, .405, 1.04), (1.150, .375, 1.04)], (.005, 0, 0)), ([(SL(.62, .006)[0], .29, SL(.62, .006)[1]), (SL(.62, .006)[0], .49, SL(.62, .006)[1]), (SL(.78, .006)[0], .49, SL(.78, .006)[1]), (SL(.78, .006)[0], .29, SL(.78, .006)[1])], (.004, 0, .003))], GREEN, .11)
wires('Chock_Chain', [[(1.200, .39, 1.22), (1.210, .39, 1.12), (1.195, .40, .98)]], .007)
if EIGHT:      # behind the box instead of ahead of it (10to 2, 5345 to 5347)
    for o in col.objects:
        if o.name.startswith('Chock_'): o.matrix_world = Matrix.Translation((0, -2.14, 0)) @ o.matrix_world
# ---- left side: folding step with a mesh below the battery box (8424)
Y0, Y1 = F - 1.17, F - .83; boxes('Battery_Step', [((-1.205, -1.170), (y, y + .030), (.665, .935)) for y in (Y0, Y1 - .030)] + [((-1.210, -1.120), (Y0 + .03, Y1 - .03), (.675, .715)), ((-.96, -.93), (Y0, Y1), (.90, .93))], DARK, .2)
wires('Battery_Step_Mesh', [[(-1.13, y, .71), (-1.00, y, .93)] for y in [Y0 + .045 + i * .042 for i in range(7)]] + [[(-1.13 + .13 * t, Y0 + .03, .71 + .22 * t), (-1.13 + .13 * t, Y1 - .03, .71 + .22 * t)] for t in (.15, .38, .61, .84)], .0035)
# ---- jerrycans: one on the right (8372), two on the left (8411), each with a carrier and a band
def can(name, s, y):
    """20 litres, narrow side outwards"""
    X = s * 1.175; Z0, Z1 = .945, 1.395; q = fillet([(y - .080, Z0), (y + .080, Z0), (y + .080, Z1 - .06), (y + .050, Z1), (y - .050, Z1), (y - .080, Z1 - .06)], .022, 2)
    prism('Can_' + name, q, 'x', s * .845, X - s * .012, GREEN, .008); boxes('Can_Ribs_' + name, [((X - s * .014, X), (y + a, y + b), (Z0 + .02, Z0 + .29)) for a, b in ((-.078, -.050), (-.013, .013), (.050, .078))] + [((X - s * .014, X), (y - .078, y + .078), z) for z in ((Z0 + .015, Z0 + .05), (Z0 + .27, Z0 + .30))], GREEN, .1)
    lathe('Can_Cap_' + name, [(.036, X - s * .02), (.036, X + s * .012), (.028, X + s * .018)], (0, y - .02, Z1 - .075), GREEN, 14)['size'] = .1; boxes('Can_Lever_' + name, [((X + s * .010, X + s * .020), (y - .033, y - .007), (Z1 - .15, Z1 - .06))], GREEN, .1)


for k, y in enumerate(pick([-3.56], [-3.56 + DR], [RA - 1.225, RA - 1.40])): can(f'R{k}', 1, y)
if TYPE == '5t': can('L0', -1, -3.22); can('L1', -1, -3.395)      # none on the left of 7 t and 10 t (ulrich7, 114; ulrich10, 000)
for n, s, a, b in (('R', 1, *pick((-3.655, -3.465), (-3.655 + DR, -3.465 + DR), (RA - 1.495, RA - 1.130))), ('L', -1, -3.490, -3.125))[:pick(2, 1, 1)]:
    boxes('Can_Carrier_' + n, [((s * .60, s * 1.02), (y, y + .006), (.93, 1.33)) for y in (a, b - .006)] + [((s * .60, s * 1.02), (a, b), (.925, .935)), ((s * .60, s * .61), (a, b), (.93, 1.33))], DARK, .3)
    boxes('Can_Band_' + n, [((s * 1.180, s * 1.190), (a - .012, b + .012), (1.19, 1.235)), ((s * 1.00, s * 1.190), (a - .012, a - .004), (1.19, 1.235)), ((s * 1.00, s * 1.190), (b + .004, b + .012), (1.19, 1.235)), ((s * 1.10, s * 1.13), (a - .030, a - .012), (1.15, 1.20))], DARK, .11)
if TYPE == '5t': plates('Spade', [([(-1.10, -3.30, .92), (-.90, -3.30, .92), (-.90, -3.30, .72), (-1.00, -3.30, .64), (-1.10, -3.30, .72)], (0, .006, 0))], DARK, .2); boxes('Spade_Clamp', [((-1.05, -.95), (-3.33, -3.27), (.90, .93))], DARK, .1)
# ---- rear: small convoy lamps beside the rear lights (8400), rubber stops for the open tailgate (8390)
for s in (-1, 1):
    n = 'L' if s < 0 else 'R'; X = s * .785; lathe('Convoy_Lamp_' + n, [(.022, .11), (.036, .09), (.036, .035), (.028, .025)], (X, BR, 1.355), GREEN, 16, 'y')['size'] = .1; lathe('Convoy_Lens_' + n, [(.014, .026), (.014, .021), (.004, .019)], (X, BR, 1.355), RED, 10, 'y')['size'] = .05
    lathe('Reflector_Ring_' + n, [(.045, .020), (.056, .020), (.056, .062), (.045, .062)], (s * 1.12, BR, 1.265), BLACK, 20, 'y', False)['size'] = .1
    plates('Gate_Stop_'.replace('Gate', 'Rear') + n, [([(s * .40, BR + .20, 1.42), (s * .40, BR + .08, 1.42), (s * .40, BR + .08, 1.31), (s * .40, BR + .13, 1.30)], (s * .06, 0, 0))], GREEN, .1); lathe('Rear_Stop_Rubber_' + n, [(.026, .058), (.030, .066), (.030, .09)], (s * .43, BR, 1.335), BLACK, 14, 'y')['size'] = .1
# towing hook: open ring with side plates (8386, 8390)
tube('Tow_Hook_Rear', bend([(0, YR - .10, 1.215), (0, YR - .235, 1.225), (0, YR - .305, 1.10), (0, YR - .235, .985), (0, YR - .10, 1.00)], .07), .034, GREEN, res=2); plates('Tow_Hook_Wings', [([(s * .055, YR - .13, 1.20), (s * .15, YR - .13, 1.19), (s * .155, YR - .13, 1.09), (s * .09, YR - .13, 1.02), (s * .055, YR - .13, 1.03)], (0, -.035, 0)) for s in (-1, 1)], GREEN, .2)
tube('Tow_Lever', bend([(-.10, YR - .07, 1.255), (-.10, YR - .15, 1.275), (.10, YR - .15, 1.275), (.10, YR - .07, 1.255)], .03), .011, GREEN, res=1)
