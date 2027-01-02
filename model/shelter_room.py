"""Inside of the FM2 cabin as radio cabin and command post, after refs/fm2/richtfunk_01 (whole room) and 11 to 14 (sets), walls and floor kat_06 to 08 and dorniso_02. Run by shelter.py with its variables. Everything is called Room_...
Fronts, labels, displays and papers are faces with the drawn texture Radio (Mark_Room_Fronts); radio_panels.py holds the layout, also for knobs and plugs.
From the door: racks with sets on both sides, a tower of light grey units on the right, two office chairs, desks along the front wall and on the right. Guesses: places and sizes of the racks from one photo (about 10 cm), desk on the right, white board, clock, distribution board, screen, the sets on the desk, lamps switched on."""
import radio_panels as RP
IX, Y0, Y1, F0, F1 = W - TH, A_ + TH, B_ - TH, FL + .06, FL + H - TH; OLIVE = mat('Kit', (.075, .08, .044), .6); BROWNISH = mat('Panel', (.080, .078, .052), .55); CREAM = mat('Poly', (.5, .47, .39), .45); ALU = mat('Chrome', (.45, .45, .43), .35) if not bpy.data.materials.get('Chrome') else bpy.data.materials['Chrome']
STEEL = mat('Gun_Steel', (.15, .148, .143), .4); GREY = mat('Floor', (.13, .13, .12), .8); BLUE = mat('Blue', (.02, .10, .32), .5); PADS = mat('Pad', (.02, .021, .021), .6); CLOTH = mat('Seat_Brown', (.09, .042, .024), .95); LEAF = mat('Lit_Green', (.05, .6, .12), .3); RADIO = mat('Radio', (.1, .1, .1), .5); OAK = WOOD; X_, Y_, Z_ = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
rb = lambda n, rs, m, s=.5: boxes('Room_' + n, rs, m, s)
KNOB, METAL_, BOOT, SOCK, WIRE, WIRE2, FACE, BOLT = [], [], [], [], [], [], [], []; PK = {k: [] for k in ('olive', 'brown', 'grey', 'black', 'cream', 'bar', 'green')}      # round parts: (place, direction, radius); boxes per material


def spin(name, items, prof, m, n=12, s=.04):
    """many turned parts in one mesh: prof = (radius, height) in units of the part's radius"""
    v, f = [], []
    for c, d, r in items:
        q = V(d).to_track_quat('Z', 'Y'); k = len(v); v += [V(c) + q @ V((a * r * math.cos(2 * math.pi * i / n), a * r * math.sin(2 * math.pi * i / n), h * r)) for a, h in prof for i in range(n)]
        f += [(k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)] + [tuple(k + (len(prof) - 1) * n + i for i in range(n))]
    return small(mesh('Room_' + name, v, f, m), s)


def picture(key, o, eu, ev, w, h, shape=None):
    """part of the drawn texture as a face: o = lower left corner, eu to the right, ev upwards for whoever looks at it"""
    a = RP.fraction(key); FACE.append([(o + eu * (u * w) + ev * (t * h), (a[0] + u * a[2], a[1] + t * a[3])) for u, t in shape or ((0, 0), (1, 0), (1, 1), (0, 1))])


DISC = [(.5 + .5 * math.cos(2 * math.pi * i / 28), .5 + .5 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
def cable(p, d, q, e, sag=.06, out=.05, n=10): a, b = p + d * out - Z_ * sag, q + e * out - Z_ * sag; return [p * (1 - t) ** 3 + a * 3 * t * (1 - t) ** 2 + b * 3 * t * t * (1 - t) + q * t ** 3 for t in (i / n for i in range(n + 1))]


class Front:
    """front of a set: picture, and the solid parts at the places radio_panels.py names"""
    def __init__(s, key, o, eu, ev, w, h):
        s.o, s.u, s.v, s.n, s.w, s.h = V(o), eu, ev, eu.cross(ev), w, h; s.pw, s.ph = RP.AREA[key][2:]; s.k = w / s.pw; s.parts = RP.PARTS.get(key, ()); picture(key, s.o + s.n * .002, eu, ev, w, h)
        for kind, x, y, r in s.parts:
            i = (s.at(x, y), s.n, r * s.k)
            if kind == 'knob': KNOB.append(i)
            elif kind == 'cap': SOCK.append(i)
            else: METAL_.append(i); kind == 'plug' and BOOT.append(i)
    def at(s, x, y, d=.002): return s.o + s.u * (x * s.k) + s.v * (s.h * (1 - y / s.ph)) + s.n * d
    def block(s, kind, x0, y0, x1, y1, d, back=0.): a, b = s.at(x0, y0, -back), s.at(x1, y1, d); PK[kind].append(tuple((min(a[i], b[i]), max(a[i], b[i])) for i in range(3)))
    def tip(s, i): _, x, y, r = s.parts[i]; return s.at(x, y, r * s.k * 2.3)
    def away(s, i, up, thick=True):
        """cable that leaves the front to the nearer side, up or down, and disappears behind the set"""
        p = s.tip(i); left = s.parts[i][1] < s.pw / 2; (WIRE if thick else WIRE2).append(cable(p, s.n, s.o + s.u * (-.028 if left else s.w + .028) + s.v * (s.h + .10 if up else -.07) - s.n * .06, s.n, -.05 if up else .10, .07))
    def loop(s, i, j, sag=.08, thick=False): (WIRE if thick else WIRE2).append(cable(s.tip(i), s.n, s.tip(j), s.n, sag, .06))


box('Room_Floor', (-IX, IX), (Y0, Y1), (F0 - .004, F0 + .004), GREY, 0); rb('Floor_Rails', [((x + a, x + a + .007), (Y0, Y1), (F0 + .004, F0 + .009)) for x in (-.90, -.58, -.24, .24, .58, .90) for a in (-.018, .011)] + [((x - .011, x + .011), (Y0, Y1), (F0 + .004, F0 + .0055)) for x in (-.90, -.58, -.24, .24, .58, .90)], STEEL, 1)
rb('Wall_Rails', [((min(s * (IX - d), s * IX), max(s * (IX - d), s * IX)), (Y0, Y1), (F0 + z + a, F0 + z + a + b)) for s in (-1, 1) for z in (.50, .92, 1.34) for d, a, b in ((.016, 0, .010), (.016, .028, .010), (.006, .010, .018))] + [((-IX, IX), (Y1 - d, Y1), (F0 + z + a, F0 + z + a + b)) for z in (.92, 1.34) for d, a, b in ((.016, 0, .010), (.016, .028, .010), (.006, .010, .018))]
   + [((x + a, x + a + .012), (Y0, Y1), (F1 - .034, F1)) for x in (-.62, -.26, .26, .62) for a in (-.024, .012)] + [((x - .012, x + .012), (Y0, Y1), (F1 - .012, F1)) for x in (-.62, -.26, .26, .62)], ALU, 1)
# lamps under the roof: white tubes that glow, ends, bracket; two bars across, cables along the roof
LY_ = (Y0 + .35, Y0 + 1.60, Y0 + 2.85)
for s in (-1, 1):
    for y in LY_:
        x0, x1, z0, z1 = s * .44 - .042, s * .44 + .042, F1 - .088, F1 - .035; picture('lamp', V((x0, y + .62, z0)), X_, -Y_, .084, .62); picture('lamp', V((x1, y, z0)), Y_, Z_, .62, z1 - z0); picture('lamp', V((x0, y + .62, z0)), -Y_, Z_, .62, z1 - z0); PK['cream'].append(((x0 - .010, x1 + .010), (y - .012, y + .632), (z1, z1 + .016)))
for s in (-1, 1):
    for y in LY_:
        for a in (-.055, .62): o = box(f'Room_Lamp_End_{s}{y:.1f}{a:.1f}', (s * .44 - .052, s * .44 + .052), (y + a, y + a + .055), (F1 - .098, F1 - .03), CREAM, .007); o['size'] = .4
for i, y in enumerate((Y0 + 1.22, Y0 + 2.40)): tube(f'Room_Bar_{i}', [(-IX, y, F1 - .125), (IX, y, F1 - .125)], .016, ALU)
wires('Room_Roof_Cables', [[V((s * (.76 + i * .017), Y0 + .1 + k * (Y1 - Y0 - .3) / 14, F1 - .018 - .008 * abs(math.sin(k * 1.57 + i)))) for k in range(15)] for s in (-1, 1) for i in range(3)], .0065, BLACK, .6, 6); rb('Roof_Clips', [((min(s * .745, s * .81), max(s * .745, s * .81)), (Y0 + .1 + k * (Y1 - Y0 - .3) / 7, Y0 + .118 + k * (Y1 - Y0 - .3) / 7), (F1 - .036, F1 - .006)) for s in (-1, 1) for k in range(1, 7)], ALU, .3)


def unit(kind, s, y0, y1, z0, z1, x):
    """one set in a rack. s: side, x: distance of its front from the middle"""
    eu = Y_ * -s; o = V((s * x, y1 if s > 0 else y0, z0)); w, h = y1 - y0, z1 - z0; lo, hi = sorted((s * x, s * (x + .34)))
    if kind == 'case':      # transport box: ribs, catches, handle, label
        PK['olive'].append(((lo, hi), (y0 + .01, y1 - .01), (z0, z1))); at = lambda a, b, c, e, d0, d1: tuple(sorted(p) for p in ((s * (x - d1), s * (x - d0)), ((o + eu * (a * w)).y, (o + eu * (b * w)).y), (z0 + c * h, z0 + e * h)))
        PK['olive'] += [at(.03, .97, a, a + .05, 0, .010) for a in (.10, .28, .84)] + [at(a, a + .035, .10, .89, 0, .008) for a in (.05, .915)]; PK['bar'] += [at(a, a + .07, .62, .86, 0, .016) for a in (.16, .77)] + [at(.40, .60, .52, .57, .022, .032), at(.40, .42, .46, .60, 0, .030), at(.58, .60, .46, .60, 0, .030)]; picture('tag11' if s > 0 else 'tag6', o + eu * (.42 * w) + Z_ * (.34 * h) - X_ * (s * .003), eu, Z_, .10, .0265); return
    PK['grey' if kind in ('mux', 'leo', 'cards') else 'brown' if kind == 'ctm' else 'olive'].append(((lo, hi), (y0, y1), (z0, z1))); f = Front(kind, o, eu, Z_, w, h); rim = lambda *q: f.block('bar', *q)
    for a in (-34, f.pw - 6): rim(a, f.ph * .05, a + 40, f.ph * .95, .036); BOLT.extend((f.at(a + 20, f.ph * t, .036), f.n) for t in (.14, .86))
    if kind == 'ctm':
        for i in range(12): f.block('brown', 966 + i * 44, 236, 980 + i * 44, 684, .034)
        for i in (0, 1): f.block('olive', 92 + i * 155, 204, 232 + i * 155, 488, .016)
        f.loop(8 + 1, 11, .05); f.away(3, False, False); f.away(4, False); f.away(5, False); f.away(7, True, False)
    elif kind == 'oa': f.away(0, True, False); f.away(1, True); f.away(3, False)
    elif kind == 'oe': f.loop(1, 2, .10, True)
    elif kind in ('mux', 'leo'):
        for i in range(7): f.block('grey', 1276 + i * 30, 70, 1286 + i * 30, 392, .026)
        f.block('black', 1150, 300, 1172, 410, .02)


def rack(name, s, y0, y1, units, tags, z=F0 + .10, x=.60, deep=.42):
    """four posts, bearers with labels and the sets from below upwards: (kind, height)"""
    top = F0 + 1.80; sp = lambda a, b: tuple(sorted((s * a, s * b))); q = [(sp(a, a + .035), (b, b + .035), (F0, top)) for a in (x, x + deep) for b in (y0, y1 - .035)] + [(sp(x, x + deep + .035), (b, b + .035), (top - .035, top)) for b in (y0, y1 - .035)] + [(sp(x + a, x + a + .035), (y0, y1), (top - .035, top)) for a in (0, deep)]; eu = Y_ * -s
    for i, (k, h) in enumerate(units):
        q.append((sp(x + .003, x + deep), (y0 + .035, y1 - .035), (z - .024, z))); k and unit(k, s, y0 + .047, y1 - .047, z + .004, z + h - .032, x); BOLT.extend((V((s * x, b, z - .012)), -X_ * s) for b in (y0 + .017, y1 - .017)); o = V((s * (x + .001), y1 - .05 if s > 0 else y0 + .05, z - .0215))
        if k and k != 'case': picture(f'tag{tags[i % len(tags)]}', o + eu * .20, eu, Z_, .070, .0185); picture('tag6', o + eu * .36, eu, Z_, .070, .0185)
        z += h
    rb(name + '_Frame', q, GREEN, 1)


rack('Rack_L1', -1, Y0 + .16, Y0 + .80, (('case', .30), ('cards', .28), ('ctm', .42), ('oa', .235), ('oe', .235), ('case', .20)), (5, 4, 0, 2)); rack('Rack_L2', -1, Y0 + .82, Y0 + 1.46, (('case', .24), ('ctm', .42), ('oa', .235), ('ctm', .42), ('oe', .235)), (5, 0, 2, 1))
rack('Rack_R1', 1, Y0 + .16, Y0 + .80, (('case', .32), ('oe', .235), ('ctm', .42), ('oa', .235), ('case', .30)), (5, 2, 1, 2)); rack('Rack_R2', 1, Y0 + .82, Y0 + 1.46, (('ctm', .42), ('oa', .235), ('oe', .235), ('ctm', .42), (None, .10)), (0, 2, 5, 1))
rack('Rack_R3', 1, Y0 + 1.52, Y0 + 2.08, tuple([('mux', .165)] * 7 + [('leo', .165)] * 2), (4, 4, 4, 4, 4, 4, 4, 3, 3), F0 + .22)
# strips with plugs on the posts next to the door, seen first when it opens
for s in (-1, 1):
    for i, z in enumerate((F0 + .38, F0 + 1.10)):
        o = V((s * .665 - .045, Y0 + .105, z)); PK['brown'].append(((o.x, o.x + .09), (o.y, Y0 + .16), (z, z + .45))); f = Front('strip', o, X_, Z_, .09, .45)
        for j in range(4): p = f.tip(j); WIRE.append(cable(p, f.n, V((s * (.80 + .02 * j), Y0 + .19, z - .12 + .06 * j)), -Y_, .10, .06))
# desk along the front wall with the green cabinet of the air conditioning below, sets and field telephone on it; second desk on the right
DZ = F0 + .74; box('Room_Desk_Front', (-IX, .44), (Y1 - .58, Y1), (DZ - .03, DZ), OAK, .004); box('Room_Desk_Right', (IX - .56, IX), (Y0 + 2.14, Y1), (DZ - .03, DZ), OAK, .004); box('Room_Cabinet', (-.38, .40), (Y1 - .50, Y1), (F0, DZ - .032), MINT, .006); rb('Cabinet_Gaps', [((-.37, .39), (Y1 - .503, Y1 - .499), (F0 + z, F0 + z + .006)) for z in (.24, .50)], DARK, .3)
picture('vent', V((-.30, Y1 - .5035, F0 + .04)), X_, Z_, .30, .17); picture('tag10', V((.10, Y1 - .5035, F0 + .60)), X_, Z_, .13, .034); PK['bar'] += [((a, a + .10), (Y1 - .53, Y1 - .52), (F0 + z, F0 + z + .012)) for a in (-.33, .25) for z in (.44, .66)] + [((a + b, a + b + .012), (Y1 - .53, Y1 - .50), (F0 + z, F0 + z + .012)) for a in (-.33, .25) for b in (0, .088) for z in (.44, .66)]
rb('Desk_Legs', [((a, a + .035), (b, b + .035), (F0, DZ - .03)) for a, b in ((-IX + .01, Y1 - .56), (-.44, Y1 - .56), (IX - .55, Y0 + 2.16), (IX - .05, Y0 + 2.16), (IX - .55, Y1 - .62))] + [((-IX + .01, -.41), (Y1 - .55, Y1 - .53), (DZ - .07, DZ - .03)), ((IX - .545, IX - .53), (Y0 + 2.17, Y1 - .60), (DZ - .07, DZ - .03))], OLIVE, 1); rb('Desk_Edges', [((-IX, IX - .56), (Y1 - .583, Y1 - .58), (DZ - .03, DZ + .001)), ((IX - .563, IX - .56), (Y0 + 2.14, Y1 - .58), (DZ - .03, DZ + .001))], BLACK, .5)
box('Room_Set_1', (-.98, -.56), (Y1 - .36, Y1 - .04), (DZ + .012, DZ + .212), OLIVE, .006); box('Room_Set_2', (-.96, -.58), (Y1 - .34, Y1 - .04), (DZ + .216, DZ + .372), OLIVE, .006); f = Front('set1', (-.974, Y1 - .3605, DZ + .014), X_, Z_, .408, .196); g_ = Front('set2', (-.955, Y1 - .3405, DZ + .219), X_, Z_, .37, .1517); WIRE.append(cable(f.tip(3), f.n, V((-1.0, Y1 - .20, DZ + .03)), -X_, .05, .05)); f.block('bar', -30, 40, -6, 440, .03); f.block('bar', 1006, 40, 1030, 440, .03)
box('Room_Phone', (.06, .28), (Y1 - .36, Y1 - .12), (DZ, DZ + .085), PADS, .016); tube('Room_Phone_Receiver', bend([(.045, Y1 - .30, DZ + .085), (.05, Y1 - .30, DZ + .125), (.29, Y1 - .30, DZ + .125), (.295, Y1 - .30, DZ + .085)], .03), .014, BLACK); spin('Phone_Cups', [(V((x, Y1 - .30, DZ + .075)), Z_, .030) for x in (.048, .292)], [(1, 0), (1, .5), (.7, 1.1)], BLACK, 14, .1)
spin('Phone_Dial', [(V((.17, Y1 - .21, DZ + .085)), Z_, .038)], [(1, 0), (1, .15), (.55, .22), (.5, .12)], CREAM, 18, .1); wires('Room_Phone_Cord', [[V((.05 - .07 * math.sin(k / 60 * math.pi) + .011 * math.cos(k * .9), Y1 - .30 + .10 * k / 60, DZ + .070 - .055 * math.sin(k / 60 * math.pi) + .011 * math.sin(k * .9))) for k in range(61)]], .0028, BLACK, .1, 4)
picture('form', V((-.42, Y1 - .50, DZ + .002)), X_, Y_, .19, .269); picture('list', V((-.20, Y1 - .49, DZ + .003)), X_, Y_, .19, .269); picture('list', V((IX - .47, Y0 + 2.72, DZ + .002)), -Y_, X_, .21, .297); picture('form', V((IX - .44, Y0 + 2.46, DZ + .002)), -Y_, X_, .19, .269); spin('Pens', [(V((-.02, Y1 - .42, DZ + .007)), V((.8, .6, 0)), .0045), (V((IX - .28, Y0 + 2.50, DZ + .008)), V((.2, -1, 0)), .0045)], [(1, 0), (1, 28), (.3, 31)], BLUE, 6, .1)
cup = spin('Cup', [(V((-.50, Y1 - .47, DZ)), Z_, .038)], [(.9, 0), (1, .2), (1, 2.3), (.88, 2.3), (.85, .3)], CREAM, 18, .1)
# computer on the right desk: flat monitor for LOST with a dark keyboard. Picture 40 x 30 cm, the shape of the layout model/desk_screen.py lays over it, leaning back 6 degrees [guesses]
yc, MON_W, MON_H, MON_TILT = Y0 + 3.19, .402, .3003, math.radians(6); m_ = -1; mon_ = V((IX - .20, yc, DZ + .226)); mu, mv, mn = V((0, m_, 0)), V((-m_ * math.sin(MON_TILT), 0, math.cos(MON_TILT))), V((m_ * math.cos(MON_TILT), 0, math.sin(MON_TILT)))      # middle of the picture; right, up and forward of the monitor
def mon_turn(o): o.data.transform(Matrix((mu, mv, mn)).transposed().to_4x4()); o.data.transform(Matrix.Translation(mon_)); o.data.update(); return o
o = mon_turn(box('Room_Monitor', (-.219, .219), (-.176, .167), (-.030, 0), PADS, .005)); o['picture'] = [*(mon_ + mn * .002), *mu, *mv, MON_W, MON_H]; mon_turn(box('Room_Monitor_Back', (-.150, .150), (-.125, .105), (-.054, -.028), PADS, .010))
mon_turn(rb('Monitor_Frame', [((-.219, .219), (-.176, -.151), (0, .006)), ((-.219, .219), (.151, .167), (0, .006)), ((-.219, -.202), (-.151, .151), (0, .006)), ((.202, .219), (-.151, .151), (0, .006))], PADS, .5)); mon_turn(rb('Monitor_Fins', [((-.12 + i * .03, -.108 + i * .03), (.045, .095), (-.057, -.053)) for i in range(9)], BLACK, .05)); mon_turn(rb('Monitor_Keys', [((.095 + i * .022, .109 + i * .022), (-.168, -.161), (.005, .008)) for i in range(5)], GREY, .05))
picture('screen', mon_ + mn * .002 - mu * MON_W / 2 - mv * MON_H / 2, mu, mv, MON_W, MON_H)
box('Room_Monitor_Foot', sorted((mon_.x - m_ * .115, mon_.x + m_ * .042)), (yc - .120, yc + .120), (DZ, DZ + .012), PADS, .005); box('Room_Monitor_Post', sorted((mon_.x - m_ * .082, mon_.x - m_ * .052)), (yc - .036, yc + .036), (DZ + .010, DZ + .250), PADS, .004)
wires('Room_Monitor_Leads', [cable(mon_ - mn * .052 + mu * u - mv * .10, -mn, V((mon_.x - m_ * .197, yc + e, DZ - .010)), V((-m_, 0, 0)), .05, .03) for u, e in ((-.06, -.10), (.05, .09))], .0035, BLACK, .1, 5)
prism('Room_Keyboard', rect((IX - .425, IX - .26), (yc - .215, yc + .215), .01), 'z_', DZ, DZ + .020, PADS, .004); picture('keys', V((IX - .417, yc + .205, DZ + .0212)), -Y_, X_, .41, .1476); wires('Room_Keyboard_Cord', [cable(V((IX - .26, yc + .13, DZ + .01)), X_, V((IX - .05, yc + .16, DZ + .006)), -X_, 0, .06, 8)], .003, BLACK, .1, 5)
# walls: plain white board with frame on the right, sign, clock, switch box, shelf with folders above the front desk, distribution board with pipes on the left
rb('Map_Frame', [((IX - .038, IX - .002), (a, b), (F0 + c, F0 + e)) for a, b, c, e in ((Y0 + 2.22, Y0 + 3.92, 1.18, 1.21), (Y0 + 2.22, Y0 + 3.92, 1.77, 1.80), (Y0 + 2.22, Y0 + 2.25, 1.18, 1.80), (Y0 + 3.89, Y0 + 3.92, 1.18, 1.80))] + [((IX - .066, IX - .002), (Y0 + 2.5, Y0 + 3.6), (F0 + 1.165, F0 + 1.18))], ALU, 1); rb('Map', [((IX - .030, IX - .002), (Y0 + 2.24, Y0 + 3.90), (F0 + 1.20, F0 + 1.78))], WHITE, 1)
box('Room_Shelf', (-.98, -.30), (Y1 - .26, Y1), (F0 + 1.32, F0 + 1.34), GREEN, .004); rb('Shelf_Ends', [((x, x + .012), (Y1 - .26, Y1), (F0 + 1.34, F0 + 1.42)) for x in (-.98, -.312)], GREEN, .5)
for i in range(8): x = -.955 + i * .0785; t = .012 if i in (3, 6) else 0; o = box(f'Room_Folder_{i}', (x, x + .072), (Y1 - .25 + t, Y1 - .02), (F0 + 1.342, F0 + 1.655), BLUE, .003); o['size'] = .4; picture(f'spine{i * 3 % 4}', V((x + .001, Y1 - .2515 + t, F0 + 1.345)), X_, Z_, .070, .306)
picture('sign', V((.03, Y1 - .004, F0 + 1.40)), X_, Z_, .18, .18, DISC); spin('Sign_Plate', [(V((.12, Y1, F0 + 1.49)), -Y_, .092)], [(1, 0), (1, .035)], CREAM, 28, .3); picture('clock', V((.60, Y1 - .034, F0 + 1.42)), X_, Z_, .24, .24, DISC); spin('Clock_Case', [(V((.72, Y1, F0 + 1.54)), -Y_, .128)], [(1, 0), (1, .29), (.95, .31), (.93, .255)], PADS, 32, .3)
box('Room_Switches', (.28, .44), (Y1 - .07, Y1), (F0 + 1.38, F0 + 1.68), PADS, .006); picture('switch', V((.284, Y1 - .0715, F0 + 1.385)), X_, Z_, .152, .285)
yb = Y0 + 1.72; box('Room_Distribution', (-IX, -IX + .11), (yb, yb + .39), (F0 + 1.02, F0 + 1.52), OLIVE, .008); f = Front('dist', (-IX + .1105, yb + .008, F0 + 1.028), Y_, Z_, .374, .479); wires('Room_Pipes', [[V((-IX + .025, yb + a, F0 + 1.52)), V((-IX + .025, yb + a, F1 - .03))] for a in (.08, .13, .18)] + [bend([(-IX + .025, yb + .30, F0 + 1.02), (-IX + .025, yb + .30, F0 + .80), (-IX + .025, Y1 - .62, F0 + .80)], .05)], .010, CREAM, 1, 8); rb('Pipe_Clips', [((-IX, -IX + .040), (yb + .055, yb + .205), (F0 + z, F0 + z + .016)) for z in (1.62, 1.78)] + [((-IX, -IX + .040), (y, y + .016), (F0 + .785, F0 + .815)) for y in (yb + .7, yb + 1.3)], ALU, .3)
# work lamp at the right front post, as in the photo
q = V((.56, Y0 + .10, F0 + 1.62)); spin('Work_Lamp', [(q, V((-.25, .1, 1)), .062)], [(1.0, 0), (.98, .1), (.72, 1.1), (.55, 1.5), (.42, 1.6), (.42, 2.5), (.2, 2.6)], OLIVE, 24, .3); wires('Room_Work_Lamp_Arm', [bend([q + V((-.03, .012, .15)), q + V((-.01, .03, .20)), (.615, Y0 + .175, F0 + 1.80)], .04)], .008, STEEL, .3, 8); picture('lamp', q + V((-.045, .045, .006)), X_, -Y_, .09, .09, DISC)
# chairs: five feet with castors, brown cushions, black shells
OP = ((-.46, Y1 - .86, F0 + .45), (.20, Y0 + 3.02, F0 + .45))
for i, (c, turn) in enumerate(zip(OP, (0, -90))):
    q = Matrix.Translation((c[0], c[1], F0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); star = [2 * math.pi * k / 5 + .3 for k in range(5)]
    o = [prism(f'Room_Chair_{i}_Seat', rect((-.22, .22), (-.21, .21), .10), 'z_', .395, .45, CLOTH, .024), prism(f'Room_Chair_{i}_Shell', rect((-.215, .215), (-.205, .205), .10), 'z_', .380, .404, PADS, .006), prism(f'Room_Chair_{i}_Back', rect((-.20, .20), (.60, .92), .10), 'y', -.29, -.245, CLOTH, .018), prism(f'Room_Chair_{i}_Back_Shell', rect((-.197, .197), (.603, .917), .10), 'y', -.302, -.282, PADS, .006),
         lathe(f'Room_Chair_{i}_Stem', [(.040, .07), (.040, .13), (.026, .135), (.026, .26), (.017, .265), (.017, .385)], (0, 0, 0), PADS, 16, 'z'), prism(f'Room_Chair_{i}_Bar', fillet([(-.02, .355), (-.335, .355), (-.335, .80), (-.303, .80), (-.303, .378), (-.02, .378)], .03, 3), 'x', -.024, .024, STEEL, .002),
         prism(f'Room_Chair_{i}_Feet', [p for a in star for p in ((.040 * math.cos(a - .63), .040 * math.sin(a - .63)), (.27 * math.cos(a) + .018 * math.sin(a), .27 * math.sin(a) - .018 * math.cos(a)), (.27 * math.cos(a) - .018 * math.sin(a), .27 * math.sin(a) + .018 * math.cos(a)))], 'z_', .062, .092, PADS, .006), wires(f'Room_Chair_{i}_Lever', [[(.10, 0, .37), (.24, -.03, .365)]], .006, PADS, .1, 6),
         spin(f'Chair_{i}_Castors', [(V((.255 * math.cos(a) + d * math.sin(a), .255 * math.sin(a) - d * math.cos(a), .030)), V((math.sin(a), -math.cos(a), 0)), .029) for a in star for d in (-.020, .006)], [(.85, 0), (1, .12), (1, .40), (.85, .52)], BLACK, 12, .2)]
    for k in o: k.data.transform(q)
for n, k, m, s in (('Sets', 'olive', OLIVE, 1), ('Sets_Brown', 'brown', BROWNISH, 1), ('Units', 'grey', CREAM, 1), ('Bars', 'bar', PADS, .3), ('Dark', 'black', BLACK, .05), ('Trays', 'cream', CREAM, .6)): rb(n, PK[k], m, s)
spin('Knobs', KNOB, [(1.12, 0), (1.12, .38), (.78, .46), (.66, 1.45)], BLACK, 10); boxes('Room_Knob_Marks', [tuple((a - e, a + e) for a, e in zip(c + d * (r * 1.46) + Z_ * (r * .38), (.0008 if abs(d.x) > .5 else r * .07, .0008 if abs(d.y) > .5 else r * .07, r * .30))) for c, d, r in KNOB if r > .006], WHITE, .02)
spin('Plugs', METAL_, [(1.2, 0), (1.2, .32), (1.0, .36), (.90, 1.18)], STEEL, 10); spin('Boots', BOOT, [(.86, 1.0), (.84, 1.7), (.50, 2.4)], BLACK, 8); spin('Sockets', SOCK, [(1, 0), (1, .5), (.62, .55), (.56, .12)], BLACK, 10); wires('Room_Cables', WIRE, .0075, BLACK, .4, 6); wires('Room_Cables_Thin', WIRE2, .0048, BLACK, .3, 5); studs('Room_Bolts', BOLT, .0065, .005, STEEL, 6, .02)
me = bpy.data.meshes.new('Mark_Room_Fronts'); me.from_pydata([tuple(p) for q in FACE for p, _ in q], [], [tuple(range(k, k + len(q))) for k, q in zip([sum(len(a) for a in FACE[:i]) for i in range(len(FACE))], FACE)]); me.materials.append(RADIO); me.uv_layers.new(name='dial').data.foreach_set('uv', [c for q in FACE for _, uv in q for c in uv]); o = bpy.data.objects.new('Mark_Room_Fronts', me); col.objects.link(o); o['size'] = 2
