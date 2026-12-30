"""Mine laying trailer MiV 85, after refs "024 Fahrzeugprofil Minenverlegesystem MiV 85" (DSC00596 to 00773, _DSC0866 to 0907). Run by build_kat1.py -- miv with its helpers; the wheels are those of the truck.
Origin on the ground below the axle. Scale from the wheel (1.26 m) on the side views DSC00596, _DSC0878, _DSC0891 and the plate (0.52 m) on _DSC0880: about 5 cm off, parts far from the camera more.
Guesses: the arms of the wheels, the underside, the inside of the chute. The drawbar is set to the height of the truck's coupling.
Names: Support_ = support wheel (bone v_support, goes down), Opener_ = plough in the middle (v_opener), Share_ = the two shares that close the furrow (v_plough), Mine_ = stand-in mine, a model of its own"""
import ast


def borrow(file, *names):
    """functions of the truck's scripts without running those"""
    src = open(os.path.join(HERE, file), encoding='utf8').read()
    for n in ast.parse(src).body:
        if isinstance(n, ast.FunctionDef) and n.name in names: exec(compile(ast.Module([n], []), file, 'exec'), globals())


borrow('outside_details.py', 'plates', 'wires', 'eyes'); borrow('markings.py', 'mark'); borrow('build_kat1.py', 'point'); slot = lambda n: bpy.data.materials.get(n) or mat(n, (.6, .6, .55))
CALLS = {}      # for miv_closeup.py, which makes turned parts, bolts and thin bars again with more sides


def noted(f):
    def g(name, *a, **k): CALLS[name] = (f, a, k); return f(name, *a, **k)
    return g


lathe, studs, wires = noted(lathe), noted(studs), noted(wires)
CHROME, SRED = mat('Chrome', (.45, .45, .43), .35), mat('Signal_Red', (.55, .02, .015), .5); HZ = 1.08; EYE = 3.05      # coupling of the truck
V = Vector; rod = lambda n, a, b, r, m=GREEN: tube(n, [a, b], r, m, res=1)


def block(name, c, size, m=GREEN, bevel=.008, turn=(0, 0, 0)):
    """box by centre and size, turned about its centre (degrees)"""
    o = box(name, *[(-s / 2, s / 2) for s in size], m, bevel); q = Matrix.Rotation(math.radians(turn[2]), 4, 'Z') @ Matrix.Rotation(math.radians(turn[1]), 4, 'Y') @ Matrix.Rotation(math.radians(turn[0]), 4, 'X')
    o.data.transform(Matrix.Translation(c) @ q); return o


def shell(name, rows, m=GREEN, thick=.008):
    """smooth sheet through a grid of points"""
    k = len(rows[0]); o = mesh(name, [p for r in rows for p in r], [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(rows) - 1) for i in range(k - 1)], m)
    for p in o.data.polygons: p.use_smooth = True
    q = o.modifiers.new('Thick', 'SOLIDIFY'); q.thickness = thick; q.offset = 0; return o


def grid(name, x, y, z, m=GREEN, step=.052, long=.115):
    """expanded metal: x may be a function of y"""
    L_ = []; xs = x if callable(x) else (lambda _: x); n = max(1, round((xs((y[0] + y[1]) / 2)[1] - xs((y[0] + y[1]) / 2)[0]) / step)); k = max(2, round((y[1] - y[0]) / (long / 2)))
    for i in range(n):
        L_.append([(xs(yy)[0] + (xs(yy)[1] - xs(yy)[0]) * (i + .5 + (.5 if j % 2 else -.5)) / n, yy, z) for j in range(k + 1) for yy in [y[0] + (y[1] - y[0]) * j / k]])
        L_.append([(xs(yy)[0] + (xs(yy)[1] - xs(yy)[0]) * (i + .5 - (.5 if j % 2 else -.5)) / n, yy, z) for j in range(k + 1) for yy in [y[0] + (y[1] - y[0]) * j / k]])
    return wires(name, L_, .0045, m, .9, 3)


# ---- frame: box beams beside the furrow, spread to the drawbar, thick beam across the rear
for s, n in ((-1, 'L'), (1, 'R')):
    box(f'Frame_Beam_{n}', (s * .55, s * .67), (-1.30, 1.10), (.74, .92)); prism(f'Frame_Fork_{n}', [(s * .11, 1.86), (s * .24, 1.86), (s * .97, 1.16), (s * .97, 1.02), (s * .84, 1.02)], 'z_', .76, .92, GREEN, .008)
    eyes(f'Frame_Eyes_{n}', [((s * (.24 + .73 * t + .012), 1.86 - .70 * t + .012, .84), (s * .72, -.69, 0), (s * .69, .72, 0)) for t in (.25, .55, .85)]); box(f'Frame_Corner_{n}', (s * .90, s * 1.12), (.98, 1.16), (.77, .92), DARK)
    # the wheel hangs on an arm, so that the middle stays free for the plough
    prism(f'Arm_{n}', [(-.12, .55), (.10, .55), (.62, .70), (.62, .84), (.50, .84), (-.12, .73)], 'x', s * .69, s * .745, GREEN, .01); lathe(f'Drum_{n}', [(.10, .70), (.21, .725), (.21, .85), (.12, .86)] if s > 0 else [(.10, -.70), (.21, -.725), (.21, -.85), (.12, -.86)], (0, 0, WR), DARK, 28)
    coil(f'Spring_{n}', (s * .72, -.02, 0), .055, (.73, .98), 6, .012); lathe(f'Arm_Bolt_{n}', [(.05, .66), (.05, .77)] if s > 0 else [(.05, -.66), (.05, -.77)], (0, .56, .77), DARK, 16)
box('Frame_Cross_Front', (-.66, .66), (1.00, 1.12), (.76, .90)); box('Frame_Rear', (-.95, .95), (-1.40, -1.28), (.72, .93), GREEN, .012); prism('Frame_Neck', [(-.24, 1.55), (-.13, 1.88), (.13, 1.88), (.24, 1.55)], 'z_', .70, .93, GREEN, .01)
plates('Frame_Neck_Top', [([(-.62, 1.24, .925), (.62, 1.24, .925), (.15, 1.87, .935), (-.15, 1.87, .935)], (0, 0, .010))], GREEN); eyes('Frame_Eyes_Rear', [((x, -1.401, .84), (1, 0, 0), (0, -1, 0)) for x in (-.66, -.36, .52, .80)])
boxes('Frame_Labels', [((.40, .52), (1.555, 1.56), (.80, .88))], CHROME, .3).data.transform(Matrix.Translation((.545, 1.60, 0)) @ Matrix.Rotation(math.radians(-43.8), 4, 'Z') @ Matrix.Translation((-.46, -1.545, 0)))
# ---- drawbar: flange, stub, link with two hinges, eye
lathe('Bar_Flange', [(.08, 0), (.135, 0), (.135, .025), (.135, .032), (.135, .057), (.08, .057)], (0, 1.87, .82), GREEN, 32, 'y'); studs('Bar_Flange_Bolts', [((.112 * math.cos(a), 1.927, .82 + .112 * math.sin(a)), (0, 1, 0)) for a in (2 * math.pi * k / 10 for k in range(10))], .013, .016)
J2, J1 = V((0, 2.08, .82)), V((0, 2.60, HZ - .01)); u = (J1 - J2).normalized(); rod('Bar_Stub', (0, 1.90, .82), J2, .075); rod('Bar_Link', J2 + u * .05, J1 - u * .05, .066); rod('Bar_Shank', J1, (0, 2.88, HZ), .036)
for i, j in ((2, J2), (1, J1)):
    lathe(f'Bar_Hinge_{i}', [(.02, -.115), (.085, -.11), (.098, -.095), (.098, -.045), (.088, -.04), (.088, .04), (.098, .045), (.098, .095), (.085, .11), (.02, .115)], j, GREEN, 28); studs(f'Bar_Hinge_Nuts_{i}', [(j + V((s * .113, 0, 0)), (s, 0, 0)) for s in (-1, 1)], .036, .024, DARK)
    small(tube(f'Bar_Clamp_{i}', bend([j + V((.13, 0, 0)), j + V((.155, 0, .02)), j + V((.155, -.05, .15))], .02), .014, GREEN, res=1), .3); small(tube(f'Bar_Pin_{i}', [j + V((-.10, .03 + .024 * math.cos(a), .115 + .024 * math.sin(a))) for a in (2 * math.pi * k / 10 for k in range(10))], .005, DARK, True, 1), .1)
lathe('Bar_Collar', [(.036, 2.62), (.058, 2.64), (.058, 2.74), (.036, 2.76)], (0, 0, HZ), GREEN, 20, 'y'); tube('Bar_Eye', [(.062 * math.cos(a), EYE - .012 + .062 * math.sin(a) * 1.25 - .045, HZ) for a in (2 * math.pi * k / 24 for k in range(24))], .023, DARK, True, 2)
w = V((0, -u.z, u.y)); small(tube('Bar_Handle', bend([J2 + u * .16 + w * .06, J2 + u * .16 + w * .16, J2 + u * .40 + w * .16, J2 + u * .40 + w * .06], .03), .012, GREEN, res=1), .4); wires('Bar_Chain', [[J1 + V((-.07, -.02, .10)), J1 - u * .15 + V((-.08, 0, -.01)), J2 + u * .33 + w * .10 + V((-.02, 0, 0))]], .006)
tube('Bar_Cable', bend([(.10, 1.52, 1.03), (.13, 1.78, 1.02), (.14, 2.05, .74), (.12, 2.45, .52), (.10, 2.80, .72), (.09, 2.94, 1.10), (.09, 3.02, 1.16)], .16, 6), .017, BLACK, res=1); lathe('Bar_Plug', [(.02, 0), (.034, .01), (.034, .08), (.02, .09)], (.09, 2.99, 1.16), DARK, 14, 'y')
# ---- support wheel on its screw jack, on the left of the drawbar
SX_, SY_ = -.40, 1.72; lathe('Jack_Tube', [(.052, .62), (.052, 1.22), (.060, 1.225), (.060, 1.27), (.02, 1.275)], (SX_, SY_, 0), GREEN, 20, 'z'); prism('Jack_Bracket', [(SX_ - .02, .74), (SX_ + .30, .76), (SX_ + .30, .92), (SX_ + .06, 1.12), (SX_ - .02, 1.12)], 'y', SY_ - .11, SY_ - .095); prism('Jack_Bracket_2', [(SX_ - .02, .74), (SX_ + .28, .76), (SX_ + .28, .92), (SX_ + .06, 1.12), (SX_ - .02, 1.12)], 'y', SY_ + .045, SY_ + .06)
small(tube('Jack_Crank', bend([(SX_, SY_, 1.27), (SX_, SY_, 1.30), (SX_, SY_ - .19, 1.32), (SX_, SY_ - .20, 1.44)], .02), .011, GREEN, res=1), .4)
lathe('Support_Tube', [(.040, .50), (.040, .90), (.03, .905)], (SX_, SY_, 0), CHROME, 18, 'z'); lathe('Support_Foot', [(.02, .485), (.065, .49), (.065, .515), (.04, .52)], (SX_, SY_, 0), GREEN, 20, 'z'); WC = (SX_, SY_ - .27, .485)
for s in (-1, 1): prism(f'Support_Fork_{s}', [(SY_ + .09, .455), (SY_ + .09, .52), (SY_ - .10, .53), (WC[1] - .04, .52), (WC[1] - .04, .45), (SY_ - .10, .44)], 'x', SX_ + s * .062, SX_ + s * .072)
lathe('Support_Wheel', [(.02, -.05), (.10, -.045), (.16, -.030), (.17, -.050), (.197, -.044), (.205, -.02), (.205, .02), (.197, .044), (.17, .050), (.16, .030), (.10, .045), (.02, .05)], WC, GREEN, 32); studs('Support_Axle', [((SX_ + s * .072, *WC[1:]), (s, 0, 0)) for s in (-1, 1)], .024, .014)
prism('Support_Guard', [(WC[1] - .06, WC[2] + .235), (WC[1] + .06, WC[2] + .235), (WC[1] + .075, WC[2] + .13), (WC[1] + .065, WC[2] + .13), (WC[1] + .052, WC[2] + .225), (WC[1] - .06, WC[2] + .225)], 'x', SX_ - .07, SX_ + .07)
# ---- mudguards of bent sheet, closed on the inside, rubber flaps
OUTL = [(.86, .70), (.83, .82), (.40, 1.42), (-.34, 1.42), (-.80, .80), (-.80, .70)]
for s, n in ((-1, 'L'), (1, 'R')):
    a, b = sorted((s * .765, s * 1.25)); plates(f'Guard_{n}', [([(a, *p), (b, *p), (b, *q), (a, *q)], (0, 0, -.012)) for p, q in zip(OUTL, OUTL[1:])], GREEN)
    lip = [(.80, .72), (.775, .80), (.36, 1.365), (-.30, 1.365), (-.745, .78), (-.745, .70)]; k = s * 1.25; plates(f'Guard_Lip_{n}', [([(k, *p), (k, *q), (k, *q2), (k, *p2)], (-s * .010, 0, 0)) for p, q, p2, q2 in zip(OUTL, OUTL[1:], lip, lip[1:])], GREEN)
    prism(f'Guard_Wall_{n}', [(.80, .80), (.392, 1.405), (-.332, 1.405), (-.77, .80), (-.55, .95), (.55, .95)] if n == 'L' else [(.80, .80), (.392, 1.405), (-.332, 1.405), (-.77, .80)], 'x', s * .755, s * .768)
    box(f'Guard_Flap_{n}', (a + .02, b - .02), (-.812, -.800), (.36, .74), BLACK, 0); boxes(f'Guard_Flap_Bar_{n}', [((a + .02, b - .02), (-.822, -.812), (.70, .74))]); studs(f'Guard_Flap_Bolts_{n}', [((a + .07 + i * .115, -.822, .72), (0, -1, 0)) for i in range(4)], .010, .008)
    eyes(f'Guard_Eyes_{n}', [((s * (1.0 + d * .17), .61, 1.12), (1, 0, 0), (0, .82, .57)) for d in (-1, 1)] + [((s * (1.0 + d * .17), -.57, 1.12), (1, 0, 0), (0, -.80, .6)) for d in (-1, 1)])
    # chock in its holder on the front slope
    e = V((0, -.577, .816)); f = V((0, .816, .577)); c = V((s * 1.0, .60, 1.13)); block(f'Chock_{n}', c + f * .10 + e * .05, (.20, .13, .34), GREEN, .02, (35.3, 0, 0)); block(f'Chock_Holder_{n}', c + f * .10 - e * .02, (.225, .155, .13), DARK, .004, (35.3, 0, 0))
    small(tube(f'Chock_Handle_{n}', bend([c + f * .10 + e * .21 + V((d * .045, 0, 0)) * 1 for d in (-1,)] + [c + f * .10 + e * .27 + V((-.045, 0, 0)), c + f * .10 + e * .27 + V((.045, 0, 0)), c + f * .10 + e * .21 + V((.045, 0, 0))], .015), .007, GREEN, res=1), .2)
    # marker lamps and reflectors
    lathe(f'Marker_F_{n}', [(.02, 0), (.058, 0), (.058, .02), (.046, .025), (.046, .085), (.030, .10), (.005, .102)], (s * .96, 1.16, .845), DARK, 20, 'y'); boxes(f'Reflector_Side_{n}', [(tuple(sorted((s * 1.12, s * 1.126))), (1.01, 1.12), (.825, .870))], ORANGE, .5); boxes(f'Marker_F_Lens_{n}', [((s * .96 - .049, s * .96 + .049), (1.20, 1.228), (.825, .865))], LAMP, .2)
    # rear lamps in their black boxes; the names are those of the truck, the export makes glowing shells of them
    k = s * .97; box(f'Lamp_Box_{n}', (k - .088, k + .088), (-1.43, -1.33), (.70, 1.13), DARK, .006); boxes(f'Lamp_Rim_{n}', [((k - .088, k - .078), (-1.465, -1.43), (.70, 1.13)), ((k + .078, k + .088), (-1.465, -1.43), (.70, 1.13)), ((k - .088, k + .088), (-1.475, -1.43), (1.12, 1.13))], DARK)
    box(f'Rear_Turn_{n}', (k - .055, k + .055), (-1.452, -1.43), (.90, 1.00), ORANGE, .008); box(f'Rear_Light_{n}', (k - .055, k + .055), (-1.452, -1.43), (.745, .895), RED, .008); lathe(f'Rear_Reflector_{n}', [(.036, 0), (.036, -.010), (.004, -.012)], (k, -1.43, 1.06), RED, 18, 'y')
    boxes(f'Reflector_Rear_Side_{n}', [(tuple(sorted((k + s * .088, k + s * .094))), (-1.42, -1.34), (.735, .785))], ORANGE, .5); small(tube(f'Rear_Bow_{n}', bend([(s * .80, -1.31, .92), (s * .80, -1.31, 1.18), (s * .80, -1.40, 1.18), (s * .80, -1.40, .92)], .045), .016, DARK, res=1), .6)
    rod(f'Triangle_Rod_{n}', (s * .92, -1.37, .72), (s * .92, -1.37, .46), .012, DARK); q = [(s * .92 - .085, .33), (s * .92 + .085, .33), (s * .92, .475)]; prism(f'Triangle_{n}', q, 'y', -1.385, -1.377, DARK); prism(f'Triangle_Red_{n}', [(s * .92 + (x - s * .92) * .84, .378 + (z - .378) * .84) for x, z in q], 'y', -1.389, -1.385, RED)
# ---- plate, convoy cross, handles at the rear
prism('Plate_Panel', fillet([(-.33, .90), (.33, .90), (.33, 1.23), (-.33, 1.23)], (0, 0, .05, .05)), 'y', -1.365, -1.355); tube('Plate_Bow', bend([(-.33, -1.36, .92), (-.33, -1.36, 1.23), (.33, -1.36, 1.23), (.33, -1.36, .92)], .06), .016, GREEN, res=1); studs('Plate_Lamps', [((x, -1.366, 1.175), (0, -1, 0)) for x in (-.13, .13)], .034, .05, GREEN, 16, .2)
R, U = V((1, 0, 0)), V((0, 0, 1)); c = V((0, -1.369, 1.065)); boxes('Plate_Back', [((-.272, .272), (-1.369, -1.365), (1.008, 1.122))], WHITE, 1); mark('Mark_Plate_Rear', c, R, U, .54, .11, slot('Number_Plate'), (0, 1 - .11 / .54, 1, .11 / .54), .001)
for i, x in enumerate((.385, .485, .580, .725, .820, .918)): mark(f'Mark_Rear_{i + 1}', c + R * (x - .5) * .54, R, U, .052, .084, slot(f'Plate_Digit{i + 1}'), lift=.002)
guide_cross(0, -1.402, .800)
for s, n in ((-1, 'L'), (1, 'R')): lathe('Convoy_Lens_' + n, [(.022, 0), (.022, -.012), (.004, -.014)], (s * .60, -1.402, .885), RED, 14, 'y')
small(tube('Rear_Lever_L', bend([(-.45, -1.43, .74), (-.45, -1.44, .90), (-.45, -1.47, .93)], .02), .013, SRED, res=1), .4); small(tube('Rear_Lever_R', bend([(.40, -1.43, .80), (.56, -1.43, .80), (.56, -1.43, .89), (.40, -1.43, .89)], .02), .011, SRED, True, 1), .4)
small(tube('Rear_Step', bend([(.62, -1.34, .74), (.62, -1.36, .47), (.90, -1.36, .47), (.90, -1.34, .74)], .06), .016, DARK, res=1), 1); small(tube('Front_Step', bend([(.52, 1.42, .78), (.55, 1.47, .52), (.80, 1.24, .52), (.77, 1.19, .78)], .05), .016, GREEN, res=1), 1)
# ---- walkway on the right
grid('Walk_Mesh', (.18, .74), (-1.20, .92), .955); boxes('Walk_Frame', [((.165, .185), (-1.21, .93), (.925, .965)), ((.735, .755), (-1.21, .93), (.925, .965))] + [((.18, .74), (y - .012, y + .012), (.925, .953)) for y in (-1.20, -.50, .20, .92)], GREEN, 1)
grid('Walk_Mesh_Front', lambda y: (.24, .92 - .92 * (y - .95)), (.95, 1.28), .955); wires('Walk_Edge', [[(.24, .95, .955), (.92, .95, .955), (.61, 1.28, .955), (.24, 1.28, .955), (.24, .95, .955)]], .013, GREEN, 1, 5)
lathe('Tube_Black', [(.02, -.32), (.085, -.315), (.085, .30), (.092, .305), (.092, .335), (.02, .34)], (.66, .16, 1.055), DARK, 24, 'y'); plates('Tube_Straps', [([(.565, y, .965), (.755, y, .965), (.755, y, .98), (.565, y, .98)], (0, .03, 0)) for y in (-.05, .33)])
# ---- operator: saddle on rubber balls over the right wheel, desk behind it, facing the seat. He sits facing the walkway, so the desk is at his left hand
SC = V((1.0, .02, 1.56)); rows = []
for i in range(9):
    e = i / 8; r = []
    for j in range(33):
        a = 2 * math.pi * j / 32; x, y = e * math.cos(a), e * math.sin(a); back = max(0, x) ** 2 * (1 - .35 * abs(y))
        r.append(SC + V((.205 * x * (1 - .16 * max(0, -math.cos(a)) * abs(math.sin(a))), .245 * y * (1 - .16 * max(0, -x)), .060 * e ** 2.6 * abs(math.sin(a)) + .012 * e ** 3 + .085 * back + .03 * max(0, -x) * max(0, 1 - 4 * abs(y)) - .012 * (1 - e))))
    rows.append(r)
shell('Seat_Pan', rows, BLACK, .018)['size'] = 1; box('Seat_Plate', (.85, 1.13), (-.13, .17), (1.505, 1.535), GREEN, .006); studs('Seat_Bolts', [((.93, y, 1.537), (0, 0, 1)) for y in (-.09, .13)], .012, .008)
for i, (x, y) in enumerate(((.86, .02), (1.12, -.13), (1.12, .17))): lathe(f'Seat_Ball_{i}', [(.02, -.050), (.040, -.040), (.052, -.012), (.054, 0), (.052, .012), (.040, .040), (.02, .050)], (x, y, 1.468), BLACK, 18, 'z'); lathe(f'Seat_Ball_Ring_{i}', [(.056, -.012), (.062, -.012), (.062, .012), (.056, .012)], (x, y, 1.468), DARK, 18, 'z')
# desk: x along the panel, y up the panel, z out of it, towards the seat
D = Matrix.Translation((1.0, -.54, 1.47)) @ Matrix(((-1, 0, 0), (0, -math.sin(math.radians(35)), math.cos(math.radians(35))), (0, math.cos(math.radians(35)), math.sin(math.radians(35))))).to_4x4()


def desk(o): o.data.transform(D); return o


desk(box('Desk_Box', (-.235, .235), (-.17, .17), (-.24, .0), GREEN, .010)); desk(box('Desk_Panel', (-.215, .215), (-.145, .15), (0, .006), GREEN, .003)); desk(box('Desk_Lid', (-.20, .05), (-.02, .16), (-.38, -.24), GREEN, .012)); desk(boxes('Desk_Strap', [((-.13, -.09), (-.024, .164), (-.385, -.235))], DARK, .3))
desk(boxes('Desk_Gauge', [((.045, .125), (-.095, .005), (.006, .014))], BLACK, .1)); desk(boxes('Desk_Gauge_Face', [((.055, .115), (-.080, -.005), (.014, .016))], WHITE, .1))
for i, (x, y, m) in enumerate(((-.165, .10, GREEN), (-.095, .10, CHROME), (-.025, .10, BLACK), (.045, .10, BLACK), (.105, .10, CHROME), (.170, .10, BLACK), (.170, -.01, SRED), (.170, -.075, BLACK))): desk(lathe(f'Desk_Knob_{i}', [(.017, .006), (.017, .014), (.012, .016), (.012, .034), (.003, .036)], (x, y, 0), m, 14, 'z'))
T_ = lambda pts: [D @ V(p) for p in pts]; tube('Desk_Rail', bend(T_([(-.235, -.08, -.05), (-.285, -.08, .03), (-.285, .23, .03), (.285, .23, .03), (.285, -.08, .03), (.235, -.08, -.05)]), .05), .012, GREEN, res=1)
for s in (-1, 1): prism(f'Desk_Leg_{s}', [(-.46, 1.24), (-.52, 1.33), (-.76, 1.22), (-.70, 1.12), (-.62, 1.10)], 'x', 1.0 + s * .20, 1.0 + s * .215)
for i, x in enumerate((-.11, .0, .11)): tube(f'Desk_Cable_{i}', bend([D @ V((x, -.12, -.24)), D @ V((x, -.16, -.32)), (1.0 + x, -.85, 1.02), (.98 + x * .6, -.90, .92)], .08), .017, BLACK, res=1); lathe(f'Desk_Plug_{i}', [(.02, 0), (.028, .005), (.028, .06), (.02, .065)], D @ V((x, -.12, -.30)), DARK, 14, 'z')
tube('Desk_Spiral', [(.735 + .028 * math.cos(a), -.66 + .028 * math.sin(a), 1.62 - .62 * a / (2 * math.pi * 14)) for a in (2 * math.pi * k / 8 for k in range(8 * 14 + 1))], .007, BLACK, res=0)
# ---- boxes at the rear
prism('Box_Left', [(-.88, .96), (-.30, .96), (-.30, 1.28), (-.88, 1.28)], 'y', -1.20, -.86, GREEN, .008); box('Box_Left_Lid', (-.89, -.29), (-1.215, -.845), (1.28, 1.30), GREEN, .006); boxes('Box_Left_Door', [((-.886, -.88), (-1.14, -.90), (1.02, 1.22))]); boxes('Box_Left_Feet', [((-.84, -.80), (-1.18, -.90), (.92, .96)), ((-.38, -.34), (-1.18, -.90), (.92, .96))])
for y in (-1.08, -.96): small(tube(f'Box_Left_Catch_{y}', [(-.892, y, 1.12), (-.90, y, 1.24), (-.905, y, 1.31)], .008, SRED, res=1), .3)
box('Junction', (-.78, -.46), (-1.345, -1.20), (.97, 1.22), DARK, .010)
for i, z in enumerate((1.02, 1.08, 1.14)): tube(f'Junction_Cable_{i}', bend([(-.46, -1.28, z), (-.38, -1.28, z), (-.34, -1.24, z - .06), (-.30, -1.12, .95)], .06), .014, BLACK, res=1); tube(f'Junction_Lead_{i}', bend([(-.78, -1.28, z), (-.86, -1.28, z), (-.90, -1.33, .99 + i * .03)], .05), .012, BLACK, res=1)
prism('Box_Right', [(.62, .97), (1.14, .97), (1.14, 1.21), (.62, 1.21)], 'y', -1.26, -.90, DARK, .008); box('Box_Right_Lid', (.61, 1.15), (-1.27, -.89), (1.21, 1.226), DARK, .005); boxes('Box_Right_Latches', [((x - .012, x + .012), (-1.285, -1.26), (1.10, 1.22)) for x in (.72, 1.04)], CHROME, .2); boxes('Box_Right_Feet', [((x - .02, x + .02), (-1.25, -.92), (.90, .97)) for x in (.68, 1.08)], DARK)
# ---- hydraulic tank inside the left wheel
box('Hydraulic_Tank', (-.74, -.40), (-.52, -.08), (.95, 1.54), GREEN, .012); box('Hydraulic_Lid', (-.755, -.385), (-.535, -.065), (1.54, 1.555)); lathe('Hydraulic_Cap', [(.055, 0), (.055, .05), (.045, .06), (.004, .06)], (-.64, -.18, 1.555), SRED, 20, 'z'); lathe('Hydraulic_Filter', [(.05, 0), (.05, .06), (.035, .065), (.035, .12), (.004, .125)], (-.50, -.40, 1.555), GREEN, 18, 'z')
studs('Hydraulic_Bolts', [((x, y, 1.555), (0, 0, 1)) for x in (-.735, -.405) for y in (-.51, -.40, -.30, -.20, -.09)], .008, .006); boxes('Hydraulic_Sight', [((-.398, -.392), (-.46, -.43), (1.05, 1.45))], RED, .3)
for i in range(4): tube(f'Hose_{i}', bend([(-.42, -.86, 1.02 + .05 * i), (-.32, -.72, 1.05 + .05 * i), (-.24 + .02 * i, -.48, 1.16 + .06 * i), (-.22, -.18, 1.02 + .04 * i), (-.24, .02, .96)], .16, 6), .018, BLACK, res=1)
tube('Hose_Blue', bend([(-.45, -.10, 1.30), (-.43, .10, 1.52), (-.42, .52, 1.50), (-.37, .92, 1.27), (-.355, 1.050, 1.175)], .14, 6), .026, mat('Kit', (.05, .11, .20), .6), res=2)
# ---- diesel engine by Hatz on the left in front
box('Engine_Bed', (-.98, -.50), (.92, 1.42), (.92, .975), GREEN, .006); box('Engine_Block', (-.93, -.70), (1.02, 1.24), (1.00, 1.30), GREEN, .025); boxes('Engine_Fins', [((-.925, -.705), (1.035, 1.225), (1.30 + i * .017, 1.309 + i * .017)) for i in range(8)], GREEN, .5); box('Engine_Head', (-.935, -.695), (1.025, 1.235), (1.435, 1.50), GREEN, .02)
lathe('Engine_Cover', [(.004, -.945), (.05, -.945), (.052, -.93), (.09, -.93)], (0, 1.13, 1.14), GREEN, 20); wires('Engine_Push_Rods', [[(-.94, 1.09 + d, 1.0), (-.94, 1.09 + d, 1.46)] for d in (0, .07)], .012, GREEN, .3, 6); lathe('Engine_Plug', [(.02, -.96), (.02, -.93)], (0, 1.13, 1.02), SRED, 12)
lathe('Engine_Bell', [(.10, -.70), (.17, -.69), (.17, -.52), (.10, -.44), (.09, -.40)], (0, 1.13, 1.14), GREEN, 28); block('Engine_Pump', (-.34, 1.13, 1.14), (.18, .15, .15), GREEN, .015); lathe('Engine_Pump_Port', [(.03, 1.21), (.03, 1.29)], (-.34, 1.13, 0), CHROME, 12, 'z')
box('Engine_Tank', (-.72, -.42), (.96, 1.30), (1.36, 1.56), BLACK, .05); lathe('Engine_Tank_Cap', [(.032, 1.56), (.032, 1.59), (.004, 1.595)], (-.55, 1.13, 0), BLACK, 16, 'z')
lathe('Engine_Filter', [(.05, 1.18), (.07, 1.19), (.07, 1.42), (.075, 1.425), (.075, 1.45), (.04, 1.47)], (-.90, 1.32, 0), BLACK, 24, 'z'); lathe('Engine_Filter_Label', [(.0712, 1.24), (.0712, 1.36)], (-.90, 1.32, 0), WHITE, 24, 'z', False); tube('Engine_Intake', bend([(-.90, 1.32, 1.46), (-.90, 1.32, 1.53), (-.82, 1.22, 1.53), (-.80, 1.18, 1.46)], .05), .028, BLACK)
lathe('Engine_Muffler', [(.03, 1.18), (.070, 1.20), (.070, 1.46), (.02, 1.47)], (-.88, .90, 0), DARK, 24, 'z'); wires('Engine_Muffler_Cage', [[(-.88 + .080 * math.cos(a), .90 + .080 * math.sin(a), z) for a in (2 * math.pi * k / 16 for k in range(17))] for z in [1.24 + i * .03 for i in range(9)]] + [[(-.88 + .080 * math.cos(a), .90 + .080 * math.sin(a), z) for z in (1.24, 1.48)] for a in (2 * math.pi * k / 16 for k in range(16))], .003, DARK, .9, 3)
tube('Engine_Exhaust', bend([(-.88, .90, 1.20), (-.88, .86, 1.12), (-.96, .82, 1.06), (-.96, .82, .62), (-1.02, .82, .56)], .05), .022, DARK); wires('Engine_Exhaust_Cage', [[(-.96 + .045 * math.cos(a), .82 + .045 * math.sin(a), z) for a in (2 * math.pi * k / 10 for k in range(11))] for z in [.72 + i * .035 for i in range(12)]] + [[(-.96 + .045 * math.cos(a), .82 + .045 * math.sin(a), z) for z in (.72, 1.12)] for a in (2 * math.pi * k / 10 for k in range(10))], .003, DARK, .7, 3)
tube('Engine_Guard', bend([(-.97, .96, .96), (-.97, .96, 1.62), (-.97, 1.40, 1.62), (-.97, 1.40, .96)], .09), .019, GREEN); box('Gauge_Box', (-1.0, -.95), (1.41, 1.60), (.94, 1.17), GREEN, .006)
lathe('Gauge', [(.045, -1.006), (.045, -1.0)], (0, 1.46, 1.09), WHITE, 22); lathe('Gauge_Ring', [(.045, -1.012), (.055, -1.012), (.055, -1.0)], (0, 1.46, 1.09), GREEN, 22, caps=False); lathe('Gauge_Valve', [(.008, -1.0), (.008, -1.03), (.034, -1.03), (.034, -1.042), (.004, -1.045)], (0, 1.555, 1.04), SRED, 16)
# plate that hangs beside the engine as a shield, in a frame of tube
tube('Shield_Frame', bend([(-.995, .80, .80), (-.995, .80, .24), (-.995, 1.32, .24), (-.995, 1.32, .80)], .05), .013, GREEN); box('Shield', (-.998, -.992), (.81, 1.31), (.28, .70), GREEN, 0)
# ---- chute: two inclined posts carry it; it reaches over the tailgate into the bed of the truck, the mines slide down to the rear
A0, A1 = V((0, .22, 1.08)), V((0, 3.42, 3.18)); q = (A1 - A0).normalized(); up = V((0, -q.z, q.y)); P_ = lambda t, x, h: A0 + q * t + V((x, 0, 0)) + up * h; LEN = (A1 - A0).length
beam = lambda name, x, t, h, m=GREEN, s=None: plates(name, [([P_(t[0], x[0], h[0]), P_(t[1], x[0], h[0]), P_(t[1], x[0], h[1]), P_(t[0], x[0], h[1])], (x[1] - x[0], 0, 0))], m, s)
for s, n in ((-1, 'L'), (1, 'R')):
    x = tuple(sorted((s * .195, s * .207))); beam(f'Chute_Side_{n}', x, (1.42, LEN), (0, .15)); beam(f'Chute_Trough_{n}', x, (0, 1.42), (-.12, .21)); beam(f'Chute_Flange_{n}', tuple(sorted((s * .165, s * .207))), (1.42, LEN), (.146, .154)); rod(f'Chute_Pull_{n}', P_(1.5, s * .19, -.10), P_(LEN - .5, s * .19, -.10), .012, DARK)
    beam(f'Chute_Wing_{n}', x, (1.10, 1.46), (.20, .36)); beam(f'Chute_Foot_{n}', x, (LEN - 1.25, LEN - 1.05), (-.13, 0)); beam(f'Chute_Foot_2_{n}', x, (LEN - .12, LEN), (-.13, 0))
beam('Chute_Floor', (-.195, .195), (0, 1.42), (-.12, -.108)); beam('Chute_Floor_Edge', (-.205, .205), (1.40, 1.42), (-.12, .02)); wires('Chute_Bars', [[P_(1.40, x, .0), P_(LEN, x, .0)] for x in (-.13, -.045, .045, .13)], .010, DARK, 2, 6)
for i, t in enumerate((1.44, 2.1, 2.62, 3.2, LEN - .03)): beam(f'Chute_Rung_{i}', (-.2, .2), (t, t + .05), (-.03, -.02), DARK)
tube('Chute_Hook', bend([P_(1.2, -.215, .36), P_(1.2, -.235, .30), P_(1.2, -.235, .15), P_(1.17, -.235, .11)], .02), .010, SRED, res=1); small(tube('Chute_Handle', bend([P_(1.78, .215, .14), P_(1.78, .27, .14), P_(1.45, .27, .14), P_(1.45, .215, .14)], .03), .012, GREEN, res=1), .5)
for s, n in ((-1, 'L'), (1, 'R')):      # posts: lower part upright from the frame, upper part leans forward, with a screen
    a, b = V((s * .30, 1.24, 1.16)), V((s * .30, 1.62, 1.98)); d = (b - a).normalized(); e = V((0, d.z, -d.y)); X = V((s * .025, 0, 0))
    box(f'Post_Base_{n}', (s * .235, s * .365), (1.14, 1.34), (.92, 1.15)); box(f'Post_Foot_{n}', (s * .22, s * .38), (1.12, 1.36), (1.15, 1.17), DARK, .003)
    plates(f'Post_{n}', [([a + e * o - X, b + e * o - X, b + e * (o + .010) - X, a + e * (o + .010) - X], X * 4) for o in (-.105, .095)] + [([a - e * .10 - X, b - e * .10 - X, b + e * .10 - X, a + e * .10 - X], X * .4)], GREEN); L_ = []
    for i in range(6): o = -.055 + i * .022; L_.append([a + d * .22 + e * o + X * 2.6, a + d * .86 + e * o + X * 2.6])
    for i in range(26): t = .22 + i * .0256; L_.append([a + d * t - e * .06 + X * 2.6, a + d * t + e * .06 + X * 2.6])
    wires(f'Post_Screen_{n}', L_, .003, DARK, .9, 3); lathe(f'Post_Bearing_{n}', [(.05, -.095 * s), (.05, .10 * s), (.03, .11 * s)], b - d * .07, DARK, 18)
box('Cabin_Box', (-.18, .18), (1.16, 1.44), (.95, 1.30), GREEN, .010); box('Socket_Box', (-.26, .26), (1.48, 1.64), (.95, 1.08), GREEN, .010); lathe('Socket_Cap', [(.035, 0), (.035, .03), (.02, .04)], (.05, 1.64, 1.02), GREEN, 16, 'y'); lathe('Horn', [(.02, 0), (.055, .01), (.075, .03), (.075, .045), (.03, .05)], (-.30, 1.50, 1.02), GREEN, 20)
plates('Step_Plate', [([(.24, 1.42, 1.055), (.56, 1.24, 1.055), (.62, 1.34, 1.055), (.30, 1.62, 1.055)], (0, 0, .010))]); boxes('Step_Plate_Feet', [((.30, .315), (1.44, 1.58), (.93, 1.055)), ((.56, .575), (1.26, 1.34), (.93, 1.055))])
# catcher behind the lower end: stops the mine and lets it down into the furrow
CA, CB = V((0, .16, 1.04)), V((0, -.24, 1.66)); d = (CB - CA).normalized(); n_ = V((0, d.z, -d.y))
plates('Catcher', [([CA + V((s * .19, 0, 0)), CB + V((s * .19, 0, 0)), CB + V((s * .19, 0, 0)) + n_ * .09, CA + V((s * .19, 0, 0)) + n_ * .09], (-s * .010, 0, 0)) for s in (-1, 1)] + [([CA + V((-.19, 0, 0)), CB + V((-.19, 0, 0)), CB + V((-.08, 0, 0)), CA + V((-.08, 0, 0))], n_ * .008), ([CA + V((.08, 0, 0)), CB + V((.08, 0, 0)), CB + V((.19, 0, 0)), CA + V((.19, 0, 0))], n_ * .008), ([CA + V((-.08, 0, 0)), CA + V((-.08, 0, 0)) + d * .30, CA + V((.08, 0, 0)) + d * .30, CA + V((.08, 0, 0))], n_ * .008), ([CB + V((-.08, 0, 0)) - d * .12, CB + V((-.08, 0, 0)), CB + V((.08, 0, 0)), CB + V((.08, 0, 0)) - d * .12], n_ * .008)])
lathe('Catcher_Gauge', [(.03, 0), (.03, .012), (.004, .013)], CA + d * .36 + n_ * .012, WHITE, 16, 'y'); block('Catcher_Drive', CA + d * .30 - n_ * .12, (.22, .20, .34), DARK, .03, (-33, 0, 0))
box('Shaft_Box', (-.21, .21), (-.24, .20), (.62, 1.04), GREEN, .010); rod('Frame_Cylinder_L', (-.44, .90, .96), (-.44, .30, .92), .045); rod('Frame_Cylinder_Rod_L', (-.44, .30, .92), (-.44, -.02, .88), .020, CHROME); rod('Frame_Cylinder_R', (.42, .90, .88), (.42, .30, .84), .045); rod('Frame_Cylinder_Rod_R', (.42, .30, .84), (.42, -.02, .80), .020, CHROME); box('Frame_Cross_Mid', (-.56, .56), (-.72, -.62), (.78, .90))
small(tube('Frame_Lever', bend([(.10, -.78, .92), (.10, -.80, 1.16), (.10, -.84, 1.20)], .02), .012, SRED, res=1), .4)
# ---- plough in the middle: a keel that opens the furrow, hollow at the rear, where the mine comes out
sec = [(.92, .010, .010, .60, .78), (.66, .045, .070, .44, .78), (.30, .110, .160, .36, .78), (-.10, .165, .205, .34, .76), (-.55, .180, .235, .34, .72), (-.90, .205, .290, .33, .60)]
for s, n in ((-1, 'L'), (1, 'R')): shell(f'Opener_Side_{n}', [[(s * (a + (b - a) * t ** 1.3), y, z0 + (z1 - z0) * t) for t in (0, .2, .45, .7, 1)] for y, a, b, z0, z1 in sec], GREEN, .014)
shell('Opener_Sole', [[(-a, y, z0), (0, y, z0 - .008), (a, y, z0)] for y, a, b, z0, z1 in sec[:4]], GREEN, .014); box('Opener_Beam', (-.05, .05), (.10, .86), (.70, .80), GREEN, .008); box('Opener_Rail', (-.06, .06), (-.60, -.28), (.42, .78), GREEN, .008); lathe('Opener_Hinge', [(.04, -.50), (.055, -.49), (.055, .49), (.04, .50)], (0, .86, .74), GREEN, 18)
# ---- two shares throw the earth back over the mine; in front they hang on springs, behind a tube bow keeps them in shape
HY, HZ_ = -1.06, .66
for s, n in ((-1, 'L'), (1, 'R')):
    path = [V(p) for p in bend([(s * .60, HY - .06, .60), (s * .80, HY - .30, .60), (s * .83, HY - .62, .57), (s * .66, HY - .96, .50), (s * .06, HY - 1.03, .43)], .20, 7)]; tube(f'Share_Bow_{n}', path, .026, GREEN)
    acc = [0.]
    for p, q in zip(path, path[1:]): acc.append(acc[-1] + (q - p).length)
    def at(t):
        d = t * acc[-1]; i = max(k for k in range(len(acc) - 1) if acc[k] <= d + 1e-9); return path[i].lerp(path[i + 1], min(1, (d - acc[i]) / max(1e-9, acc[i + 1] - acc[i])))
    rows = []
    for j in range(13):      # from the front edge at the knuckle to the bow, hollow like a scoop
        k = j / 12; rows.append([V((s * (.56 - .14 * q), HY - .02 - .03 * q, .57 - .03 * q)).lerp(at(.12 + .88 * q), k) - V((0, 0, .13 * math.sin(math.pi * k) * (.35 + .65 * math.sin(math.pi * q)))) for q in (i / 12 for i in range(13))])
    shell(f'Share_{n}', rows, GREEN, .010)
    boxes(f'Share_Tip_{n}', [(tuple(sorted((s * .06, s * .30))), (HY - 1.01, HY - .90), (.425, .437))]); prism(f'Share_Arm_{n}', [(HY + .30, .70), (HY + .30, .62), (HY - .12, .52), (HY - .20, .56), (HY - .10, .62)], 'x', s * .46, s * .50); coil(f'Share_Spring_{n}', (s * .56, HY - .02, 0), .040, (.56, .74), 6, .010); lathe(f'Share_Knuckle_{n}', [(.03, .38), (.045, .385), (.045, .62), (.03, .625)] if s > 0 else [(.03, -.38), (.045, -.385), (.045, -.62), (.03, -.625)], (0, HY, HZ_), GREEN, 16)
# ---- stand-in for the anti-tank mine DM31 (_DSC0903, 0904): 0.31 m across, 0.13 m high, simple on purpose
lathe('Mine_Body', [(.02, 0), (.09, 0), (.135, .035), (.155, .070), (.155, .100), (.146, .114), (.118, .120), (.112, .114), (.080, .114), (.074, .126), (.02, .128)], (3, 0, 0), GREEN, 28, 'z'); studs('Mine_Fuze', [((3, 0, .127), (0, 0, 1))], .022, .006, DARK, 12)
O_ = bpy.data.objects; O_['Mine_Body']['size'] = 2; O_['Mine_Fuze']['size'] = .6
# ---- the truck's load (_DSC0907): four mesh cages with 18 mines each, 1.10 x 0.72 m, on its own origin (middle of the front edge, on the floor of the bed). Size of the cages estimated
for i, (cx, cy) in enumerate(((-.58, -.38), (.58, -.38), (-.58, -1.16), (.58, -1.16))):
    X0, X1, Y0, Y1 = cx - .55, cx + .55, cy - .36, cy + .36; B_ = 6; W_ = []      # beside the trailer, moved to its origin by the export
    v, f_ = [], []
    for l in range(3):
        for p in range(3):
            for q in range(2):
                c = (cx + (p - 1) * .345, cy + (q - .5) * .345, .07 + l * .142); k = len(v); v += [(c[0] + r * math.cos(2 * math.pi * j / 12), c[1] + r * math.sin(2 * math.pi * j / 12), c[2] + z) for r, z in ((.09, 0), (.155, .06), (.155, .10), (.118, .125)) for j in range(12)]
                f_ += [(k + a * 12 + j, k + a * 12 + (j + 1) % 12, k + a * 12 + 12 + (j + 1) % 12, k + a * 12 + 12 + j) for a in range(3) for j in range(12)] + [tuple(range(k + 36, k + 48))]
    mesh(f'Load_Mines_{i}', v, f_, GREEN)['size'] = 3; boxes(f'Load_Pallet_{i}', [((X0, X1), (y, y + .09), (0, .06)) for y in (Y0, cy - .045, Y1 - .09)], WOOD, 3)
    for z in (.07, .19, .31, .43, .55): W_.append([(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z), (X0, Y0, z)])
    for k in range(12): x = X0 + (X1 - X0) * k / 11; W_ += [[(x, Y0, .07), (x, Y0, .55)], [(x, Y1, .07), (x, Y1, .55)]]
    for k in range(8): y = Y0 + (Y1 - Y0) * k / 7; W_ += [[(X0, y, .07), (X0, y, .55)], [(X1, y, .07), (X1, y, .55)]]
    wires(f'Load_Cage_{i}', W_, .0035, DARK, 1, 3); boxes(f'Load_Posts_{i}', [((x - .012, x + .012), (y - .012, y + .012), (0, .57)) for x in (X0, X1) for y in (Y0, Y1)] + [((X0, X1), (y - .012, y + .012), (.55, .575)) for y in (Y0, Y1)], GREEN, 3)
for o in list(col.objects):
    if o.name.startswith('Load_'): o.data.transform(Matrix.Translation((6, 0, 0)))
for n, p in {'P_load': (6, 0, 0), 'P_eye': (0, EYE - .07, HZ), 'P_operator': (1.0, .02, 1.59), 'P_support': (SX_, SY_, .5), 'P_opener': (0, .86, .74), 'P_plough': (0, HY, HZ_), 'P_drop': (0, -1.25, 0), 'P_com': (0, .12, .85), 'P_desk': tuple(D @ V((0, 0, .02))), 'P_exhaust': (-1.03, .82, .55), 'P_mine': (3, 0, 0), 'P_getin': (1.95, -.35, 0), 'P_walk': (.45, .05, .96), 'P_jack': (SX_, SY_, 1.2)}.items(): point(n, p)
exec(compile(open(os.path.join(HERE, 'miv_closeup.py'), encoding='utf8').read(), 'miv_closeup.py', 'exec'), dict(globals()))
