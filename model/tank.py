"""Tank unit "Tankanlage 4600 / KPA 400" by Kroll on the two rear bed sections of the 10 t: refs/mns, "MAN 10to 1" (2655 to 2709). Two tanks of 2300 l, pump unit with two hose reels at the rear.
The 7 t has the same pump and one tank without a number (our own version, no photo): the bed ahead of it stays free. The fittings below that tank are moved, the tool box is left out.
Sizes read from 2700 against the side board (2.30 m), about 5 cm off. Width of the tanks from their volume. Run by build_kat1.py with its variables, only for the 7 t and 10 t. Parts are called Fuel_..., pictures Mark_Fuel_...; the export makes an attachment of its own of them."""
FL = 1.58; TA, TB, TZ = .925, .475, 2.18; PY0, PY1 = BR + .10, BR + .92; TANKS = ((PY1 + 1.74, PY1 + 3.42),) * EIGHT + ((PY1 + .04, PY1 + 1.72),); STEEL = mat('Chrome', (.45, .45, .43), .35) if not bpy.data.materials.get('Chrome') else bpy.data.materials['Chrome']
oval = lambda a, b, n=40: [(a * math.cos(2 * math.pi * i / n), TZ + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
at_tank = lambda y, z, s, off=0.: Vector((s * TA * math.sqrt(max(0, 1 - ((z - TZ) / TB) ** 2)) + s * off, y, z))      # point on the skin


def picture(name, y, z, s, w, h, m, uv=(0, 0, 1, 1), turn=0., n=10):
    """picture on the curved side of a tank"""
    me = bpy.data.meshes.new(name); v = []; q = []; c, d = math.cos(turn), math.sin(turn)
    for j in range(n + 1):
        for i in range(n + 1): a, b = (i / n - .5) * w, (j / n - .5) * h; v.append(at_tank(y + s * (a * c - b * d), z + a * d + b * c, s, .003)); q.append((uv[0] + i / n * uv[2], uv[1] + j / n * uv[3]))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); u = me.uv_layers.new(name='dial').data
    for l in me.loops: u[l.index].uv = q[l.vertex_index]
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = 2; return o


def tie(name, a, b):
    """chain with a turnbuckle in the middle"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); m = (a + b) / 2; up = d.to_track_quat('Z', 'Y'); L_ = []
    for p, r in ((a, m - d * .13), (m + d * .13, b)):
        n = max(2, int((r - p).length / .045))
        for i in range(n): c = p.lerp(r, (i + .5) / n); e = up @ Vector((.012, 0, 0) if i % 2 else (0, .012, 0)); L_.append([c - d * .026, c - d * .012 + e, c + d * .012 + e, c + d * .026, c + d * .012 - e, c - d * .012 - e, c - d * .026])
    wires(name, L_, .0045, s=.5); k = tube(name + '_Buckle', [m - d * .12, m + d * .12], .032, STEEL, res=2); k['size'] = .5


PLAC = slot('Placards')      # atlas of make_sign_textures.py: diamond upper left, orange plate upper right, data plate lower left, counter lower right
for i, (y0, y1) in enumerate(TANKS, 1):
    o = prism(f'Fuel_Shell_{i}', oval(TA, TB), 'y', y0, y1, GREEN, .035); yc = (y0 + y1) / 2
    for e, y in enumerate((y0 + .012, y1 - .012)): tube(f'Fuel_Seam_{i}{e}', [(x * .992, y, TZ + (z - TZ) * .992) for x, z in oval(TA, TB)], .012, GREEN, True, 1)
    # base with openings for a fork lift, slanted towards the middle of the bed on the left where the fittings are
    prism(f'Fuel_Base_{i}', [(-.30, FL), (.80, FL), (.80, FL + .13), (.74, 1.98), (-.62, 1.86)], 'y', y0 + .16, y1 - .16, GREEN, .008); boxes(f'Fuel_Fork_{i}', [((.795, .802), (yc + s * .36 - .10, yc + s * .36 + .10), (FL + .03, FL + .10)) for s in (-1, 1)], BLACK, .5)
    # manhole with the ring that protects it, lifting hooks at both ends
    lathe(f'Fuel_Manhole_{i}', [(.02, 0), (.24, 0), (.24, .07), (.20, .09), (.20, .11), (.02, .12)], (0, yc, TZ + TB - .02), GREEN, 28, 'z'); tube(f'Fuel_Guard_{i}', [(.30 * math.cos(a), yc + .30 * math.sin(a), 2.93) for a in (2 * math.pi * k / 28 for k in range(28))], .024, GREEN, True, 2)
    boxes(f'Fuel_Guard_Posts_{i}', [((.27 * c - .02, .27 * c + .02), (yc + .27 * d - .02, yc + .27 * d + .02), (2.62, 2.92)) for c, d in ((.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))], GREEN, 1); studs(f'Fuel_Manhole_Bolts_{i}', [((.22 * math.cos(a), yc + .22 * math.sin(a), TZ + TB + .05), (0, 0, 1)) for a in (2 * math.pi * k / 12 for k in range(12))], .012, .012)
    wires(f'Fuel_Hooks_{i}', [bend([(x, y, 2.60), (x, y, 2.70), (x, y + d * .07, 2.71), (x, y + d * .07, 2.66)], .02) for x in (-.35, .35) for y, d in ((y0 + .04, 1), (y1 - .04, -1))], .013, GREEN, .5, 6)
    for s, n in ((-1, 'L'), (1, 'R')):
        py = yc + (.02 if s < 0 else (.42 if i == 2 else .30)); picture(f'Mark_Fuel_Danger_{i}{n}', (yc - .50 if s < 0 else yc + (.42 if i == 1 else .42)), 2.30, s, .275, .275, PLAC, (.01, .51, .48, .48), math.pi / 4)
        for e, y in enumerate((y0 + .22, y1 - .22)): tie(f'Fuel_Chain_{i}{n}{e}', (s * .74, y, 1.88), (s * 1.12, y + (.34 if e else -.34) * (1 if SIX or (i, e) not in ((1, 0), (2, 1)) else .55), 1.60))
    if EIGHT: picture(f'Mark_Fuel_Text_{i}', yc + .16, 2.30, -1, .62, .20, slot(f'Text_Tank{i}'))
    mark(f'Mark_Fuel_Data_{i}', (.803 - .024, yc, 1.80), (0, 1, 0), (-.13, 0, 1), .15, .11, PLAC, (.0, .0, .5, .5), .012)
# hose from manhole to manhole and down to the pump
h = TZ + TB + .17; hose = tube('Fuel_Hose_Top', bend([(-.24, sum(TANKS[0]) / 2, h), (-.36, sum(TANKS[0]) / 2 - .10, h), (-.36, PY1 + .02, h - .01), (-.36, PY1 - .20, h - .02), (-.36, PY1 - .28, 2.45)], .10), .036, BLACK); boxes('Fuel_Hose_Couplings', [((-.41, -.31), (y - .05, y + .05), (h - .05, h + .05)) for y in (sum(TANKS[-1]) / 2 + .10, sum(TANKS[-1]) / 2 - .10)], GREEN, .5)
# fittings below the left side: pressure vessel, gauges, box, pipe with valve
y0, y1 = TANKS[0]; GY = y0 if EIGHT else y1 - .76      # rear end of the gauges, less .14
lathe('Fuel_Vessel', [(.02, -.21), (.08, -.20), (.11, -.15), (.11, .15), (.08, .20), (.02, .21)], (-.86, y1 - .62, 1.74) if EIGHT else (.93, (y0 + y1) / 2, 1.74), GREEN, 24, 'y'); box('Fuel_Gauge_Box', (-1.0, -.62), (GY + .14, GY + .62), (FL, 1.86), GREEN, .01); boxes('Fuel_Gauge_Field', [((-1.004, -.998), (GY + .18, GY + .58), (FL + .04, 1.80))], BLACK, .5)
for k, (y, r) in enumerate(((GY + .48, .050), (GY + .33, .026), (GY + .25, .026))): lathe(f'Fuel_Gauge_{k}', [(r, 0), (r, .012), (.002, .014)], (-1.003, y, 1.74), WHITE, 18, 'x').data.transform(Matrix.Translation((-2.006, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1)))
y0, y1 = TANKS[-1]
if EIGHT: box('Fuel_Tool_Box', (-1.05, -.70), (y1 - .75, y1 - .22), (FL + .03, 1.87), GREEN, .01)
TAP = y1 if EIGHT else y1 - .62      # where the pipe leaves the tank: with one tank behind the gauges
tube('Fuel_Pipe', bend([(-.55, TAP - .1, 1.70), (-.80, TAP - .16, 1.70), (-.80, PY1 - .05, 1.70), (-.80, PY1 - .12, 1.86)], .08), .042, GREEN); boxes('Fuel_Pipe_Flanges', [((-.87, -.73), (y - .012, y + .012), (1.63, 1.77)) for y in ((y1 - .82,) * EIGHT + (y1 - 1.12, y1 - 1.18, y0 + .10))], GREEN, .5)
lathe('Fuel_Valve', [(.04, -.09), (.075, -.07), (.09, 0), (.075, .07), (.04, .09)], (-.80, y1 - .98, 1.72), GREEN, 20, 'y'); wires('Fuel_Valve_Lever', [bend([(-.80, y1 - .98, 1.80), (-.80, y1 - .98, 1.88), (-.80, y1 - 1.22, 1.90)], .03)], .011, GREEN, .5, 6)
# ---- pump unit
D, E = PY0, PY1; fr = lambda *q: tube('Fuel_Frame_' + str(len([1 for o in col.objects if o.name.startswith('Fuel_Frame_')])), list(q), .024, GREEN, res=0)
for s in (-1, 1):
    X = s * 1.0
    for y in (D, E): fr((X, y, FL), (X, y, 2.36)); fr((X, y, 2.36), (X, (D + E) / 2, 2.52))
    fr((X, D, FL + .025), (X, E, FL + .025)); fr((X, D, 2.28), (X, (D + E) / 2, 2.44), (X, E, 2.28)); fr((X, D, 2.36), (s * .42, D, 2.36)); fr((s * .42, D, FL), (s * .42, D, 2.36)); fr((X, E, FL + .025), (s * .42, E, FL + .025))
    # hose reel: green discs, five turns of hose side by side, axle with crank
    c = (s * .74, (D + E) / 2, 1.99); lathe(f'Fuel_Reel_{s}', [(.03, -.19), (.355, -.19), (.365, -.175), (.355, -.165), (.14, -.16), (.14, .16), (.355, .165), (.365, .175), (.355, .19), (.03, .19)], c, GREEN, 36); lathe(f'Fuel_Reel_Hose_{s}', [(.20, -.158)] + [(.285 + .030 * math.sin(math.pi * k / 6), -.155 + .062 * j + .0103 * k) for j in range(5) for k in range(7)] + [(.20, .158)], c, BLACK, 32)
    studs(f'Fuel_Reel_Bolts_{s}', [((s * .932, c[1] + .22 * math.cos(a), c[2] + .22 * math.sin(a)), (s, 0, 0)) for a in (2 * math.pi * k / 6 for k in range(6))], .016, .012); wires(f'Fuel_Crank_{s}', [bend([(s * .93, c[1], c[2]), (s * .97, c[1], c[2]), (s * .97, c[1] - .15, c[2] + .03), (s * 1.0, c[1] - .15, c[2] + .03)], .01)], .012, DARK, .5, 6)
    # nozzle in its holder at the outside
    p = lambda y, z: (X + s * .055, D + y, z); tube(f'Fuel_Nozzle_Spout_{s}', bend([p(.10, 2.16), p(.10, 2.02), p(.15, 1.93)], .05), .017, STEEL); tube(f'Fuel_Nozzle_Body_{s}', bend([p(.15, 1.93), p(.19, 1.85), p(.27, 1.76)], .04), .030, BLACK); wires(f'Fuel_Nozzle_Guard_{s}', [bend([p(.17, 1.93), p(.27, 1.95), p(.29, 1.86), p(.23, 1.80)], .03)], .007, STEEL, .5, 5); box(f'Fuel_Nozzle_Holder_{s}', (X, X + s * .085), (D + .055, D + .145), (2.10, 2.24), GREEN, .006)
    tube(f'Fuel_Nozzle_Hose_{s}', bend([p(.27, 1.76), p(.34, 1.68), (X - s * .06, D + .30, 1.66), (s * .80, D + .34, 1.70)], .05), .024, BLACK)
box('Fuel_Cabinet', (-.34, .36), (D + .02, D + .60), (2.13, 2.86), GREEN, .012); boxes('Fuel_Cabinet_Louvre', [((-.30, .32), (D + .012, D + .022), (2.78, 2.82))], BLACK, 1); box('Fuel_Cabinet_Door', (-.32, .16), (D + .008, D + .022), (2.17, 2.76), GREEN, .004); box('Fuel_Box_Left', (-.96, -.72), (D + .02, D + .38), (2.39, 2.74), GREEN, .012); box('Fuel_Box_Lid', (-.68, -.34), (D + .04, D + .56), (2.62, 2.84), GREEN, .015); box('Fuel_Box_Right', (.42, .84), (D + .04, D + .42), (2.40, 2.66), GREEN, .012)
boxes('Fuel_Latches', [((x - .015, x + .015), (D + .012, D + .022), z) for x, z in ((-.90, (2.62, 2.72)), (-.78, (2.62, 2.72)), (.50, (2.54, 2.64)), (.74, (2.54, 2.64)))], DARK, .3); box('Fuel_Panel', (-.70, -.36), (D + .03, D + .05), (2.15, 2.36), GREEN, .004)
mark('Mark_Fuel_Plan', (-.02, D + .006, 2.46), (1, 0, 0), (0, 0, 1), .30, .40, PLAC, (0, 0, .5, .5), .003)
for k, x in enumerate((-.60, -.47)): lathe(f'Fuel_Pressure_{k}', [(.045, -.012), (.045, 0), (.002, 0)], (x, D + .028, 2.25), WHITE, 20, 'y')
for k, x in enumerate((-.17, .20)):      # flow meters with their counters
    box(f'Fuel_Meter_{k}', (x - .14, x + .14), (D + .06, D + .24), (1.95, 2.08), GREEN, .012); mark(f'Mark_Fuel_Counter_{k}', (x, D + .058, 2.015), (1, 0, 0), (0, 0, 1), .22, .09, PLAC, (.5, .0, .5, .25), .003); lathe(f'Fuel_Meter_Body_{k}', [(.02, -.10), (.10, -.10), (.115, -.08), (.115, .08), (.10, .10), (.02, .10)], (x, D + .20, 1.80), GREEN, 24, 'y'); studs(f'Fuel_Meter_Bolts_{k}', [((x + .095 * math.cos(a), D + .10, 1.80 + .095 * math.sin(a)), (0, -1, 0)) for a in (2 * math.pi * q / 8 for q in range(8))], .010, .012)
    boxes(f'Fuel_Meter_Label_{k}', [((x - .105, x - .055), (D + .052, D + .060), (1.80, 1.93))], bpy.data.materials.get('Signal_Red') or RED, .3)
box('Fuel_Pump', (-.30, .33), (D + .30, E - .10), (1.66, 2.10), DARK, .05); box('Fuel_Tray', (-.42, .42), (D, E), (FL, FL + .05), GREEN, .006); boxes('Fuel_Feet', [((s * .45, s * .98), (y - .03, y + .03), (FL, FL + .05)) for s in (-1, 1) for y in (D + .03, E - .03)], GREEN, 1)
tube('Fuel_Suction_Hose', bend([(-.86, E - .10, 2.34), (-1.05, E - .12, 2.34), (-1.09, E - .16, 2.10), (-1.05, E - .20, 1.72), (-.90, E - .16, 1.70)], .16), .045, BLACK); boxes('Fuel_Suction_Clamps', [((-1.0, -.90), (E - .165, E - .055), (2.285, 2.395))], STEEL, .5)
# orange plate at the front: heating oil and diesel (2679), beside the tactical sign
q = .015 / .48; plate = box('Fuel_Plate_Front', (-.18, .18), (-.006, 0), (-.12, .12), DARK, .003); plate.matrix_world = Matrix.Translation((-.62, CF + .030, 1.485)); plate['size'] = 1; mark('Mark_Fuel_Plate', (-.62, CF + .031, 1.485), (-1, 0, 0), (0, 0, 1), .345, .23, PLAC, (.5, .5 + .5 / 6, .5, .5 * 2 / 3), .003)
mark('Mark_Fuel_Plate_Rear', (.60, D + .038, 2.53), (1, 0, 0), (0, 0, 1), .33, .22, PLAC, (.5, .5 + .5 / 6, .5, .5 * 2 / 3), .003)
point('P_tank_com', (0, (TANKS[0][1] + PY0) / 2, 2.1)); point('P_tank_cap', (0, sum(TANKS[-1]) / 2, 2.78)); point('P_tank_pump', (0, D, 2.0))
for o in col.objects:
    if o.name.startswith('Fuel_') and 'size' not in o and re.match(r'Fuel_(Reel|Cabinet|Box|Frame|Guard|Base|Hose)', o.name): o['size'] = 1.1
TANK = dict(FL=FL, TA=TA, TB=TB, TZ=TZ, PY0=PY0, PY1=PY1, TANKS=TANKS)      # for tank_closeup.py: other scripts use these names too
