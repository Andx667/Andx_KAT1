"""Inside of the FM2 cabin as workshop of the repair truck. No photo of a real one was found, so all of it is our own design: common workshop equipment on the places of the radio cabin, whose colliders (FURNITURE in export_shelter.py) and seats it shares.
Run by shelter.py (build_kat1.py -- workshop) with its variables. Floor, rails, lamps and cables under the roof come from shelter_room.py. Everything is called Room_...
From the door: left drawer cabinet with tool board, shelf with bins; right gas bottles, compressor below shelves, shelf with parts; benches along the front wall (vice) and on the right (drill press, grinder)."""
src = open(os.path.join(HERE, 'shelter_room.py'), encoding='utf8').read(); exec(compile(src.split("def unit(kind")[0], 'shelter_room.py', 'exec'))
RED_ = mat('Signal_Red', (.35, .02, .015), .5); BRASS = mat('Gun_Brass', (.45, .30, .10), .4); DZ = F0 + .74; TOP = F0 + 1.80
ACC, TURN = {}, {}      # flat pieces and turned parts per material, one mesh each


def frame(o, eu, ev): return V(o), eu, ev, eu.cross(ev)
def slab(m, F, pts, d0, d1, turn=0., to=(0, 0)):
    """outline in the plane of F, from depth d0 to d1, turned and moved in the plane first"""
    c, s = math.cos(turn), math.sin(turn); q = [(to[0] + x * c - y * s, to[1] + x * s + y * c) for x, y in pts]; v, f = ACC.setdefault(m.name, (m, [], []))[1:]; k, n = len(v), len(q)
    v += [F[0] + F[1] * x + F[2] * y + F[3] * d for d in (d0, d1) for x, y in q]; f += [tuple(range(k, k + n)), tuple(range(k + n, k + 2 * n))] + [(k + i, k + (i + 1) % n, k + (i + 1) % n + n, k + i + n) for i in range(n)]
def turned(m, prof, items, n=14, s=.06): TURN.setdefault((m.name, tuple(prof), n, s), (m, []))[1].extend(items)
def blk(m, x, y, z): slab(m, (V((0, 0, 0)), X_, Y_, Z_), [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z[0], z[1])
arc = lambda c, r, a0, a1, n=8: [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
ring_ = lambda c, d, r, n=28: [V(c) + (lambda q: q @ V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0)))(V(d).to_track_quat('Z', 'Y')) for i in range(n + 1)]


# ---- tools, hanging down from a hook at (u, v)
def spanner(F, u, v, L, r=.0):
    r = r or L * .085; w = r * .42
    slab(STEEL, F, [(.5 * r, .1 * r), (.5 * r, -.87 * r)] + arc((0, 0), r, -60, 65) + arc((0, L), r, -65, 60) + [(.5 * r, L + .87 * r), (.5 * r, L - .1 * r), (-.5 * r, L - .1 * r), (-.5 * r, L + .87 * r)] + arc((0, L), r, 120, 245) + arc((0, 0), r, 115, 240) + [(-.5 * r, -.87 * r), (-.5 * r, .1 * r)], .008, .008 + w, 0, (u, v - L)); hook(F, u, v - L * .30, r)
def hook(F, u, v, r=.008): slab(ALU, F, [(-r, 0), (r, 0), (r, .004), (-r, .004)], 0, .022, 0, (u, v))
def hammer(F, u, v, k=1.):
    slab(OAK, F, fillet([(-.011 * k, 0), (.011 * k, 0), (.009 * k, .30 * k), (-.009 * k, .30 * k)], .005, 2), .012, .030, 0, (u, v - .30 * k)); slab(STEEL, F, [(-.055 * k, -.014 * k), (.03 * k, -.014 * k), (.06 * k, .004 * k), (.06 * k, .012 * k), (.03 * k, .016 * k), (-.055 * k, .016 * k)], .006, .038, 0, (u, v)); hook(F, u, v - .020 * k, .022)
def driver(F, u, v, L, m, r=.013):
    p = F[0] + F[1] * u + F[2] * v + F[3] * .02; turned(m, [(.7, 0), (1, .4), (.95, 3.6), (1, 6), (.6, 7.2), (.32, 7.6)], [(p, -F[2], r)], 8); turned(STEEL, [(1, 0), (1, L / .0035)], [(p - F[2] * r * 7, -F[2], .0035)], 6); hook(F, u, v - r * 7.4, .014)
def pliers(F, u, v, m, k=1.):
    for s in (-1, 1):
        slab(m, F, [(s * a * k, b * k) for a, b in ((.004, 0), (.016, -.012), (.034, -.07), (.028, -.135), (.017, -.135), (.021, -.07), (.004, -.022))], .010, .024, 0, (u, v)); slab(STEEL, F, [(s * a * k, b * k) for a, b in ((.001, -.012), (.018, -.006), (.017, .018), (.006, .058), (.001, .058))], .011, .021, 0, (u, v))
    turned(STEEL, [(1, 0), (1, 1.2)], [(F[0] + F[1] * u + F[2] * v + F[3] * .018, F[3], .008 * k)], 8); hook(F, u, v - .018 * k, .02)
def saw(F, u, v):
    slab(STEEL, F, [(0, 0), (.33, 0), (.33, -.095), (.318, -.095), (.318, -.012), (.012, -.012), (.012, -.095), (0, -.095)], .012, .020, 0, (u, v)); slab(ALU, F, [(.004, -.088), (.33, -.088), (.33, -.100), (.004, -.100)], .015, .0165, 0, (u, v)); slab(RED_, F, fillet([(.33, .004), (.40, -.012), (.425, -.10), (.39, -.108), (.33, -.09)], .012, 2), .006, .028, 0, (u, v)); hook(F, u + .16, v - .014, .02)
def pipewrench(F, u, v, k=1.):
    slab(RED_, F, [(-.016 * k, 0), (.016 * k, 0), (.014 * k, .24 * k), (.030 * k, .29 * k), (-.022 * k, .29 * k), (-.014 * k, .24 * k)], .010, .028, 0, (u, v - .36 * k)); slab(STEEL, F, [(-.028 * k, .25 * k), (-.014 * k, .25 * k), (-.014 * k, .335 * k), (.036 * k, .335 * k), (.036 * k, .362 * k), (-.012 * k, .368 * k), (-.028 * k, .35 * k)], .012, .026, 0, (u, v - .36 * k)); slab(STEEL, F, [(-.01 * k, .288 * k), (.036 * k, .288 * k), (.036 * k, .306 * k), (-.01 * k, .306 * k)], .010, .028, 0, (u, v - .36 * k)); hook(F, u, v - .10 * k, .02)
def file_(F, u, v, L=.22): slab(OAK, F, fillet([(-.012, 0), (.012, 0), (.010, .10), (-.010, .10)], .006, 2), .008, .028, 0, (u, v - .10)); slab(STEEL, F, [(-.009, 0), (.009, 0), (.011, -L), (-.011, -L)], .015, .020, 0, (u, v - .10)); hook(F, u, v - .102, .016)
def board(name, F, w, h):
    """perforated board in a frame"""
    slab(GREEN, F, [(0, 0), (w, 0), (w, h), (0, h)], -.012, 0); studs('Room_Holes_' + name, [(F[0] + F[1] * (.03 + i * .04) + F[2] * (.03 + j * .04), F[3]) for i in range(int((w - .03) / .04)) for j in range(int((h - .03) / .04))], .0045, .0012, BLACK, 6, .02)
    for a, b, c, d in ((0, 0, w, .012), (0, h - .012, w, h), (0, 0, .012, h), (w - .012, 0, w, h)): slab(ALU, F, [(a, b), (c, b), (c, d), (a, d)], 0, .005)


# ---- shelves
def shelf(s, y0, y1, zs, x=.60, deep=.42, m=OLIVE):
    sp = lambda a, b: tuple(sorted((s * a, s * b)))
    for a in (x, x + deep):
        for b in (y0, y1 - .035): blk(GREEN, sp(a, a + .035), (b, b + .035), (F0, TOP))
    for z in zs: blk(m, sp(x + .004, x + deep + .02), (y0 + .004, y1 - .004), (F0 + z - .018, F0 + z)); blk(m, sp(x + .002, x + .016), (y0 + .035, y1 - .035), (F0 + z - .040, F0 + z - .001))
def label(tag, s, x, y, z, w=.075): picture(f'tag{tag}', V((s * x, y + (w / 2 if s > 0 else -w / 2), z)), Y_ * -s, Z_, w, w * 90 / 340)
def case(s, y0, y1, z0, h, tag, m=OLIVE, x=.625):
    """transport box: ribs, catches, handle"""
    sp = lambda a, b: tuple(sorted((s * a, s * b))); blk(m, sp(x, x + .36), (y0, y1), (z0, z0 + h)); w = y1 - y0
    for a in (.10, .84): blk(m, sp(x - .010, x), (y0 + .01, y1 - .01), (z0 + h * a, z0 + h * (a + .05)))
    blk(PADS, sp(x - .004, x + .002), (y0, y1), (z0 + h * .70, z0 + h * .715))
    for a in (.14, .78): blk(ALU, sp(x - .016, x), (y0 + w * a, y0 + w * (a + .08)), (z0 + h * .60, z0 + h * .82))
    blk(PADS, sp(x - .034, x - .024), (y0 + w * .38, y0 + w * .62), (z0 + h * .50, z0 + h * .56)); [blk(PADS, sp(x - .030, x), (y0 + w * a, y0 + w * a + .012), (z0 + h * .48, z0 + h * .58)) for a in (.38, .59)]; label(tag, s, x + .001 - .003, (y0 + y1) / 2, z0 + h * .28, .10)
def bin_(s, y0, w, z, h, m, fill, x=.625, d=.26):
    """open box for small parts, its front lower than its back"""
    e = .004; F = frame((s * x, y0, z), X_ * s, Z_); q = [(0, 0), (d, 0), (d, h), (.075, h), (.02, h * .52), (0, h * .52)]; n = F[3].y
    for a in (0, w - e): slab(m, F, q, n * a, n * (a + e))
    sp = lambda a, b: tuple(sorted((s * (x + a), s * (x + b)))); blk(m, sp(0, d), (y0, y0 + w), (z, z + e)); blk(m, sp(d - e, d), (y0, y0 + w), (z, z + h)); blk(m, sp(0, e), (y0, y0 + w), (z, z + h * .5)); blk(m, sp(-.006, e), (y0 + .012, y0 + w - .012), (z + h * .46, z + h * .52))
    label(12 + fill % 10, s, x - .0015, y0 + w / 2, z + h * .14, min(.075, w - .03)); r = random.Random(fill)
    turned((STEEL, BRASS, PADS)[fill % 3], [(.0, 0), (1, 0), (1, .9), (0, .9)], [(V((s * (x + .02 + r.random() * (d - .06)), y0 + .016 + r.random() * (w - .032), z + h * (.28 + .16 * r.random()))), V((r.random() - .5, r.random() - .5, .7)), .011 + .005 * r.random()) for _ in range(26)], 6, .03)


import random
# ---- left, next to the door: drawer cabinet, tool chest on it, tool board on the wall behind
a0, a1 = Y0 + .17, Y0 + .80; zc = F0 + .98; blk(GREEN, (-IX + .01, -.635), (a0, a1), (F0 + .05, zc)); blk(PADS, (-IX + .03, -.66), (a0 + .02, a1 - .02), (F0, F0 + .05)); box('Room_Cabinet_Top', (-IX, -.605), (a0 - .005, a1 + .005), (zc, zc + .024), OAK, .004); z = F0 + .065
for i, h in enumerate((.17, .15, .13, .11, .09, .09, .075, .075)):
    blk(GREEN, (-.638, -.620), (a0 + .012, a1 - .012), (z, z + h - .007)); blk(ALU, (-.622, -.606), (a0 + .03, a1 - .03), (z + h - .030, z + h - .012)); blk(PADS, (-.6195, -.6185), (a0 + .03, a1 - .03), (z + h - .040, z + h - .031)); label(22 + i, -1, .6185, a0 + .12, z + .012 if h > .08 else z + .008, .08); z += h
turned(STEEL, [(1, 0), (1, .6), (.7, .7)], [(V((-.620, a1 - .06, zc - .05)), X_, .010)], 12)
z = zc + .024; blk(RED_, (-.96, -.68), (a0 + .06, a0 + .50), (z, z + .15)); [slab(RED_, frame((-.82, a0 + .06, z + .15), X_ * s, Z_), [(.0, .0), (.14, 0), (.14, .035), (.20, .060), (.20, .085), (.06, .055), (0, .05)], *sorted((0 if s < 0 else -.44, .44 if s < 0 else 0))) for s in (-1, 1)]; tube('Room_Chest_Handle', bend([(-.70, a0 + .12, z + .15), (-.655, a0 + .12, z + .24), (-.655, a0 + .44, z + .24), (-.70, a0 + .44, z + .15)], .03), .008, STEEL)
turned(DARK, [(1, 0), (1, 9.), (.5, 9.6), (.35, 9.6), (.35, 11)], [(V((-.72, a0 + .57, z + .026)), V((-1, -.12, 0)), .024)], 16, .2)      # grease gun
B1 = frame((-IX + .022, a0, F0 + 1.24), Y_, Z_); board('L', B1, a1 - a0, .54)
for i in range(9): spanner(B1, .045 + i * .042, .50, .30 - i * .021)
pipewrench(B1, .47, .50); pipewrench(B1, .55, .50, .8); [driver(B1, .04 + i * .034, .16, .07, (RED_, YELLOW, BLUE)[i % 3], .010) for i in range(10)]
# ---- left, behind it: shelf with bins, larger ones below, belts on the post
b0, b1 = Y0 + .82, Y0 + 1.46; Zs = (.10, .42, .70, .94, 1.16, 1.38, 1.60); shelf(-1, b0, b1, Zs); k = 0
for i, z in enumerate(Zs):
    h = (.27, .23, .185, .165, .165, .165, .165)[i]; n = (2, 3, 4, 5, 5, 5, 5)[i]; w = (b1 - b0 - .08) / n
    for j in range(n): bin_(-1, b0 + .04 + j * w, w - .006, F0 + z, h * .92, (BLUE, CREAM, RED_, OLIVE)[(i * 2 + j // 2) % 4] if i > 1 else OLIVE, k); k += 1
# ---- right, next to the door: gas bottles with regulators, chains, hoses and burner
c0 = Y0 + .17; blk(OLIVE, (.61, IX), (c0, c0 + .42), (F0, F0 + .02)); XG = .80
for i, (m, h) in enumerate(((BLUE, 1.32), (CLOTH, 1.18))):
    y = c0 + .115 + i * .205; lathe(f'Room_Gas_{i}', [(.0, 0), (.090, 0), (.098, .012), (.098, h), (.090, h + .055), (.062, h + .095), (.034, h + .115), (.034, h + .15), (0, h + .15)], (XG, y, F0 + .02), m, 28, 'z', False); p = V((XG, y, F0 + h + .17)); turned(BRASS, [(1, 0), (1, 2.6), (.6, 2.7), (.6, 3.4)], [(p, Z_, .016), (p + Z_ * .022, -X_, .012), (p - X_ * .05 + Z_ * .022, -X_, .024)], 12); turned(BLACK, [(1.2, 0), (1.2, .5), (.4, .7)], [(p + Z_ * .054, Z_, .022)], 10)
    for e in (-1, 1): q = p + V((-.085, e * .030, .055)); turned(BRASS, [(1, 0), (1, .5)], [(q, V((-1, 0, .25)), .024)], 18); turned(WHITE, [(.86, 0), (.86, .06), (0, .06)], [(q + V((-.0125, 0, .003)), V((-1, 0, .25)), .024)], 18)
    tube(f'Room_Gas_Hose_{i}', cable(p + V((-.09, 0, .02)), V((-1, 0, -1)), V((.70, c0 + .30 + i * .03, F0 + .74)), V((-1, 0, 0)), .28, .10, 18), .0075, BLUE if not i else RED_)
    label(30 + i, 1, XG - .099, y, F0 + .92, .085)
wires('Room_Gas_Hoses', [[V((.675 + .012 * j + .004 * math.sin(3 * a), c0 + .22 + (.125 + .008 * j) * math.cos(a), F0 + .62 + (.16 + .010 * j) * math.sin(a))) for a in (2 * math.pi * i / 26 for i in range(27))] for j in range(4)], .0075, RED_, .5, 7); wires('Room_Gas_Hoses_2', [[V((.668 + .012 * j, c0 + .22 + (.108 + .006 * j) * math.cos(a), F0 + .62 + (.142 + .008 * j) * math.sin(a))) for a in (2 * math.pi * i / 26 for i in range(27))] for j in range(3)], .0075, BLUE, .5, 7)
for z in (.42, 1.02): blk(DARK, (.695, .701), (c0 + .02, c0 + .42), (F0 + z, F0 + z + .035)); blk(DARK, (.70, IX), (c0 + .008, c0 + .014), (F0 + z, F0 + z + .035)); blk(DARK, (.70, IX), (c0 + .425, c0 + .431), (F0 + z, F0 + z + .035))
# ---- right, middle: compressor on the floor, shelves above with cans and oil
d0, d1 = Y0 + .62, Y0 + 1.32; shelf(1, d0, d1, (.80, 1.30)); yc = (d0 + d1) / 2
lathe('Room_Compressor_Tank', [(0, -.29), (.07, -.285), (.115, -.265), (.135, -.23), (.135, .23), (.115, .265), (.07, .285), (0, .29)], (.80, yc, F0 + .23), RED_, 32, 'y', False); rb('Compressor_Feet', [((a, a + .03), (yc + b, yc + b + .035), (F0, F0 + .16)) for a in (.70, .87) for b in (-.21, .175)], DARK, .5); blk(DARK, (.70, .90), (yc - .22, yc + .22), (F0 + .355, F0 + .370))
lathe('Room_Compressor_Motor', [(0, -.10), (.055, -.10), (.062, -.09), (.062, .07), (.045, .085), (0, .09)], (.80, yc - .11, F0 + .44), BLUE, 24, 'y', False); turned(BLUE, [(.98, 0), (1.14, 0), (1.14, .06), (.98, .06)], [(V((.80, yc - .19 + i * .018, F0 + .44)), Y_, .062) for i in range(8)], 24, .1)
blk(PADS, (.745, .855), (yc + .06, yc + .17), (F0 + .37, F0 + .47)); [blk(ALU, (.740, .860), (yc + .055, yc + .175), (F0 + .478 + i * .016, F0 + .486 + i * .016)) for i in range(8)]; blk(PADS, (.752, .848), (yc + .068, yc + .162), (F0 + .47, F0 + .61)); blk(PADS, (.745, .855), (yc + .06, yc + .17), (F0 + .605, F0 + .635)); tube('Room_Compressor_Pipe', bend([(.80, yc + .17, F0 + .60), (.80, yc + .225, F0 + .60), (.80, yc + .225, F0 + .33)], .03), .008, BRASS)
slab(DARK, frame((.735, yc, F0), Y_, Z_), fillet([(-.20, .36), (.21, .36), (.21, .62), (.05, .62), (-.20, .52)], .05, 4), -.012, .02); turned(WHITE, [(.9, 0), (.9, .35), (0, .35)], [(V((.690, yc - .24, F0 + .40)), -X_, .028)], 20); turned(STEEL, [(1, 0), (1, .33)], [(V((.690, yc - .24, F0 + .40)), -X_, .028)], 20); tube('Room_Compressor_Gauge', [(.73, yc - .24, F0 + .355), (.695, yc - .24, F0 + .40)], .007, BRASS)
wires('Room_Air_Hose', [[V((.655 + .013 * j, yc + .02 + (.15 + .010 * j) * math.cos(a), F0 + .20 + (.15 + .010 * j) * math.sin(a))) for a in (2 * math.pi * i / 30 for i in range(31))] for j in range(4)], .0085, YELLOW, .5, 7); blk(STEEL, (.645, .705), (yc + .005, yc + .035), (F0 + .345, F0 + .358))
for i in range(3):      # fuel cans
    y = d0 + .05 + i * .185; F = frame((.63, y, F0 + .80), X_, Z_); slab(GREEN, F, fillet([(0, 0), (.33, 0), (.33, .43), (.10, .43), (0, .33)], .035, 4), -.155, 0); slab(GREEN, F, fillet([(.05, .06), (.28, .06), (.28, .36), (.11, .36), (.05, .30)], .03, 3), -.160, .005)
    [tube(f'Room_Can_{i}{j}', bend([(.77, y + .040 + j * .038, F0 + 1.225), (.77, y + .040 + j * .038, F0 + 1.262), (.93, y + .040 + j * .038, F0 + 1.262), (.93, y + .040 + j * .038, F0 + 1.225)], .018), .007, GREEN) for j in range(3)]; turned(GREEN, [(1, 0), (1, 1.4), (.85, 1.6)], [(V((.675, y + .078, F0 + 1.165)), V((-.75, 0, .66)), .026)], 14, .1)
for i, (m, r, h) in enumerate(((YELLOW, .052, .19), (YELLOW, .052, .19), (RED_, .045, .22), (BLUE, .052, .19), (OLIVE, .060, .24), (CREAM, .042, .16))):
    y = d0 + .10 + i * .103; turned(m, [(1, 0), (1, h / r), (.92, h / r + .08), (.35, h / r + .12), (.35, h / r + .5), (0, h / r + .5)], [(V((.70 + .02 * (i % 2), y, F0 + 1.30)), Z_, r)], 20, .3); turned(m, [(1, 0), (1, h / r), (0, h / r + .1)], [(V((.86, y, F0 + 1.30)), Z_, r)], 16, .3); label(32 + i, 1, .70 + .02 * (i % 2) - r - .0012, y, F0 + 1.38, .05)
# ---- right, behind it: transport boxes, filters, jacks
e0, e1 = Y0 + 1.34, Y0 + 2.08; shelf(1, e0, e1, (.06, .46, .84, 1.24)); case(1, e0 + .05, e1 - .05, F0 + .06, .32, 38); case(1, e0 + .05, e0 + .36, F0 + .46, .28, 39); case(1, e0 + .38, e1 - .05, F0 + .46, .22, 40, CREAM)
for i in range(4): y = e0 + .125 + i * .163; turned(CREAM, [(1, .3), (1, 3.3)], [(V((.73, y, F0 + .84)), Z_, .070)], 24, .4); turned(OLIVE, [(0, 0), (1.06, 0), (1.06, .3), (.6, .3)], [(V((.73, y, F0 + .84)), Z_, .070)], 24, .3); turned(OLIVE, [(1.06, 0), (1.06, .3), (.55, .3), (.5, .1)], [(V((.73, y, F0 + 1.065)), Z_, .070)], 24, .3)
for i in range(2): y = e0 + .12 + i * .17; blk(RED_, (.68, .80), (y - .055, y + .055), (F0 + 1.24, F0 + 1.262)); turned(RED_, [(1, 0), (1, 3.4), (.8, 3.6)], [(V((.75, y, F0 + 1.262)), Z_, .046)], 20, .2); turned(STEEL, [(1, 0), (1, 1.8), (1.4, 1.8), (1.4, 2.4)], [(V((.75, y, F0 + 1.42)), Z_, .022)], 14); turned(DARK, [(1, 0), (1, 3)], [(V((.69, y, F0 + 1.262)), Z_, .014)], 12)
case(1, e0 + .40, e1 - .05, F0 + 1.24, .24, 41); blk(BLUE, (.64, .94), (e0 + .42, e1 - .08), (F0 + 1.485, F0 + 1.56)); blk(PADS, (.625, .64), (e0 + .50, e1 - .16), (F0 + 1.515, F0 + 1.53))
# ---- benches: thick boards on steel legs, drawers, air conditioning in the green cabinet below (its outside unit stands behind the cab)
box('Room_Bench_Front', (-IX, .44), (Y1 - .58, Y1), (DZ - .045, DZ), OAK, .005); box('Room_Bench_Right', (IX - .56, IX), (Y0 + 2.14, Y1), (DZ - .045, DZ), OAK, .005); box('Room_Cabinet', (-.38, .40), (Y1 - .50, Y1), (F0, DZ - .047), MINT, .006); rb('Cabinet_Gaps', [((-.37, .39), (Y1 - .503, Y1 - .499), (F0 + z, F0 + z + .006)) for z in (.24, .50)], DARK, .3)
picture('vent', V((-.30, Y1 - .5035, F0 + .04)), X_, Z_, .30, .17); picture('tag10', V((.10, Y1 - .5035, F0 + .60)), X_, Z_, .13, .034); [blk(PADS, (a, a + .10), (Y1 - .53, Y1 - .52), (F0 + z, F0 + z + .012)) for a in (-.33, .25) for z in (.44, .64)]; [blk(PADS, (a + b, a + b + .012), (Y1 - .53, Y1 - .50), (F0 + z, F0 + z + .012)) for a in (-.33, .25) for b in (0, .088) for z in (.44, .64)]
rb('Bench_Legs', [((a, a + .045), (b, b + .045), (F0, DZ - .045)) for a, b in ((-IX + .01, Y1 - .56), (IX - .55, Y0 + 2.16), (IX - .06, Y0 + 2.16), (IX - .55, Y1 - .64))] + [((-IX + .01, -.41), (Y1 - .55, Y1 - .53), (DZ - .10, DZ - .045)), ((IX - .545, IX - .53), (Y0 + 2.17, Y1 - .60), (DZ - .10, DZ - .045))], GREEN, 1)
rb('Bench_Edge', [((-IX, IX - .56), (Y1 - .584, Y1 - .579), (DZ - .040, DZ + .002)), ((IX - .564, IX - .559), (Y0 + 2.14, Y1 - .58), (DZ - .040, DZ + .002))], STEEL, .6)
# vice at the corner of the front bench, jaws towards the room
vx, vy = .20, Y1 - .44; turned(BLUE, [(1, 0), (1, .22), (.72, .30), (.70, .75)], [(V((vx, vy, DZ)), Z_, .080)], 28, .4); blk(BLUE, (vx - .05, vx + .05), (vy - .02, vy + .15), (DZ + .055, DZ + .135)); slab(BLUE, frame((vx, vy, DZ), Y_, Z_), [(-.03, .135), (.07, .135), (.055, .20), (-.03, .20)], -.075, .075); blk(BLUE, (vx - .036, vx + .036), (vy - .20, vy + .10), (DZ + .075, DZ + .125)); slab(BLUE, frame((vx, vy, DZ), Y_, Z_), [(-.14, .055), (-.085, .055), (-.075, .20), (-.12, .20), (-.155, .12)], -.072, .072)
blk(STEEL, (vx - .074, vx + .074), (vy - .042, vy - .030), (DZ + .150, DZ + .203)); blk(STEEL, (vx - .074, vx + .074), (vy - .075, vy - .063), (DZ + .150, DZ + .203)); turned(STEEL, [(1, 0), (1, 5), (1.5, 5), (1.5, 8)], [(V((vx, vy - .14, DZ + .10)), -Y_, .012)], 14, .2); turned(STEEL, [(1, 0), (1, 33)], [(V((vx - .10, vy - .222, DZ + .06)), V((.93, 0, .37)), .006)], 8, .1); turned(STEEL, [(.6, 0), (1, .5), (.6, 1)], [(V((vx - .106, vy - .222, DZ + .0575)), V((.93, 0, .37)), .011), (V((vx + .080, vy - .222, DZ + .131)), V((.93, 0, .37)), .011)], 10, .1); blk(ALU, (vx - .02, vx + .05), (vy - .063, vy - .042), (DZ + .15, DZ + .29))
# work in hand on the bench: brake cylinder, rag, papers, spanner
turned(DARK, [(0, 0), (1, 0), (1, .5), (1.12, .5), (1.12, .65), (1, .65), (.85, 1.3), (.4, 1.35), (.4, 1.7), (0, 1.7)], [(V((-.24, Y1 - .20, DZ)), Z_, .085)], 28, .4); turned(STEEL, [(1, 0), (1, 5)], [(V((-.24, Y1 - .20, DZ + .14)), Z_, .013)], 12); prism('Room_Rag', fillet([(-.60, Y1 - .20), (-.44, Y1 - .26), (-.40, Y1 - .10), (-.50, Y1 - .06), (-.62, Y1 - .09)], .03, 3), 'z_', DZ, DZ + .012, CLOTH, .004)
picture('list', V((-.60, Y1 - .55, DZ + .002)), X_, Y_, .19, .269); picture('order', V((-.84, Y1 - .53, DZ + .003)), V((.985, .17, 0)), V((-.17, .985, 0)), .19, .269); BF_ = frame((0, 0, DZ), X_, Y_); slab(STEEL, BF_, [(.012, .002), (.012, -.018)] + arc((0, 0), .021, -60, 65) + arc((0, .22), .021, -65, 245, 14) + arc((0, 0), .021, 115, 240) + [(-.012, -.018), (-.012, .002)], 0, .009, .9, (-.70, Y1 - .16)); turned(BLUE, [(1, 0), (1, 28), (.3, 31)], [(V((-.64, Y1 - .50, DZ + .007)), V((.3, 1, 0)), .0045)], 6)
# tool board on the front wall
B2 = frame((-1.02, Y1 - .034, F0 + 1.00), X_, Z_); board('F', B2, .98, .72); [slab(ALU, B2, [(a, .2), (a + .03, .2), (a + .03, .23), (a, .23)], -.034, -.012) for a in (.05, .90)]
hammer(B2, .09, .67); hammer(B2, .22, .67, .82); hammer(B2, .33, .67, .65); saw(B2, .42, .68); [pliers(B2, .47 + i * .085, .50, (RED_, BLUE, PADS, YELLOW, RED_, BLUE)[i], (1.1, 1, 1, .9, .9, .85)[i]) for i in range(6)]; [spanner(B2, .05 + i * .036, .30, .235 - i * .012) for i in range(11)]; [file_(B2, .50 + i * .045, .315, .16) for i in range(4)]; [driver(B2, .70 + i * .036, .315, .13 - i * .008, (YELLOW, RED_)[i % 2]) for i in range(7)]; pipewrench(B2, .905, .67, .8)
picture('sign', V((.03, Y1 - .004, F0 + 1.44)), X_, Z_, .18, .18, DISC); spin('Sign_Plate', [(V((.12, Y1, F0 + 1.53)), -Y_, .092)], [(1, 0), (1, .035)], CREAM, 28, .3); picture('clock', V((.60, Y1 - .034, F0 + 1.42)), X_, Z_, .24, .24, DISC); spin('Clock_Case', [(V((.72, Y1, F0 + 1.54)), -Y_, .128)], [(1, 0), (1, .29), (.95, .31), (.93, .255)], PADS, 32, .3)
box('Room_Switches', (.28, .44), (Y1 - .07, Y1), (F0 + 1.38, F0 + 1.68), PADS, .006); picture('switch', V((.284, Y1 - .0715, F0 + 1.385)), X_, Z_, .152, .285); rb('Sockets_Box', [((.06, .24), (Y1 - .055, Y1), (F0 + 1.02, F0 + 1.10))], CREAM, .5); spin('Sockets', [(V((.10 + i * .05, Y1 - .055, F0 + 1.06)), -Y_, .019) for i in range(3)], [(1, 0), (1, .35), (.8, .35), (.75, .05)], PADS, 16)
# ---- right bench: drill press, grinder, box of sockets; board above
px, py = IX - .30, Y0 + 2.40; box('Room_Drill_Foot', (px - .17, px + .13), (py - .11, py + .11), (DZ, DZ + .035), GREEN, .008); turned(STEEL, [(1, 0), (1, 24)], [(V((px + .07, py, DZ + .03)), Z_, .026)], 20, .5); turned(GREEN, [(1, 0), (1, 1.4)], [(V((px + .07, py, DZ + .03)), Z_, .044), (V((px + .07, py, DZ + .20)), Z_, .044)], 20, .3); prism('Room_Drill_Table', fillet([(px - .16, py - .10), (px + .04, py - .10), (px + .04, py + .10), (px - .16, py + .10)], .03, 4), 'z_', DZ + .225, DZ + .243, STEEL, .003); blk(GREEN, (px - .02, px + .06), (py - .025, py + .025), (DZ + .205, DZ + .226))
prism('Room_Drill_Head', fillet([(px - .13, DZ + .43), (px + .11, DZ + .43), (px + .11, DZ + .60), (px - .13, DZ + .60)], .03, 4), 'y', py - .062, py + .062, GREEN, .006); prism('Room_Drill_Cover', fillet([(px - .16, py - .075), (px + .20, py - .075), (px + .20, py + .075), (px - .16, py + .075)], .055, 5), 'z_', DZ + .60, DZ + .67, GREEN, .008); turned(GREEN, [(1, 0), (1, 3.6), (.8, 3.9)], [(V((px + .165, py, DZ + .60)), -Z_, .050)], 20, .3); turned(STEEL, [(1, 0), (1, 2.6), (1.35, 2.6), (1.35, 4.2), (.8, 5), (.22, 5), (.2, 8)], [(V((px - .07, py, DZ + .43)), -Z_, .017)], 16, .2)
hub = V((px - .02, py - .075, DZ + .49)); turned(DARK, [(1, 0), (1, 1.2), (.7, 1.4)], [(hub + Y_ * .015, -Y_, .024)], 16)
for a in (20, 140, 260): d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); turned(STEEL, [(1, 0), (1, 24)], [(hub - Y_ * .005, d, .0055)], 8); turned(BLACK, [(.5, 0), (1, .5), (1, 1.2), (.5, 1.8)], [(hub - Y_ * .005 + d * .125, d, .013)], 12)
blk(RED_, (px - .1305, px - .134), (py + .012, py + .034), (DZ + .52, DZ + .545)); blk(LEAF, (px - .1305, px - .134), (py - .034, py - .012), (DZ + .52, DZ + .545)); label(42, 1, px - .131 + .0, py, DZ + .555, .08)
gx, gy = IX - .24, Y0 + 3.62; box('Room_Grinder_Foot', (gx - .08, gx + .08), (gy - .09, gy + .09), (DZ, DZ + .05), GREEN, .008); lathe('Room_Grinder_Motor', [(0, -.115), (.05, -.115), (.068, -.095), (.070, -.08), (.070, .08), (.068, .095), (.05, .115), (0, .115)], (gx, gy, DZ + .125), GREEN, 28, 'y', False)
for s in (-1, 1):
    y = gy + s * .155; turned(CREAM, [(.3, -.12), (1, -.12), (1, .12), (.3, .12)], [(V((gx, y, DZ + .125)), Y_, .082)], 32, .3); turned(STEEL, [(1, 0), (1, 1.0), (.5, 1.1)], [(V((gx, y + s * .010, DZ + .125)), Y_ * s, .020)], 12); G_ = frame((gx, y, DZ + .125), X_, Z_); slab(GREEN, G_, arc((0, 0), .098, -75, 150, 16) + arc((0, 0), .086, 150, -75, 16), -.020, .020); slab(GREEN, G_, arc((0, 0), .096, -75, 150, 16), *((.013, .020) if s < 0 else (-.020, -.013))); blk(STEEL, (gx - .135, gx - .085), (y - .022, y + .022), (DZ + .098, DZ + .104)); blk(STEEL, (gx - .10, gx - .09), (y - s * .022 - .003, y - s * .022 + .003), (DZ + .05, DZ + .10))
    blk(ALU, (gx - .125, gx - .085), (y - .025, y + .025), (DZ + .215, DZ + .217))
blk(BLUE, (IX - .50, IX - .24), (Y0 + 2.62, Y0 + 2.96), (DZ, DZ + .035)); blk(BLUE, (IX - .245, IX - .215), (Y0 + 2.62, Y0 + 2.96), (DZ + .02, DZ + .25)); turned(ALU, [(1, 0), (1, 2.2), (.62, 2.2), (.58, 1.4)], [(V((IX - .47 + j * .042, Y0 + 2.65 + i * .036, DZ + .034)), Z_, .009 + .0016 * (i % 5) + .001 * j) for i in range(9) for j in range(4)], 12, .04); turned(ALU, [(1, 0), (1, 16), (2, 16.6), (2, 20)], [(V((IX - .275, Y0 + 2.66, DZ + .045)), Y_, .008)], 12, .1)
B3 = frame((IX - .034, Y0 + 3.90, F0 + 1.02), -Y_, Z_); board('R', B3, 1.10, .68); [slab(ALU, B3, [(a, .2), (a + .03, .2), (a + .03, .23), (a, .23)], -.034, -.012) for a in (.06, 1.0)]
wires('Room_Belts', [[B3[0] + B3[1] * (.10 + i * .055 + .034 * math.cos(a) * (1 - .25 * math.sin(a))) + Z_ * (.42 + (.20 - .012 * i) * math.sin(a)) + B3[3] * (.014 + .003 * i) for a in (2 * math.pi * k / 26 for k in range(27))] for i in range(5)], .0055, BLACK, .3, 5); [hook(B3, .10 + i * .055, .42 + .20 - .012 * i - .010, .008) for i in range(5)]
for i in range(8): u, r = .43 + i * .066, .027 - i * .0018; F = B3; slab(STEEL, F, arc((0, 0), r, 100, 440, 14) + arc((0, 0), r * .55, 440, 100, 14), .008, .020, 0, (u, .30)); slab(STEEL, F, [(-r * .32, r * .9), (r * .32, r * .9), (r * .32, .27 - i * .014), (-r * .32, .27 - i * .014)], .010, .017, 0, (u, .30)); slab(STEEL, F, arc((0, .27 - i * .014), r * .9, -60, 240, 12), .008, .020, 0, (u, .30)); hook(F, u, .30 + r * .1, r * .4)
hammer(B3, 1.02, .62, .75); [driver(B3, .46 + i * .05, .20, .07, (BLUE, RED_)[i % 2], .011) for i in range(11)]
case(1, Y0 + 2.24, Y0 + 2.62, F0 + .01, .26, 11, OLIVE, .66); box('Room_Waste', (.62, .88), (Y1 - .42, Y1 - .16), (F0, F0 + .38), DARK, .012)
# work lamp over the front bench, on two arms
q = V((-.18, Y1 - .34, F0 + 1.27)); spin('Work_Lamp', [(q, V((.05, .15, 1)), .062)], [(1.0, 0), (.98, .1), (.72, 1.1), (.55, 1.5), (.42, 1.6), (.42, 2.5), (.2, 2.6)], OLIVE, 24, .3); wires('Room_Work_Lamp_Arm', [[q + V((0, .02, .15)), V((-.06, Y1 - .17, F0 + 1.62)), V((-.02, Y1 - .06, F0 + 1.32)), V((-.02, Y1 - .005, F0 + 1.32))]], .008, STEEL, .3, 8); picture('lamp', q + V((-.045, .045, .006)), X_, -Y_, .09, .09, DISC)
# stools: wooden seat, four legs, ring for the feet
OP = ((-.46, Y1 - .86, F0 + .45), (.20, Y0 + 3.02, F0 + .45))
for i, c in enumerate(OP):
    lathe(f'Room_Stool_{i}', [(0, .405), (.165, .405), (.175, .415), (.175, .437), (.165, .447), (0, .450)], (c[0], c[1], F0), OAK, 32, 'z', False); wires(f'Room_Stool_Legs_{i}', [[V((c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a), z)) for r0, z in ((.115, F0 + .405), (.185, F0 + .012))] for a in (math.pi * (.25 + .5 * k) for k in range(4))] + [ring_((c[0], c[1], F0 + .17), Z_, .158, 32), ring_((c[0], c[1], F0 + .392), Z_, .122, 28)], .011, DARK, .6, 8); turned(BLACK, [(1, 0), (1, 1)], [(V((c[0] + .187 * math.cos(a), c[1] + .187 * math.sin(a), F0 + .004)), Z_, .016) for a in (math.pi * (.25 + .5 * k) for k in range(4))], 10, .1)
# ---- one mesh per material
for n, (m, v, f) in ACC.items(): small(mesh('Room_Flat_' + n, v, f, m), 1 if n in ('Kit', 'Paint_Green', GREEN.name, OLIVE.name) else .3)
for i, ((n, prof, k, s), (m, items)) in enumerate(TURN.items()):
    if not items: continue
    o = spin(f'Turned_{i}', items, prof, m, k, s)
    if k > 11: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(35))
rb('Trays', PK['cream'], CREAM, .6)
exec(compile(src[src.index("me = bpy.data.meshes.new('Mark_Room_Fronts')"):], 'shelter_room.py', 'exec'))
