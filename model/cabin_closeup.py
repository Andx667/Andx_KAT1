"""Close-up parts of the cabin FM2, only for the nearest detail level (issue 16). Run by shelter.py for the command post, at its end, with a copy of the variables: nothing here changes a name of the other scripts. Helpers from cab_closeup.py and chassis_closeup.py.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Every place and size is that of the coarse part, nothing new is added: the photos in refs/fm2 are needed for that.
Not from a photo: how deep the openings of the castings are, the section of the chain links, the heads of rivets and bolts (PLAN.md, Estimates)."""
def borrow(file, *names_):      # not that of shelter.py: it would put the functions into the variables there
    for n in ast.parse(open(os.path.join(HERE, file), encoding='utf8').read()).body:
        if isinstance(n, ast.FunctionDef) and n.name in names_: exec(compile(ast.Module([n], []), file, 'exec'), globals())


borrow('cab_closeup.py', 'new_name', 'fine', 'smooth', 'join', 'turned', 'swept'); borrow('chassis_closeup.py', 'inset', 'raised', 'block', 'pipe', 'soft', 'put')
Z = Vector((0, 0, 1)); PARTS = OLD = {o.name: o for o in col.objects if o.type != 'EMPTY' and not o.name.startswith(('Room_', 'Mark_', 'Tyre_', 'Tread_', 'Rim_', 'Hub_'))}; names = lambda r: [n for n in PARTS if re.match(r + '$', n)]
dome = lambda c, d, r: turned([(r, 0), (r * .92, r * .32), (r * .62, r * .58), (r * .2, r * .68)], c, d, 8)      # head of a rivet
hexbolt = lambda c, d, r, h: [turned([(r * 1.5, 0), (r * 1.5, h * .22), (r * 1.4, h * .3)], c, d, 12), turned([(r, h * .25), (r, h * .95), (r * .84, h * 1.15)], c, d, 6)]


def heads(o):
    """(middle, direction, radius, height) of every head in a mesh of studs(): 12 corners each, first the foot"""
    v = [o.matrix_world @ p.co for p in o.data.vertices]; out = []
    for i in range(0, len(v), 12): c, t = sum(v[i:i + 6], Vector()) / 6, sum(v[i + 6:i + 12], Vector()) / 6; out.append((c, (t - c).normalized(), (v[i] - c).length, (t - c).length))
    return out


# ---- rivets are domed, bolts have a chamfered head on a washer
for n in names(r'(Shell|Unit|Port_1)_Rivets.*'): put(n + '_Fine', [dome(c, d, r) for c, d, r, h in heads(PARTS[n])], GREEN, n)
for n in names(r'(Corner|Vent)_Bolts'): put(n + '_Fine', [p for q in heads(PARTS[n]) for p in hexbolt(*q)], DARK, n)
for n in names(r'Door_Hinge_Bolts_\d'): put(n + '_Fine', [turned([(r, 0), (r, h * .7), (r * .8, h), (r * .3, h)], c, d, 12) for c, d, r, h in heads(PARTS[n])], DARK, n)
# ---- corner castings: hollow behind their oval openings, whose rim is rounded
for i, (x, y, z) in enumerate(C_):
    o = box(f'Corner_Fine_{i}', x, y, z, DARK, .007); o.modifiers['Bevel'].segments = 3; PARTS[f'Corner_{i}']['coarse'] = 1
    for c, d in O_:
        c = Vector(c)
        if not all(min(q) - .03 < c[k] < max(q) + .03 for k, q in enumerate((x, y, z))): continue
        q = Vector(d).to_track_quat('Z', 'Y'); ring_ = lambda h, e=0.: [c + q @ Vector(((.026 + e) * math.cos(t), (.040 + e) * math.sin(t), h)) for t in (2 * math.pi * k / 24 for k in range(24))]
        carve(o, mesh('Tool', ring_(-.036) + ring_(.02), [tuple(range(24)), tuple(range(24, 48))] + [(k, (k + 1) % 24, (k + 1) % 24 + 24, k + 24) for k in range(24)], BLACK))
    fine(o); smooth(o, 40)
PARTS['Corner_Openings']['coarse'] = 1
# the wall ends at the castings, or it would show in their openings
soft(['Shell'] + names(r'Shell_Edges_\w+'), .0015)
for n in ('Shell_Fine', 'Shell_Edges_Fine_L', 'Shell_Edges_Fine_R', 'Shell_Edges_Top_Fine'):
    for x, y, z in C_: carve(col.objects[n], box('Tool', *([q[0] + (.004 if q[0] < q[1] else -.004), q[1] + (.004 if q[0] > q[1] else -.004)] for q in (x, y, z)), BLACK, 0))
# ---- lashing rings: round dish, bar with real thickness
for s, n, p in ((-1, 'L', (B_ - 1.62, B_ - 2.51)), (1, 'R', (A_ + 1.75, A_ + 2.62))):
    for i, y in enumerate(p):
        c = (s * W, y, FL + .155); put(f'Lash_Fine_{n}{i}', [turned([(.046, 0), (.046, .004), (.044, .0065), (.0365, .0065), (.0335, .005), (.030, .001), (.004, .0008)], c, (s, 0, 0), 36)], GREEN, f'Lash_{n}{i}'); x = lambda h: s * (W + h)
        put(f'Lash_Bar_Fine_{n}{i}', [pipe(bend([(x(.0005), y - .035, FL + .155), (x(.0085), y - .029, FL + .155), (x(.0085), y + .029, FL + .155), (x(.0005), y + .035, FL + .155)], .006, 3), .006, 10)], DARK, f'Lash_Bar_{n}{i}')
# ---- steps to the roof: one bent sheet each instead of three boards
for i, (u, z) in enumerate(((.38, 1.66), (.18, 1.24), (.34, .81), (.18, .38))):
    y = A_ + u; at_ = lambda a, b, h: Vector((W + h, y + a, FL + z + b)); G = [raised(at_, rect((-.075, .075), (-.10, .10), .010), [(0, 0), (0, .0105), (.0015, .012)])]
    for e in (-1, 1): G.append(raised(lambda a, b, h: Vector((W + a, y + e * (.0655 + h), FL + z + b)), fillet([(.010, -.095), (.055, -.095), (.055, .012), (.040, .030), (.010, .030)], .008, 3), [(.0012, 0), (0, .0012), (0, .0083), (.0012, .0095)]))
    G.append(raised(lambda a, b, h: Vector((W + h, y + a, FL + z + b)), rect((-.0655, .0655), (-.090, .040), .006), [(.0012, .020), (0, .0212), (0, .0328), (.0012, .034)])); put(f'Step_Fine_{i}', G, GREEN, f'Step_Back_{i}', f'Step_Tread_{i}')
wire = lambda n, lines, r, w=10, m=DARK: put(n + '_Fine', [pipe(p, r, w) for p in lines], m, n)
wire('Roof_Handle', [bend([(W - .06, A_ + .60, FL + H), (W - .06, A_ + .62, FL + H + .06), (W - .06, A_ + .84, FL + H + .06), (W - .06, A_ + .86, FL + H)], .04, 6)], .009, 12)
# ---- lids: round swages, barrels with more sides, knob; same places as in shelter.py
for i, (u, z, x) in enumerate((((.105, .470), (1.43, 1.855), 1), ((.08, .495), (.32, .73), 0), ((1.645, 2.085), (1.51, 1.855), 1), ((1.63, 2.045), (1.05, 1.46), 1), ((1.63, 2.045), (.59, 1.005), 1), ((1.63, 2.04), (.14, .55), 1))):
    n = f'Port_{i}'; c, q = sum(u) / 2, sum(z) / 2; a, b = (u[1] - u[0]) * .34, (z[1] - z[0]) * .34
    if x: wire(n + '_Cross', [[at(c - e * a, q - b, .058), at(c - e * a * .96, q - b * .96, .066), at(c + e * a * .96, q + b * .96, .066), at(c + e * a, q + b, .058)] for e in (-1, 1)], .009, 12, GREEN)
    put(n + '_Knob_Fine', [turned([(.0185, -.010), (.0200, -.006), (.0200, .006), (.0175, .0095), (.012, .012), (.002, .0125)], at(c, z[0] + .035, .068), (0, -1, 0), 28)], DARK, n + '_Knob')
soft(names(r'Port_\d_(Case|Lid)')); soft(names(r'Port_\d_Hinge')); soft(names(r'Port_\d_Stay') + names(r'Port_Drips') + names('Rail_Drip') + names(r'Bracket_Hooks') + names(r'Frame_Feet'), .0015)
# ---- door: lock, handle, loops and hinges
put('Door_Lock_Fine', [turned([(.026, -.034), (.026, .009), (.0245, .012), (.018, .020), (.016, .0205), (.0155, .017), (.003, .017)], at(.655, 1.075, .026), (0, -1, 0), 32)], DARK, 'Door_Lock')
wire('Door_Handle', [bend([at(.655, 1.075, .03), at(.655, 1.075, .085), at(.82, 1.080, .085)], .025, 6)], .011, 14); wire('Door_In_Handle', [bend([(.655 - W, INN, FL + 1.075), (.655 - W, INN + .06, FL + 1.075), (.80 - W, INN + .06, FL + 1.06)], .025, 6)], .010, 14)
wire('Door_Loops', [bend([at(u - .03, z, .024), at(u - .03, z, .045), at(u + .03, z, .045), at(u + .03, z, .024)], .012, 5) for u in (.94, 1.21) for z in (.665, .142)], .005, 10, GREEN); wire('Frame_Feet_Pins', [bend([at(u - .02, .032, .02), at(u - .02, .052, .02), at(u + .02, .052, .02), at(u + .02, .032, .02)], .008, 4) for u in (.55, .89, 1.225, 1.575)], .005, 8)
soft(names(r'Door_(Leaf|Upper|Window_Frame|Window_Rubber|Window_Cover|Window_Cover_Rim|Padlock|Padlock_Plate|Plug|In_Frame|In_Window|In_Pocket)') + ['Frame_Door', 'Frame_Seal', 'Door_Window_Hinge'] + names(r'Door_Hinge_Pin_\d')); soft(names(r'Door_Hinge_\d') + ['Door_Catches', 'Door_Window_Bars'], .002)
# ---- chains: round links that stand across each other
def tie_fine(n, a, b, t):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); m = a.lerp(b, t); up = d.to_track_quat('Z', 'Y'); L = []; arc_ = [math.pi * k / 4 for k in range(5)]
    for p, r in ((a, m - d * .10), (m + d * .10, b)):
        k_ = max(2, int((r - p).length / .045))
        for i in range(k_): c = p.lerp(r, (i + .5) / k_); e = up @ Vector((1, 0, 0) if i % 2 else (0, 1, 0)); L.append(pipe([c + d * (.014 + .0125 * math.sin(w)) + e * .0125 * math.cos(w) for w in arc_] + [c - d * (.014 + .0125 * math.sin(w)) - e * .0125 * math.cos(w) for w in arc_], .0052, 6, True))
    put(n + '_Fine', L, DARK, n)


for s, n in ((-1, 'L'), (1, 'R')): tie_fine(f'Chain_{n}F', (s * (W + .035), B_ - .09, FL + H - .07), (s * (W + .055), B_ - .54, FL + .03), .42); tie_fine(f'Chain_{n}A', (s * (W + .035), A_ + .09, FL + H - .07), (s * (W + .055), A_ + .74, FL + .03), .62)
soft(names(r'Chain_\w+_Tensioner'))
# ---- front: holders, louvre, units with a rounder upper edge
soft(names(r'Mast_Pin_.+') + names('Vent_(Plate|Blank|Lid)') + names('Unit_(Base|Top|Top_Slope)') + ['Duct_Case']); soft(names(r'Mast_Holder_[LR]') + ['Vent_Slats', 'Unit_Top_Lid', 'Unit_Top_Feet'] + names(r'Unit_Latches_-?1'), .002)
arc_ = [(U1 - .30 * (1 - math.sin(t)), Z1 - .42 * (1 - math.cos(t))) for t in (math.pi / 2 * (1 - i / 20) for i in range(21))]; o = prism('Unit_Main_Fine', [(U0, Z0), (U1, Z0)] + arc_ + [(U0, Z1)], 'x', -UW, UW, GREEN, .012); o.modifiers['Bevel'].segments = 3; o.modifiers['Bevel'].angle_limit = math.radians(40); fine(o); smooth(o, 30); PARTS['Unit_Main']['coarse'] = 1
# ---- ladder: posts, treads with rounded edges, raised slots; handrail with more sides. Foot of the antennas
soft(names(r'Ladder_Post_\d')); soft(names(r'Ladder_Step_\d') + ['Ladder_Rail_Brackets'], .002)
wire('Rail_Ladder', [bend([at(RX, 1.50, RY_), at(LX[1] - .10, 1.50, RY_), at(LX[0] + .06, 1.18, RY_), at(LX[0] + .06, .74, RY_), at(RX, .74, RY_)], .06, 7), [at(1.90, 1.355, RY_), at(1.90, .74, RY_)]], .014, 14, GREEN)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o]; print('CABIN new', sum(map(count, NEW)), 'in place of', sum(count(o) for o in PARTS.values() if 'coarse' in o), sorted(((count(o), o.name) for o in NEW), reverse=True)[:14])
