"""Inside of the cab, run by build_kat1.py with its functions and measures. After refs/mns, 7 t Kipper/2 (_DSC4756 to 4808, 4895 to 4899) and 10 t 3 (IMG_0214, _DSC0839 to 0856).
Scale of the instrument panel: small gauges with 60 mm bezels. Depths and heights fit the crew pose of the Ural, so floor and seats are up to 10 cm off the real ones.
Names: In_ = fixed, Door_In_ = on a door, Steering_ = turns with the wheel. They go on the sheet Cab. Material Dials: texture drawn in make_textures.py, places in its atlas (ATLAS) are shared."""
SEAT = mat('Seat', (.085, .080, .058), .6); PAD = mat('Pad', (.022, .023, .023), .6); PANEL = mat('Panel', (.078, .074, .048), .6); POLY = mat('Poly', (.50, .48, .42), .5); CHROME = mat('Chrome', (.5, .5, .5), .3); KIT = mat('Kit', (.085, .085, .045), .7); PAINT_RED = mat('Signal_Red', (.38, .02, .015), .4); MATT = mat('Mat', (.03, .029, .027), .9); DIALS = mat('Dials', (.1, .1, .1), .4)
from camo_pattern import ATLAS
SX, SY, SZ = -.66, F + .45, 1.67      # seat of the driver
Y1 = CF - WALL                        # inside of the front wall


def dial(name, M, pts, at, h=0.):
    """flat face with a picture: pts in the plane of M, at = name in the atlas"""
    lo = [min(p[i] for p in pts) for i in (0, 1)]; hi = [max(p[i] for p in pts) for i in (0, 1)]; a = ATLAS[at]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(M @ Vector((*p, h))) for p in pts], [], [tuple(range(len(pts)))]); me.materials.append(DIALS); u = me.uv_layers.new(name='dial').data
    for l in me.loops: p = pts[l.vertex_index]; u[l.index].uv = [a[i] + (p[i] - lo[i]) / (hi[i] - lo[i]) * a[i + 2] for i in (0, 1)]
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o


circle = lambda u, v, r, n=28: [(u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
frame = lambda u, v, w, h: [(u, v), (u + w, v), (u + w, v + h), (u, v + h)]
def ribbon(name, pts, w, side, m): s = Vector(side) * w / 2; v = [q for p in pts for q in (Vector(p) - s, Vector(p) + s)]; o = mesh(name, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], m); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .004; return o


# ---- floor: rubber mat, ribbed rise in front, wheel house behind
box('In_Mat', (-1.18, 1.18), (F + .61, Y1 - .17), (FLOOR, FLOOR + .012), MATT, .003)
for n, a, b in (('L', -1.185, -.42), ('R', .24, 1.185)):
    prism('In_Toe_' + n, [(Y1 - .19, FLOOR), (Y1, FLOOR), (Y1, 1.53), (Y1 - .01, 1.53)], 'x', a, b, MATT); e = Vector((0, .18, .17)).normalized()
    boxes('In_Toe_Ribs_' + n, [((a + .01, b - .01), (Y1 - .19 + .18 * t - .006, Y1 - .19 + .18 * t + .006), (FLOOR + .17 * t - .004, FLOOR + .17 * t + .012)) for t in (i / 13 for i in range(1, 13))], BLACK, .3)
box('In_Sill_L', (-1.19, -1.14), (F + .74, Y1 - .2), (FLOOR, FLOOR + .018), DARK, .004); box('In_Sill_R', (1.14, 1.19), (F + .74, Y1 - .2), (FLOOR, FLOOR + .018), DARK, .004)
# ---- instrument panel: M maps (across, up the slope, out of it) to the cab
X0, W = -1.0, .79; A0, A1 = Vector((X0, Y1 - .23, 1.80)), Vector((X0, Y1 - .02, 1.945)); eu = (A1 - A0).normalized(); H = (A1 - A0).length
PM = Matrix.Translation(A0) @ Matrix(((1, 0, 0), (0, eu.y, -eu.z), (0, eu.z, eu.y))).to_4x4()
def on(o, u, v, h=0., turn=0.): o.matrix_world = PM @ Matrix.Translation((u, v, h)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); return o
prism('In_Console', [(Y1 - .222, 1.795), (Y1 - .02, 1.935), (Y1, 1.935), (Y1, 1.585), (Y1 - .20, 1.585)], 'x', X0 + .005, X0 + W - .005, GREEN, .004)
for n, a, b in (('A', 0, .508), ('B', .511, W)): on(box('In_Panel_' + n, (a, b), (-.012, H), (0, .012), PANEL, .004), 0, 0)
on(box('In_Panel_Lip', (0, .508), (-.020, -.006), (-.022, .010), PANEL, .005), 0, 0)
prism('In_Pad_A', fillet([(Y1 - .262, 1.775), (Y1 - .20, 1.785), (Y1 - .19, 1.61), (Y1 - .235, 1.605)], .02, 3), 'x', X0 + .02, SX - .055, PAD, .008); prism('In_Pad_B', fillet([(Y1 - .262, 1.775), (Y1 - .20, 1.785), (Y1 - .19, 1.61), (Y1 - .235, 1.605)], .02, 3), 'x', SX + .055, X0 + W, PAD, .008)
S = .012      # surface of the panel
for n, u, v, r, at in (('Air', .129, .110, .030, 'air'), ('Oil', .203, .110, .030, 'oil'), ('Tank', .276, .110, .030, 'tank'), ('Speed', .385, .165, .068, 'speed')):
    on(lathe('In_Bezel_' + n, [(r, 0), (r, .010 + r * .15), (r * .97, .013 + r * .15), (r * .88, .012 + r * .15), (r * .86, .006)], (0, 0, 0), PAD, 32, 'z', False), u, v, S); dial('In_Dial_' + n, PM, circle(u, v, r * .87, 32), at, S + .006)
on(box('In_Warn_Frame', (.090, .301), (.150, .247), (0, .028), PAD, .004), 0, 0, S); dial('In_Warn', PM, frame(.097, .160, .197, .074), 'warn', S + .0285)
on(box('In_Warn_Visor', (.092, .299), (.240, .252), (.024, .040), PAD, .004), 0, 0, S)
dial('In_Heater', PM, frame(.533, .012, .118, .098), 'heater', S + .001)
knob = lambda n, u, v, r, h, m=BLACK: small(on(lathe('In_Knob_' + n, [(r, 0), (r * .92, h), (r * .8, h * 1.08)], (0, 0, 0), m, 16, 'z'), u, v, S), .11)
for n, u, v, r, h, m in (('Cap', .073, .056, .027, .004, PAD), ('Dim', .330, .060, .013, .014, BLACK), ('Push', .414, .070, .014, .012, BLACK), ('Lock', .458, .062, .013, .010, CHROME), ('Hazard', .484, .200, .016, .010, PAD), ('Hazard_Lens', .484, .200, .012, .017, RED), ('Plug_1', .568, .170, .012, .004, BLACK), ('Plug_2', .614, .130, .009, .004, BLACK), ('Socket', .735, .165, .015, .010, CHROME), ('Socket_Cap', .700, .105, .015, .008, KIT), ('Temp', .610, .078, .010, .014, BLACK), ('Fuse', .606, .036, .009, .010, KIT), ('IR', .047, .195, .016, .010, BLACK), ('Light', .462, .140, .019, .010, BLACK)): knob(n, u, v, r, h, m)
for n, u, v, a in (('IR', .047, .195, 60), ('Light', .462, .140, 100), ('Pull', .700, .035, 10)): small(on(box('In_Grip_' + n, (-.021, .021), (-.005, .005), (.008, .030), BLACK, .003), u, v, S, a), .11)
for i, (u, v) in enumerate(((.056, .123), (.081, .123), (.022, .066), (.286, .057), (.664, .078), (.553, .083))): small(on(lathe(f'In_Toggle_{i}', [(.008, 0), (.008, .006), (.004, .007), (.0045, .024), (.003, .027)], (0, 0, 0), BLACK, 8, 'z'), u, v, S), .11)
small(on(box('In_Switch_Cover', (.018, .036), (.095, .135), (0, .022), KIT, .003), 0, 0, S), .11)
for i, (at, u, v, w) in enumerate((('l_ir', .028, .167, .036), ('l_diff', .040, .098, .044), ('l_neben', .004, .084, .034), ('l_wisch', .004, .040, .034), ('l_warn', .468, .172, .034), ('l_fan', .648, .048, .034))): dial(f'In_Label_{i}', PM, frame(u, v, w, w * .25), at, S + .0006)
q = [(PM @ Vector((u, v, S)), PM.to_3x3() @ Vector((0, 0, 1))) for u, v in ((.17, .035), (.365, .035), (.012, .235), (.49, .235), (.525, .23), (.775, .23), (.525, .12), (.775, .10), (.775, .012))]; studs('In_Panel_Screws', q, .005, .002, CHROME, 8, .11)
# needles: they stand at zero, the bones in export_kat1.py turn them about the axis out of the panel. Air pressure stands still
def needle(n, u, v, r, deg, m, w=.0016):
    q = math.radians(90 - deg); d, e = Vector((math.cos(q), math.sin(q), 0)), Vector((-math.sin(q), math.cos(q), 0))
    o = mesh(n, [d * a + e * b + Vector((0, 0, c)) for c in (0, .0008) for a, b in ((-.18 * r, -w), (.75 * r, -w), (r, 0), (.75 * r, w), (-.18 * r, w))], [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], m); return on(o, u, v, S + .0085)


needle('Needle_Speed', .385, .165, .054, -135, ORANGE, .002); needle('Needle_Oil', .203, .101, .024, -60, WHITE); needle('Needle_Tank', .276, .101, .024, -60, WHITE); needle('Needle_Air', .129, .110, .020, 40, WHITE)
for n, u, v, r in (('Speed', .385, .165, .007), ('Air', .129, .110, .004), ('Oil', .203, .101, .004), ('Tank', .276, .101, .004)): small(on(lathe('In_Needle_Cap_' + n, [(r, 0), (r * .8, .003)], (0, 0, 0), BLACK if n == 'Speed' else WHITE, 14, 'z'), u, v, S + .009), .11)
# left end with grab handle, vent and plate
box('In_Side_L', (-1.19, X0 + .01), (Y1 - .13, Y1), (1.59, 1.90), GREEN, .006); tube('In_Handle_L', bend([(X0 + .01, Y1 - .165, 1.755), (X0 - .035, Y1 - .165, 1.755), (X0 - .035, Y1 - .165, 1.625), (X0 + .01, Y1 - .165, 1.625)], .02), .009, GREEN, res=1)
lathe('In_Vent_L', [(.034, 0), (.034, -.012), (.026, -.014), (.022, -.004)], (-1.10, Y1 - .13, 1.655), BLACK, 20, 'y')
# ---- steering column and wheel
TILT = math.radians(25); GRIP = Vector((SX + .019, SY + .442, SZ + .466)); SW = GRIP - Matrix.Rotation(TILT, 4, 'X').to_3x3() @ Vector((0, .085, 0));      # GRIP: middle between the hands of the Ural's driver, whose rim passes 8.5 cm ahead of the hub there. The real column leans about 20 to 25 degrees (4760), the Ural's 40
down = Matrix.Rotation(TILT, 4, 'X').to_3x3() @ Vector((0, 0, -1)); at = lambda d: SW + down * d; foot = (SW.z - FLOOR) / -down.z
bpy.ops.mesh.primitive_torus_add(major_radius=.235, minor_radius=.0135, major_segments=48, minor_segments=8); o = bpy.context.active_object; o.name = 'Steering_Rim'; o.data.materials.append(BLACK)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o); turn = [o, lathe('Steering_Hub', [(.040, -.075), (.045, -.048), (.054, -.042), (.057, -.022), (.050, -.008), (.036, -.004)], (0, 0, 0), BLACK, 32, 'z')]
for i, a in enumerate((-12, 192)):
    e = mesh(f'Steering_Spoke_{i}', [(x, s * w, z + k) for x, w, z in ((.05, .030, -.035), (.13, .020, -.020), (.232, .017, 0)) for s in (-1, 1) for k in (-.010, .006)], [f for j in (0, 4) for f in ((j, j + 4, j + 6, j + 2), (j + 1, j + 3, j + 7, j + 5), (j, j + 1, j + 5, j + 4), (j + 2, j + 6, j + 7, j + 3))] + [(0, 2, 3, 1), (8, 9, 11, 10)], BLACK, .005); e.data.transform(Matrix.Rotation(math.radians(a), 4, 'Z')); turn.append(e)
for o in turn: o.matrix_world = Matrix.Translation(SW) @ Matrix.Rotation(TILT, 4, 'X')
tube('In_Column', [at(.07), at(foot - .02)], .021, GREEN); tube('In_Column_Sleeve', [at(.16), at(.46)], .028, GREEN); tube('In_Column_Head', [at(.075), at(.165)], .036, BLACK); tube('In_Column_Boot', [at(foot - .20), at(foot - .15), at(foot - .05)], .034, BLACK)
lathe('In_Column_Foot', [(.05, 0), (.05, .012), (.03, .022)], (SW.x, at(foot).y, FLOOR + .01), DARK, 20, 'z'); tube('In_Stalk', [at(.11), at(.11) + Vector((-.10, .02, .04)), at(.11) + Vector((-.19, .02, .10))], .007, BLACK, res=1); tube('In_Stalk_Grip', [at(.11) + Vector((-.13, .02, .06)), at(.11) + Vector((-.20, .02, .107))], .011, BLACK, res=1)
tube('In_Column_Cable', bend([at(.17) + Vector((.03, -.01, 0)), at(.33) + Vector((.045, -.02, 0)), at(.50) + Vector((-.05, .03, 0)), (SX - .22, Y1 - .10, 1.60)], .06), .008, BLACK, res=1)
# ---- pedals: bracket with cylinder and springs, brake and clutch left and right of the column, accelerator on the floor
box('In_Pedal_Bracket', (SX - .16, SX + .10), (Y1 - .12, Y1), (1.42, 1.585), GREEN, .012); lathe('In_Pedal_Cylinder', [(.022, .06), (.032, .055), (.032, -.03), (.024, -.04)], (SX - .19, Y1 - .14, 1.50), BLACK, 16, 'y')
for n, x in (('Clutch', SX - .10), ('Brake', SX + .085)):
    tube('In_Pedal_Arm_' + n, bend([(x * .4 + (SX - .03) * .6, Y1 - .08, 1.50), (x, Y1 - .17, 1.46), (x, Y1 - .235, 1.425)], .03), .011, GREEN, res=1)
    o = box('In_Pedal_' + n, (-.042, .042), (-.032, .032), (-.007, .007), BLACK, .005); o.matrix_world = Matrix.Translation((x, Y1 - .245, 1.437)) @ Matrix.Rotation(math.radians(38), 4, 'X')
    coil('In_Spring_' + n, (x * .5 + (SX - .03) * .5, Y1 - .13), .011, (1.435, 1.50), 7, .0028)
o = box('In_Accelerator', (-.030, .030), (0, .20), (-.006, .006), GREEN, .004); o.matrix_world = Matrix.Translation((SX + .235, Y1 - .27, FLOOR + .03)) @ Matrix.Rotation(math.radians(42), 4, 'X'); o = boxes('In_Accelerator_Ribs', [((x - .002, x + .002), (.03, .19), (.005, .009)) for x in (-.02, -.01, 0, .01, .02)], CHROME, .11); o.matrix_world = Matrix.Translation((SX + .235, Y1 - .27, FLOOR + .03)) @ Matrix.Rotation(math.radians(42), 4, 'X')
box('In_Accelerator_Foot', (SX + .19, SX + .30), (Y1 - .31, Y1 - .245), (FLOOR + .01, FLOOR + .045), GREEN, .012)
# ---- middle and right: heater, hose, washer tank, first-aid box, covers, grab bar
prism('In_Heater_Box', [(Y1 - .16, FLOOR + .06), (Y1 - .12, FLOOR), (Y1, FLOOR), (Y1, 1.62), (Y1 - .15, 1.62)], 'x', -.22, .22, GREEN, .006); boxes('In_Heater_Louvres', [((x, x + .05), (Y1 - .163, Y1 - .14), (1.44 + .022 * i, 1.449 + .022 * i)) for x in (-.16, -.05, .10) for i in range(5)], BLACK, .11)
lathe('In_Hose', [(.032 + .007 * (i % 2), i * .009) for i in range(22)], (.215, Y1 - .09, 1.565), BLACK, 16); lathe('In_Hose_L', [(.032 + .007 * (i % 2), i * .009) for i in range(16)], (-.36, Y1 - .09, 1.55), BLACK, 16)
box('In_Tank_Washer', (.42, .67), (Y1 - .15, Y1 - .01), (1.45, 1.61), POLY, .03); lathe('In_Tank_Cap', [(.022, 0), (.022, .012), (.015, .015)], (.60, Y1 - .08, 1.608), PAINT_RED, 16, 'z'); box('In_Tank_Strap', (.535, .557), (Y1 - .153, Y1 - .01), (1.446, 1.614), BLACK, .02)
box('In_Kit', (.69, .98), (Y1 - .15, Y1 - .01), (1.44, 1.61), KIT, .018); FM = Matrix.Translation((0, Y1 - .1505, 0)) @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4(); dial('In_Kit_Front', FM, frame(.71, 1.46, .25, .125), 'kit')
box('In_Shelf_R', (.22, 1.19), (Y1 - .15, Y1), (1.615, 1.63), GREEN, .003)
box('In_Box_R', (X0 + W, 1.19), (Y1 - .145, Y1), (1.62, 1.925), GREEN, .006); q = [(Y1 - .145, 1.915), (Y1 - .172, 1.905), (Y1 - .168, 1.715), (Y1 - .190, 1.70), (Y1 - .186, 1.650), (Y1 - .145, 1.645)]
for n, a, b in (('A', X0 + W + .01, .385), ('B', .392, .985)):
    prism('In_Cover_' + n, q, 'x', a, b, PAD, .006); lathe('In_Cover_Hole_' + n, [(.020, .004), (.020, -.003), (.012, -.003), (.010, .002)], (b - .25 if n == 'B' else b - .10, Y1 - .171, 1.865), BLACK, 16, 'y')
tube('In_Handle_R', bend([(1.085, Y1 - .14, 1.875), (1.085, Y1 - .18, 1.86), (1.085, Y1 - .18, 1.70), (1.085, Y1 - .14, 1.685)], .02), .010, GREEN, res=1); tube('In_Grab_Bar', bend([(-.17, Y1 - .05, 1.925), (-.17, Y1 - .13, 2.02), (.70, Y1 - .13, 2.055), (.90, Y1 - .07, 1.92)], .05), .017, BLACK)
dial('In_Plate', FM, frame(1.125, 1.72, .05, .10), 'plate', -.0053)
# ---- gear lever
G = Vector((-.20, F + .80, FLOOR + .01)); lathe('In_Gear_Boot', [(.065, 0), (.065, .015), (.052, .022), (.060, .035), (.048, .045), (.055, .058), (.040, .070), (.045, .082), (.012, .10)], G, BLACK, 20, 'z'); tube('In_Gear_Lever', bend([G + Vector((0, 0, .08)), G + Vector((0, .02, .22)), G + Vector((.02, -.03, .34)), G + Vector((.02, -.05, .55))], .06), .008, DARK, res=1)
lathe('In_Gear_Knob', [(.024 * math.sin(math.pi * i / 8) + .0005, -.024 * math.cos(math.pi * i / 8)) for i in range(9)], G + Vector((.02, -.05, .565)), BLACK, 16, 'z')


# ---- seats
def loft(name, x, rows, m, r=.03):
    """rows: height, half width, front y, back y"""
    n = len(rows); v = [(x + s * w, y, z) for z, w, a, b in rows for s, y in ((-1, a), (1, a), (1, b), (-1, b))]
    return mesh(name, v, [(0, 1, 2, 3), tuple(4 * n - 4 + i for i in range(4))] + [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], m, r)


def soft(o, w, k=4): q = o.modifiers['Bevel']; q.width = w; q.segments = k; return o


CUSHION = [(SY - .25, 1.60), (SY - .25, SZ - .005), (SY + .05, SZ), (SY + .20, SZ + .022), (SY + .27, SZ - .005), (SY + .265, 1.575), (SY + .10, 1.575)]; B0 = F + .135
soft(prism('In_Seat_Driver', CUSHION, 'x', SX - .245, SX + .245, SEAT, .03), .03); soft(prism('In_Seat_Bench', CUSHION, 'x', -.06, 1.07, SEAT, .03), .028)
soft(loft('In_Back_Driver', SX, [(1.66, .235, B0 + .17, B0 + .07), (1.80, .245, B0 + .175, B0 + .05), (2.08, .235, B0 + .115, B0 + .02), (2.17, .205, B0 + .10, B0 + .015), (2.24, .145, B0 + .095, B0 + .01), (2.40, .130, B0 + .085, B0 + .005), (2.43, .115, B0 + .07, B0 + .01)], SEAT), .028, 3)
for s in (-1, 1): soft(loft(f'In_Back_Bolster_{s}', SX + s * .185, [(1.70, .042, B0 + .20, B0 + .10), (1.90, .045, B0 + .195, B0 + .08), (2.10, .035, B0 + .14, B0 + .06)], SEAT), .022, 3)
soft(loft('In_Back_Bench', .505, [(1.66, .555, B0 + .165, B0 + .07), (1.95, .560, B0 + .13, B0 + .035), (2.27, .545, B0 + .085, B0 + .005), (2.31, .53, B0 + .07, B0 + .01)], SEAT), .026, 3)
seat_edge = lambda n, a, b: tube('In_Piping_' + n, bend([(a, SY - .1, 1.60), (a, SY + .272, 1.585), (b, SY + .272, 1.585), (b, SY - .1, 1.60)], .04), .007, BLACK, res=1); seat_edge('Bench', -.062, 1.072)
box('In_Seat_Rail', (SX - .20, SX + .20), (F + .44, SY + .22), (1.545, 1.578), DARK, .004); tube('In_Seat_Legs', bend([(SX - .19, SY + .19, 1.55), (SX - .19, SY + .16, FLOOR + .02), (SX + .19, SY + .16, FLOOR + .02), (SX + .19, SY + .19, 1.55)], .02), .014, GREEN, res=1)
for i, x in enumerate((-.10, .06)): tube(f'In_Seat_Loop_{i}', bend([(SX + x, SY + .22, 1.562), (SX + x, SY + .285, 1.562), (SX + x + .09, SY + .285, 1.562), (SX + x + .09, SY + .22, 1.562)], .015), .005, CHROME, res=1)
box('In_Bench_Base', (-.04, 1.05), (F + .40, SY + .20), (1.535, 1.58), GREEN, .006); boxes('In_Bench_Legs', [((x, x + .035), (SY + .10, SY + .19), (FLOOR, 1.54)) for x in (-.03, .47)], GREEN, .4)
box('In_Seat_Lock', (SX - .30, SX - .255), (SY - .22, SY - .13), (1.62, 1.76), KIT, .012); box('In_Belt_Buckle', (SX + .26, SX + .285), (SY - .16, SY - .10), (1.66, 1.76), BLACK, .006)
for n, x, z in (('D', SX - .27, 2.40), ('M', .20, 2.36), ('R', 1.09, 2.38)): ribbon('In_Belt_' + n, [(x, F + .20, z), (x, F + .215, 2.20), (x, SY - .20, 1.90), (x + (.0 if n != 'R' else -.02), SY - .16, 1.66)], .045, (1, 0, 0) if n == 'M' else (.5, .85, 0), BLACK); lathe('In_Belt_Anchor_' + n, [(.022, 0), (.022, .012), (.012, .016)], (x, F + .195, z + .01), DARK, 12, 'y')
# extinguisher under the bench
lathe('In_Extinguisher', [(.015, 0), (.060, .02), (.072, .05), (.072, .30), (.060, .33), (.02, .345)], (.56, F + .70, FLOOR + .09), PAINT_RED, 24); lathe('In_Extinguisher_Valve', [(.02, 0), (.026, .01), (.026, .04), (.012, .05), (.012, .085)], (.90, F + .70, FLOOR + .09), CHROME, 12); tube('In_Extinguisher_Hose', bend([(.95, F + .70, FLOOR + .10), (.98, F + .70, FLOOR + .19), (.80, F + .69, FLOOR + .205), (.62, F + .70, FLOOR + .17)], .05), .010, PAINT_RED, res=1)
for i, x in enumerate((.64, .80)): lathe(f'In_Extinguisher_Strap_{i}', [(.0745, 0), (.0745, .018)], (x, F + .70, FLOOR + .09), DARK, 24, 'x', False)
# ---- rear wall: boxes with ring latches, rail
box('In_Locker_D', (-1.06, -.43), (BACK, BACK + .085), (2.46, 2.69), PAD, .015); box('In_Rail_Rear', (-.42, 1.08), (BACK, BACK + .022), (2.335, 2.375), GREEN, .004)
for i in range(4): x = -.41 + i * .372; box(f'In_Locker_{i}', (x, x + .365), (BACK, BACK + .055), (2.385, 2.685), PAD, .012); lathe(f'In_Locker_Ring_{i}', [(.018, -.002), (.018, .004), (.011, .004), (.009, 0)], (x + .19, BACK + .055, 2.60), CHROME, 14, 'y')
boxes('In_Wall_Ribs', [((x, x + .03), (BACK, BACK + .012), (1.62, 2.34)) for x in (-1.10, -.36, .16, .68)], GREEN, .5)
# ---- roof: beams, ring of the hatch with its lock, lamps, blind
boxes('In_Roof_Beams', [((-1.0, 1.0), (y - .02, y + .02), (2.722, 2.752)) for y in (F + .26, RY + .47)] + [((x - .015, x + .015), (F + .14, RY - .40), (2.728, 2.752)) for x in (-.62, 0, .62)], GREEN, .9)
lathe('In_Hatch_Ring', [(.44, .02), (.44, -.012), (.425, -.022), (.385, -.022), (.375, -.012), (.375, .02)], (0, RY, 2.745), GREEN, 40, 'z', False)
for n, x, m in (('Lamp', -.62, LAMP), ('Night', -.44, BLACK), ('Vent', -.80, BLACK)): lathe('In_Roof_Pot_' + n, [(.055, .02), (.055, -.008), (.042, -.012)], (x, F + 1.16, 2.738), GREEN, 20, 'z'); lathe('In_Roof_' + n, [(.040, .0), (.034, -.022), (.015, -.030)], (x, F + 1.16, 2.73), m, 16, 'z')
tube('In_Blind', [(-.86, Y1 - .025, 2.712), (.86, Y1 - .025, 2.712)], .016, BLACK, res=1); boxes('In_Blind_Holders', [((x - .012, x + .012), (Y1 - .05, Y1), (2.695, 2.745)) for x in (-.86, 0, .86)], GREEN, .11)
for s in (-1, 1): tube(f'In_Screen_Seal_{s}', [(s * x, Y1 - .003, z) for x, z in SCREEN], .013, BLACK, True, 1)
# ---- doors
for s, n in ((-1, 'L'), (1, 'R')):
    X = lambda d, s=s: s * (1.195 - d)
    LINING = fillet([(F + .46, 1.79), (F + .47, 1.70), (F + .79, 1.225), (CF - .13, 1.225), (CF - .13, 1.66), (CF - .27, 1.79)], .045, 4)
    prism('Door_In_Lining_' + n, LINING, 'x', X(-.004), X(.014), PAD, .005); seam('Door_In_Seal_' + n, s, WINDOW, .012, -.052, res=1)
    tube('Door_In_Crank_' + n, bend([(X(-.004), F + .95, 1.845), (X(.03), F + .95, 1.845), (X(.035), F + .87, 1.815), (X(.035), F + .83, 1.79)], .015), .008, DARK, res=1); lathe('Door_In_Crank_Base_' + n, [(.022, 0), (.020, -s * .016)], (X(0), F + .95, 1.845), DARK, 14)
    tube('Door_In_Grab_' + n, bend([(X(-.004), F + .56, 1.865), (X(.032), F + .575, 1.868), (X(.032), F + .77, 1.868), (X(-.004), F + .785, 1.865)], .02), .010, BLACK, res=1)
    o = box('Door_In_Latch_' + n, (X(-.004), X(.016)), (-.032, .032), (-.075, .075), DARK, .006); o.matrix_world = Matrix.Translation((0, F + .45, 1.60)) @ Matrix.Rotation(math.radians(-30), 4, 'X'); o = box('Door_In_Latch_Lever_' + n, (X(.014), X(.030)), (-.010, .010), (-.055, .045), CHROME, .004); o.matrix_world = Matrix.Translation((0, F + .45, 1.60)) @ Matrix.Rotation(math.radians(-30), 4, 'X')
    box('Door_In_Tray_' + n, (X(.004), X(.060)), (CF - .42, CF - .16), (1.225, 1.235), GREEN, .002); boxes('Door_In_Hooks_' + n, [((X(.052), X(.058)), (y, y + .03), (1.23, 1.27)) for y in (CF - .41, CF - .20)], BLACK, .11)
    if s < 0: prism('Door_In_Pocket_L', rect((F + .80, F + 1.02), (1.40, 1.60), .012), 'x', X(.012), X(.040), PAD, .004); box('Door_In_Pocket_Mouth_L', (X(.012), X(.018)), (F + .80, F + 1.02), (1.60, 1.735), BLACK, .003)
    else:
        DM = Matrix(((0, 0, -1, X(.022)), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); DM = DM @ Matrix.Diagonal((1, 1, 1, 1)); c = (F + .82, 1.33)
        lathe('Door_In_Paddle_R', [(.074, .0), (.074, -.006)], (X(.0155), *c), WHITE, 28); dial('Door_In_Paddle_Face_R', DM, circle(*c, .073), 'stop'); dial('Door_In_Paddle_Face2_R', DM, circle(*c, .073), 'stop', -.0002)
        tube('Door_In_Paddle_Stick_R', [(X(.022), F + .82, 1.35), (X(.026), F + .92, 1.70)], .010, WOOD, res=1); ribbon('Door_In_Paddle_Strap_R', [(X(.012), F + .72, 1.33), (X(.030), F + .82, 1.335), (X(.012), F + .92, 1.34)], .02, (0, 0, 1), BLACK)
