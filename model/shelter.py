"""Cabin FM2 (Dornier, Zeppelin; 4.25 x 2.20 x 2.07 m) on the bed of the 7 t, in the truck's coordinates. After refs/fm2, all sides and roof (mostly richtfunk_02 to 10, ladder dorniso_04 and leiter), and refs/ulrich7/041 for its place on the truck, the chains and the two units in front of it.
Run by build_kat1.py -- shelter with its helpers. Sizes from the rectified photos, about 2 cm off. Guesses: width, front and back of the two units (only seen from the left), length of the antennas. The equipment of real command posts differs a lot.
Names: Door_ = the door, turns around its hinge (a model of its own, with the window), Room_ = inside (shelter_room.py, its own too), Unit_ = units in front, Ladder_, Rail_Ladder = models of their own, Chain_, Antenna_ = a model of its own (only for the command post)"""
import ast
import camo_shelter as CS


def borrow(file, *names):
    """functions of the truck's scripts without running those"""
    src = open(os.path.join(HERE, file), encoding='utf8').read()
    for n in ast.parse(src).body:
        if isinstance(n, ast.FunctionDef) and n.name in names: exec(compile(ast.Module([n], []), file, 'exec'), globals())


borrow('outside_details.py', 'plates', 'wires'); borrow('build_kat1.py', 'point'); MINT = mat('Mint', (.33, .47, .33), .6); V = Vector
W, H, A_, B_, FL = CS.WIDE / 2, CS.TALL, CS.REAR, CS.FRONT, CS.FLOOR; YELLOW = mat('Light_Orange', (.7, .3, .01), .5) if not bpy.data.materials.get('Light_Orange') else bpy.data.materials['Light_Orange']
at = lambda u, z, d=0.: (u - W, A_ - d, FL + z)      # on the rear: from the left edge of the photo, above the bottom, how far it stands out


def panel(name, u, z, d, r=.02, m=GREEN, bevel=.006, base=0.):
    """plate with round corners on the rear"""
    return prism(name, rect([k - W for k in u], [FL + k for k in z], r), 'y', A_ - d, A_ - base + .01, m, bevel)


def ring(name, u, z, r, rad, m=GREEN, d=0.):
    """round bar along an outline on the rear"""
    return tube(name, [(x, A_ - d, y) for x, y in rect([k - W for k in u], [FL + k for k in z], r)], rad, m, True, 2)


# ---- shell: sandwich panels, edge profiles with rivets, corner castings
TH = .05; shell = box('Shell', (-W, W), (A_, B_), (FL + .01, FL + H), GREEN, 0); E_ = .035
DOOR, PANE = ((.575, 1.505), (.095, 1.965)), ((.838, 1.272), (1.457, 1.700))      # openings of door and window


def carve(o, tool):
    """cut away, the new faces take the material of the tool"""
    q = o.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = tool; q.solver = 'EXACT'; q.material_mode = 'TRANSFER'
    if len(o.modifiers) > 1: bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier='b', index=0)
    bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(tool)


def opening(k, r, m, y0=.3, y1=.3): return prism('Tool', rect([v - W for v in k[0]], [FL + v for v in k[1]], r), 'y', A_ - y0, A_ + y1, m)


carve(shell, box('Tool', (-W + TH, W - TH), (A_ + TH, B_ - TH), (FL + .06, FL + H - TH), MINT, 0)); carve(shell, opening(DOOR, .11, DARK))
for s, n in ((-1, 'L'), (1, 'R')):
    X = (s * (W - .01), s * (W + .004)); boxes(f'Shell_Edges_{n}', [(X, (A_ + .1, B_ - .1), (FL + H - E_, FL + H - .002)), (X, (A_ + .1, B_ - .1), (FL + .012, FL + E_ + .012))] + [(X, (y, y + E_), (FL + .1, FL + H - .1)) for y in (A_ + .002, B_ - E_ - .002)], GREEN, 1)
    k = [A_ + .22 + i * .1225 for i in range(32)]; studs(f'Shell_Rivets_{n}', [((s * (W + .004), y, z), (s, 0, 0)) for y in k for z in (FL + H - .018, FL + .03)] + [((s * (W + .004), y, FL + .22 + i * .125), (s, 0, 0)) for y in (A_ + .02, B_ - .02) for i in range(14)], .006, .003, GREEN)
boxes('Shell_Edges_Top', [((s * (W - E_), s * (W - .002)), (A_ + .1, B_ - .1), (FL + H - .01, FL + H + .004)) for s in (-1, 1)] + [((-W + .1, W - .1), (y, y + E_), (FL + H - .01, FL + H + .004)) for y in (A_ + .002, B_ - E_ - .002)], GREEN, 1)
boxes('Rail_Drip', [((-W + .22, W - .19), (B_ - .005, B_ + .03), (FL + H - .055, FL + H - .035))], GREEN, 1)
C_, O_, S_ = [], [], []
for s in (-1, 1):
    for y, e in ((A_, -1), (B_, 1)):
        for z in (0, 1):
            zz = (FL + H - .125, FL + H + .010) if z else (FL, FL + .125); C_.append(((s * (W - .175), s * (W + .012)), (y + e * .012, y - e * .175), zz)); m = sum(zz) / 2
            O_ += [((s * (W - .085), y + e * .0135, m), (0, e, 0)), ((s * (W + .0135), y - e * .085, m), (s, 0, 0))] + [((s * (W - .085), y - e * .085, FL + H + .0115), (0, 0, 1))] * z
            S_ += [((s * (W - .085 + a * .068), y + e * .012, m + b * .048), (0, e, 0)) for a in (-1, 1) for b in (-1, 1)] + [((s * (W + .012), y - e * (.085 + a * .068), m + b * .048), (s, 0, 0)) for a in (-1, 1) for b in (-1, 1)]
for i, (x, y, z) in enumerate(C_): box(f'Corner_{i}', x, y, z, DARK, .010)['size'] = .6
# openings of the castings: oval, darker than the casting
v, f = [], []
for c, d in O_:
    q = V(d).to_track_quat('Z', 'Y'); k = len(v); v += [V(c) + q @ V((.026 * math.cos(t), .040 * math.sin(t), 0)) for t in (2 * math.pi * i / 14 for i in range(14))]; f.append(tuple(range(k, k + 14)))
def flat(name, v, f, m, s):
    """faces as given: mesh() would turn single faces at will"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = s; return o
flat('Corner_Openings', v, f, BLACK, .3); studs('Corner_Bolts', S_, .008, .004)
# ---- sides: lashing rings, steps to the roof on the right
for s, n, p in ((-1, 'L', (B_ - 1.62, B_ - 2.51)), (1, 'R', (A_ + 1.75, A_ + 2.62))):
    for i, y in enumerate(p): lathe(f'Lash_{n}{i}', [(.045, 0), (.045, s * .006), (.034, s * .006), (.030, s * .001), (.004, s * .001)], (s * W, y, FL + .155), GREEN, 20, 'x')['size'] = .3; wires(f'Lash_Bar_{n}{i}', [[(s * (W + .007), y - .032, FL + .155), (s * (W + .007), y + .032, FL + .155)]], .006, DARK, .3, 6)
for i, (u, z) in enumerate(((.38, 1.66), (.18, 1.24), (.34, .81), (.18, .38))):
    y = A_ + u; boxes(f'Step_Back_{i}', [((W, W + .012), (y - .075, y + .075), (FL + z - .10, FL + z + .10)), ((W + .012, W + .055), (y - .075, y - .065), (FL + z - .095, FL + z + .03)), ((W + .012, W + .055), (y + .065, y + .075), (FL + z - .095, FL + z + .03))], GREEN, .4)
    boxes(f'Step_Tread_{i}', [((W + .020, W + .034), (y - .062, y + .062), (FL + z - .09, FL + z + .04))], GREEN, .4); boxes(f'Step_Gap_{i}', [((W + .010, W + .0135), (y - .05, y + .05), (FL + z + .045, FL + z + .085))], BLACK, .3)
wires('Roof_Handle', [bend([(W - .06, A_ + .60, FL + H), (W - .06, A_ + .62, FL + H + .06), (W - .06, A_ + .84, FL + H + .06), (W - .06, A_ + .86, FL + H)], .04)], .009, DARK, .3, 6)
# ---- rear: door
ring('Frame_Seal', (.525, 1.595), (.035, 2.015), .16, .017, GREEN, .008); panel('Frame_Door', (.515, 1.605), (.025, 2.025), .010, .17); carve(bpy.data.objects['Frame_Door'], opening(DOOR, .11, DARK)); panel('Door_Leaf', (.565, 1.515), (.085, 1.975), .026, .11, bevel=.008); panel('Door_Upper', (.68, 1.425), (1.245, 1.805), .034, .10)
panel('Door_Window_Frame', (.785, 1.325), (1.405, 1.750), .058, .10, bevel=.012); panel('Door_Window_Rubber', (.815, 1.295), (1.435, 1.722), .063, .08, BLACK); prism('Door_Window_Pane', rect((.838 - W, 1.272 - W), (FL + 1.457, FL + 1.700), .06), 'y', A_ - .040, A_ - .0395, GLASS, 0); boxes('Door_Window_Bars', [((1.046 - W, 1.062 - W), (A_ - .068, A_ - .02), (FL + 1.457, FL + 1.700))], GREEN, .4)
panel('Door_Window_Cover', (.800, 1.315), (1.095, 1.395), .072, .09, bevel=.012, base=.045); panel('Door_Window_Cover_Rim', (.830, 1.285), (1.125, 1.365), .077, .07, bevel=.006, base=.045); tube('Door_Window_Hinge', [at(.88, 1.400, .062), at(1.23, 1.400, .062)], .009, GREEN)['size'] = .4
lathe('Door_Lock', [(.026, .034), (.026, -.012), (.018, -.020), (.003, -.020)], at(.655, 1.075, .026), DARK, 16, 'y')['size'] = .3; wires('Door_Handle', [bend([at(.655, 1.075, .03), at(.655, 1.075, .085), at(.82, 1.080, .085)], .02)], .011, DARK, .5, 8)
box('Door_Padlock_Plate', (.71 - W, .755 - W), (A_ - .042, A_ - .02), (FL + .82, FL + .875), DARK, .004)['size'] = .3; box('Door_Padlock', (.718 - W, .748 - W), (A_ - .060, A_ - .04), (FL + .765, FL + .815), mat('Gun_Brass', (.4, .25, .08)), .004)['size'] = .2
wires('Door_Loops', [bend([at(u - .03, z, .024), at(u - .03, z, .045), at(u + .03, z, .045), at(u + .03, z, .024)], .01) for u in (.94, 1.21) for z in (.665, .142)], .005, GREEN, .2, 5); boxes('Door_Catches', [((u - .012 - W, u + .012 - W), (A_ - .05, A_ - .02), (FL + .66, FL + .73)) for u in (.77, 1.375)], DARK, .2)
for i, z in enumerate((1.725, 1.030, .335)): plates(f'Door_Hinge_{i}', [([at(1.45, z, .034), at(1.48, z + .035, .034), at(1.60, z + .035, .034), at(1.60, z - .035, .034), at(1.48, z - .035, .034)], (0, .012, 0))], GREEN, .4); tube(f'Door_Hinge_Pin_{i}', [at(1.597, z - .05, .036), at(1.597, z + .05, .036)], .012, DARK)['size'] = .3; studs(f'Door_Hinge_Bolts_{i}', [(at(u, z + e, .034), (0, -1, 0)) for u in (1.485, 1.545) for e in (-.02, .02)], .006, .004)
boxes('Frame_Feet', [((u - .03 - W, u + .03 - W), (A_ - .035, A_ + .01), (FL + .005, FL + .035)) for u in (.55, .89, 1.225, 1.575)], DARK, .3); wires('Frame_Feet_Pins', [[at(u - .02, .032, .02), at(u - .02, .052, .02), at(u + .02, .052, .02), at(u + .02, .032, .02)] for u in (.55, .89, 1.225, 1.575)], .005, DARK, .2, 5)
# inside of the door, after dornier_10 and 11: brown-olive plug in the opening, frame of the window, pocket for papers, handle
PLUG = mat('Panel', (.08, .078, .052), .55); INN = A_ + .045; prism('Door_Plug', rect((.592 - W, 1.488 - W), (FL + .112, FL + 1.948), .10), 'y', A_ - .012, INN, PLUG, .006); prism('Door_In_Frame', rect((.70 - W, 1.41 - W), (FL + 1.33, FL + 1.83), .07), 'y', INN - .01, INN + .012, PLUG, .005); prism('Door_In_Window', rect((.79 - W, 1.32 - W), (FL + 1.41, FL + 1.747), .08), 'y', INN, INN + .022, BLACK, .004)
for n in ('Door_Leaf', 'Door_Upper', 'Door_Window_Frame', 'Door_Window_Rubber', 'Door_Plug', 'Door_In_Frame', 'Door_In_Window'): carve(bpy.data.objects[n], opening(PANE, .06, BLACK))
box('Door_In_Pocket', (.74 - W, 1.37 - W), (INN, INN + .05), (FL + 1.11, FL + 1.29), PLUG, .008); boxes('Door_In_Papers', [((a - W, b - W), (INN + .049, INN + .052), (FL + 1.14, FL + 1.27)) for a, b in ((.77, .90), (1.18, 1.33))] + [((a - W, b - W), (INN - .002, INN + .002), (FL + c, FL + d)) for a, b, c, d in ((1.30, 1.43, .90, 1.03), (.75, .84, .78, .95))], WHITE, .3)
boxes('Door_In_Plate', [((1.02 - W, 1.25 - W), (INN - .002, INN + .002), (FL + .70, FL + .93))], YELLOW, .3); wires('Door_In_Handle', [bend([(.655 - W, INN, FL + 1.075), (.655 - W, INN + .06, FL + 1.075), (.80 - W, INN + .06, FL + 1.06)], .02)], .010, DARK, .4, 8)
room_file = 'workshop_room.py' if TYPE == 'workshop' else 'shelter_room.py'; exec(compile(open(os.path.join(HERE, room_file), encoding='utf8').read(), room_file, 'exec'))      # radio cabin or workshop of the repair truck
# ---- rear: covered connections, lids pressed crosswise, hinged at the top
for i, (u, z, x) in enumerate((((.105, .470), (1.43, 1.855), 1), ((.08, .495), (.32, .73), 0), ((1.645, 2.085), (1.51, 1.855), 1), ((1.63, 2.045), (1.05, 1.46), 1), ((1.63, 2.045), (.59, 1.005), 1), ((1.63, 2.04), (.14, .55), 1))):
    n = f'Port_{i}'; panel(n + '_Case', (u[0] + .012, u[1] - .012), (z[0] + .012, z[1] - .004), .050, .012); panel(n + '_Lid', u, z, .066, .018, bevel=.008, base=.045); c, q = sum(u) / 2, sum(z) / 2; a, b = (u[1] - u[0]) * .34, (z[1] - z[0]) * .34
    if x: wires(n + '_Cross', [[at(c - e * a, q - b, .066), at(c + e * a, q + b, .066)] for e in (-1, 1)], .009, GREEN, .5, 6)
    else: studs(n + '_Rivets', [(at(u[0] + .02 + (u[1] - u[0] - .04) * t, z[0] + .02 + (z[1] - z[0] - .04) * w, .066), (0, -1, 0)) for t in (0, .47, 1) for w in (0, .2, .4, .6, .8, 1)], .005, .003, GREEN)
    tube(n + '_Hinge', [at(u[0] + .01, z[1] + .003, .055), at(u[1] - .01, z[1] + .003, .055)], .008, GREEN)['size'] = .4; lathe(n + '_Knob', [(.020, .01), (.020, -.008), (.012, -.012), (.002, -.012)], at(c, z[0] + .035, .068), DARK, 14, 'y')['size'] = .2
    boxes(n + '_Stay', [((u[1] - .004 - W, u[1] + .012 - W), (A_ - .062, A_ - .04), (q + FL + .02, q + FL + .10))], DARK, .2)
boxes('Port_Drips', [((a - W, b - W), (A_ - .045, A_), (FL + 1.872, FL + 1.884)) for a, b in ((.075, .500), (1.625, 2.105))], GREEN, .5)
# ---- ladder of six steps, stowed in front of the lids on the right: a model of its own, which leans against the edge of the bed when the command post is set up. Its steps are level then, so they slope while it is stowed. Handrail: also its own, swings out to the side
LX, LY, LZ, LEAN = (1.665, 2.165), .12, (-.02, 1.70), 21.5
for i, u in enumerate(LX): prism(f'Ladder_Post_{i}', [(A_ - LY, FL + LZ[0]), (A_ - LY - .055, FL + LZ[0]), (A_ - LY - .055, FL + LZ[1]), (A_ - LY, FL + LZ[1] - .02)], 'x', u - .012 - W, u + .012 - W, GREEN, .004)
for i in range(6):
    z = .10 + i * .305; d = .19 if i == 5 else .155; x = (LX[0] + .012 - W, LX[1] - .012 - W); q = Matrix.Translation(at(0, z + .04, LY)) @ Matrix.Rotation(math.radians(LEAN), 4, 'X')
    a = boxes(f'Ladder_Step_{i}', [((x[0] + W, x[1] + W), (-d, .012), (-.005, .005)), ((x[0] + W, x[1] + W), (-d, -d + .01), (-.04, .005))], GREEN, 1); b = boxes(f'Ladder_Slots_{i}', [((LX[0] + .045 + k * .048, LX[0] + .067 + k * .048), (-d + .02, -.005), (.0045, .0062)) for k in range(9)], BLACK, .3)
    for o in (a, b): o.data.transform(q)
RX, RY_ = LX[1] + .022, LY + .20; boxes('Ladder_Rail_Brackets', [((LX[1] + .010 - W, LX[1] + .034 - W), (A_ - RY_ - .012, A_ - LY - .02), (FL + z - .02, FL + z + .02)) for z in (1.50, .74)], DARK, .4)
wires('Rail_Ladder', [bend([at(RX, 1.50, RY_), at(LX[1] - .10, 1.50, RY_), at(LX[0] + .06, 1.18, RY_), at(LX[0] + .06, .74, RY_), at(RX, .74, RY_)], .06), [at(1.90, 1.355, RY_), at(1.90, .74, RY_)]], .014, GREEN, 1, 8)
boxes('Bracket_Hooks', [((u - .02 - W, u + .02 - W), (A_ - LY, A_), (FL + z, FL + z + .03)) for u in LX for z in (.45, 1.60)], DARK, .4)
# ---- front: holders for masts at both corners, louvre, covers
for s, n in ((1, 'R'), (-1, 'L')):
    q = []
    for z in (1.765, 1.44): q += [((s * .905, s * 1.115), (B_, B_ + .10), (FL + z, FL + z + .015))] + [((s * (x - .006), s * (x + .006)), (B_, B_ + .09), (FL + z + .015, FL + z + .13)) for x in (.915, 1.01, 1.105)]; tube(f'Mast_Pin_{n}{z}', [(s * 1.02, B_ + .05, FL + z - .07), (s * 1.02, B_ + .05, FL + z)], .024, GREEN)['size'] = .3
    boxes('Mast_Holder_' + n, q, GREEN, .5)
box('Vent_Plate', (.35, .78), (B_ - .01, B_ + .012), (FL + 1.39, FL + 1.73), GREEN, .004); plates('Vent_Slats', [([(.39, B_ + .012, FL + z), (.74, B_ + .012, FL + z), (.74, B_ + .034, FL + z - .016), (.39, B_ + .034, FL + z - .016)], (0, 0, .003)) for z in (1.47 + i * .026 for i in range(8))], GREEN, .4)
box('Vent_Blank', (-.78, -.36), (B_ - .01, B_ + .018), (FL + 1.39, FL + 1.73), GREEN, .006); prism('Vent_Lid', rect((-.10, .10), (FL + 1.46, FL + 1.71), .04), 'y', B_ - .01, B_ + .035, GREEN, .008); studs('Vent_Bolts', [((x, B_ + .012, FL + z), (0, 1, 0)) for a in (.365, -.765) for x in (a + i * .1 for i in range(5)) for z in (1.405, 1.715)], .007, .008)
# ---- two units in front of the cabin, plain green: a tall one behind the cab with a round upper edge, a smaller one above the space between
U0, U1, UW = B_ + .36, .745, .80; Z0, Z1 = FL + .10, 3.05; arc = [(U1 - .30 * (1 - math.sin(t)), Z1 - .42 * (1 - math.cos(t))) for t in (math.pi / 2 * (1 - i / 6) for i in range(7))]
prism('Unit_Main', [(U0, Z0), (U1, Z0)] + arc + [(U0, Z1)], 'x', -UW, UW, GREEN, .012); box('Unit_Base', (-UW + .05, UW - .05), (U0 + .03, U1 - .03), (FL, Z0), DARK, .006)
for s in (-1, 1):
    X = s * (UW + .001); studs(f'Unit_Rivets_{s}', [((X, y, z), (s, 0, 0)) for y in (U0 + .025, U1 - .025) for z in (1.80, 2.05, 2.30, 2.55)] + [((X, U0 + .025, 2.80), (s, 0, 0)), ((X, U0 + .025, 3.02), (s, 0, 0)), ((X, U0 + .22, 3.02), (s, 0, 0)), ((X, U0 + .40, 3.02), (s, 0, 0))], .009, .005, GREEN)
    boxes(f'Unit_Latches_{s}', [((X, X + s * .02), (y - .015, y + .015), (2.97, 3.05)) for y in (U0 + .03, U0 + .38)], DARK, .3); boxes(f'Unit_Grille_{s}', [((X - s * .002, X + s * .003), (U0 + .08, U1 - .08), (1.78 + i * .045, 1.80 + i * .045)) for i in range(10)], BLACK, .5)
box('Duct_Case', (-UW, UW), (B_ - .005, U0 + .005), (FL + .10, 3.03), GREEN, .008); box('Unit_Top', (-.55, .55), (B_ + .04, B_ + .50), (3.07, 3.54), GREEN, .012); prism('Unit_Top_Slope', [(B_ + .49, 3.09), (B_ + .62, 3.09), (B_ + .49, 3.47)], 'x', -.50, .50, GREEN, .006)
boxes('Unit_Top_Lid', [((-.565, .565), (B_ + .03, B_ + .51), (3.525, 3.545))], GREEN, 1); boxes('Unit_Top_Feet', [((x - .03, x + .03), (B_ + .06, B_ + .46), (3.03, 3.07)) for x in (-.45, .45)], DARK, .5)
for s in (-1, 1): X = s * (UW + .002); y, z = B_ + .19, 2.74; flat(f'Unit_Warning_{s}', [V((X, y + s * a, b)) for a, b in ((-.045, z), (.045, z), (.045, z + .05), (0, z + .13), (-.045, z + .05))], [(0, 1, 2, 3, 4)], YELLOW, .4)


# ---- chains from the upper castings to the bed, with tensioners
def tie(name, a, b, t):
    """chain; t: where the tensioner sits"""
    a, b = V(a), V(b); d = (b - a).normalized(); m = a.lerp(b, t); up = d.to_track_quat('Z', 'Y'); L_ = []
    for p, r in ((a, m - d * .10), (m + d * .10, b)):
        n = max(2, int((r - p).length / .045))
        for i in range(n): c = p.lerp(r, (i + .5) / n); e = up @ V((.013, 0, 0) if i % 2 else (0, .013, 0)); L_.append([c - d * .027, c - d * .012 + e, c + d * .012 + e, c + d * .027, c + d * .012 - e, c - d * .012 - e, c - d * .027])
    wires(name, L_, .0052, DARK, .5); o = box(name + '_Tensioner', (-.028, .028), (-.036, .036), (-.10, .10), DARK, .008); o.data.transform(Matrix.Translation(m) @ up.to_matrix().to_4x4()); o['size'] = .5


for s, n in ((-1, 'L'), (1, 'R')): tie(f'Chain_{n}F', (s * (W + .035), B_ - .09, FL + H - .07), (s * (W + .055), B_ - .54, FL + .03), .42); tie(f'Chain_{n}A', (s * (W + .035), A_ + .09, FL + H - .07), (s * (W + .055), A_ + .74, FL + .03), .62)
# ---- antennas of the command post: angled holder on both upper corners of the rear, spring, whip
for i, u in enumerate((.32, 1.90)):
    x = u - W; prism(f'Bracket_Antenna_{i}', [(A_, FL + 1.98), (A_ - .20, FL + 1.98), (A_ - .20, FL + (1.70, 1.84)[i]), (A_ - .12, FL + (1.55, 1.74)[i]), (A_ - .067, FL + (1.55, 1.74)[i]), (A_ - .067, FL + 1.90), (A_, FL + 1.90)], 'x', x - .075, x + .075, GREEN, .006); z = FL + 1.98; y = A_ - .13
    lathe(f'Antenna_Foot_{i}', [(.045, 0), (.045, .03), (.034, .05), (.034, .07), (.040, .085), (.034, .10), (.040, .115), (.034, .13), (.022, .16), (.014, .19)], (x, y, z), BLACK, 18, 'z'); o = tube(f'Antenna_Whip_{i}', [(x, y, z + .18), (x, y, z + 1.45)], .009, DARK, res=1); o['size'] = 2; o = tube(f'Antenna_Tip_{i}', [(x, y, z + 1.44), (x, y, z + 2.75)], .006, DARK, res=1); o['size'] = 2
for n, p in {'P_door': (1.05 - W, A_ - .1, FL + 1.1), 'P_ladder': (sum(LX) / 2 - W, A_ - LY, FL + LZ[1]), 'P_rail': (RX - W, A_ - RY_, FL + LZ[1]), 'P_hinge': (1.600 - W, A_ - .036, FL), 'P_op1_idle': OP[0], 'P_op2_idle': OP[1], 'P_lamp1': (0, A_ + 1.1, FL + 1.88), 'P_lamp2': (0, B_ - 1.0, FL + 1.88), 'P_com': (0, (A_ + B_) / 2, FL + 1.0)}.items(): point(n, p)
if TYPE == 'shelter': exec(compile(open(os.path.join(HERE, 'cabin_closeup.py'), encoding='utf8').read(), 'cabin_closeup.py', 'exec'), dict(globals()))
