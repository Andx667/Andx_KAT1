"""Export the KAT1 for the game: body with skeleton, wheel, canvas; detail levels, colliders, points. Writes export/manifest.json for tools/build_addon.py and export/kat1_export.blend for bake_surface.py, which has to run afterwards.
Run: blender -b --factory-startup kat1_5t.blend -P export_kat1.py
The same with kat1_7t.blend: only what differs from the 5 t (body, canvas, benches, rear lamps), names KAT1_7t_..., manifest_7t.json, kat1_export_7t.blend
With -- gun after kat1_5t.blend only ring, gun and their wreck, into kat1_export_gun.blend; the rest of the manifest stays. bake_surface.py then takes that file"""
import bpy, bmesh, json, math, os, re, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import camo_pattern as CP
OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1')
TYPE = re.search(r'kat1_(\w+)\.blend', bpy.data.filepath)[1]; FIVE = TYPE == '5t'; BOX = TYPE in ('shelter', 'workshop'); MIV = TYPE == 'miv'; OWN = MIV or BOX; K = 'KAT1' if FIVE else 'KAT1_MiV' if MIV else 'KAT1_Workshop' if TYPE == 'workshop' else 'KAT1_Shelter' if BOX else f'KAT1_{TYPE}'; TAIL = '' if FIVE else '_' + TYPE; STEER = 2 if TYPE == '10t' else 1; GUN = FIVE and 'gun' in sys.argv      # steered axles; only the gun
O = bpy.data.objects; sc = bpy.context.scene; SRC = [o for o in bpy.data.collections['KAT1'].objects if o.type != 'EMPTY' and 'fine' not in o]; FINE = [o for o in bpy.data.collections['KAT1'].objects if 'fine' in o]      # cab_closeup.py: only for the nearest level of the body, in place of the parts marked 'coarse'
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(HERE, 'export'), exist_ok=True); bpy.context.view_layer.update()
P = {o.name[2:]: o.matrix_world.translation.copy() for o in O if o.type == 'EMPTY' and o.name.startswith('P_')}
AXLES = sorted({round((min(v.co.y for v in o.data.vertices) + max(v.co.y for v in o.data.vertices)) / 2, 3) for o in SRC if o.name.startswith('Tyre_R')}, reverse=True)
tyre = O['Tyre_R1'].data.vertices; mid = lambda i: (min(v.co[i] for v in tyre) + max(v.co[i] for v in tyre)) / 2
TX, RADIUS = round(mid(0), 3), round(mid(2), 3)
GM = {k: bpy.data.materials.new(k) for k in ('metal_1mm_BF7032579F3C450F', 'engine_0B9EB7B9C8DCC6A5', 'fuel_tank_2E934203697527B6', 'vehicle_battery_5D38201F93B9DE65', 'differential_427C6C77966E41CB', 'rubber_tire_8F1BCCA995D7FA4B', 'rubber_tire_4mm_min_C2BF4F9689827271', 'glass_4mm_979682359EDD197C')}
METAL = 'metal_1mm_BF7032579F3C450F'
# ---- bones: name, parent, matrix
T = Matrix.Translation
if BOX: import camo_shelter as CP      # a pattern of its own
if OWN: P.update({k: Vector() for k in ('door_l', 'door_r', 'tailgate', 'step_l', 'step_r', 'mount')}); [O.new(n, None) for n in ('Steering_Rim', 'Needle_Speed', 'Needle_Oil', 'Needle_Tank')]      # not on the trailer, whose bones are in export_miv.py, nor on the cabin
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_door_l01', 'v_body', T(P['door_l'])), ('v_door_r01', 'v_body', T(P['door_r'])), ('v_steering_wheel', 'v_body', O['Steering_Rim'].matrix_world.copy()),
         ('v_tailgate', 'v_body', T(P['tailgate'])), ('v_step_l', 'v_tailgate', T(P['step_l'])), ('v_step_r', 'v_tailgate', T(P['step_r']))] + [('v_needle_' + n.lower(), 'v_body', O['Needle_' + n].matrix_world.copy()) for n in ('Speed', 'Oil', 'Tank')]
HINGE = Vector((-.435, P['mount'].y + .435, 2.80)); BONES += [('v_hatch_lift', 'v_body', T(HINGE)), ('v_hatch', 'v_hatch_lift', T(HINGE))]      # the lid is lifted out of its ring and swivels a quarter turn to the left, where the ring of the MG3 has it too
for i, y in enumerate(AXLES, 1):
    for s, side in ((-1, 'l'), (1, 'r')):
        n = f'{side}0{i}'; m = T((s * TX, y, RADIUS)); BONES.append(('v_suspension_' + n, 'v_body', m))
        if i <= STEER: BONES.append(('v_rotator_' + n, 'v_suspension_' + n, m))      # steered
        BONES.append(('v_wheel_' + n, ('v_rotator_' if i <= STEER else 'v_suspension_') + n, m))
BOARDS = sorted(k for k in P if k.startswith('board_')); BONES += [('v_' + k, 'v_body', T(P[k])) for k in BOARDS]      # side boards, each on its hinge
SIDE = {'L': 'v_door_l01', 'R': 'v_door_r01'}


BEDF, BEDR = (0, 0) if OWN else (max(v.co.y for v in O['Board_Front'].data.vertices), min(v.co.y for v in O['Board_Rear'].data.vertices))
SEAM = min((o.data.vertices[0].co.y for o in SRC if o.name == 'Bed_Beam_L_Front'), default=0)      # 10 t: second post of the bed


def on5t(c=None):
    """-> where a point of the bed lies on the 5 t, whose camouflage was traced. c: centre of a camouflaged face, nothing: plain paint.
    7 t: stretched by a tenth. 10 t: the first two boards as they are, the third is the second one mirrored at the post between them, the rear end is that of the 5 t. Real 10 t repeat black and brown on every board in much the same way"""
    if FIVE or OWN or c and c[1] > BEDF: return lambda p: p
    if c and TYPE == '10t': f = (lambda y: y - BEDR - 4.36) if c[1] < BEDR + .13 else (lambda y: 2 * SEAM - y) if c[1] < SEAM else (lambda y: y)
    else: f = lambda y: y if y > BEDF else BEDF + (y - BEDF) * 5.16 / (BEDF - BEDR)
    return lambda p: Vector((p[0], f(p[1]), p[2]))


# surfaces: two sheets, both with painted parts (camouflage in the first UV set) and plain-colour parts, whose colour is baked into the sheet
SHEET = {'KAT1_Body': 'Truck', 'KAT1_Wheel': 'Gear', 'KAT1_Canvas': 'Gear', 'KAT1_Benches': 'Gear', 'KAT1_Mount': 'Gun', 'KAT1_MG3': 'Gun', 'KAT1_Hatch': 'Gear', 'KAT1_Mount_Wreck': 'Gun', 'KAT1_Hook': 'Gear', 'KAT1_Cable': 'Gear'}
SWATCH = ('Rubber', 'Dark_Steel', 'Canvas', 'Lamp', 'Light_Orange', 'Light_Red', 'Plate_White', 'Wood', 'Seat', 'Pad', 'Panel', 'Poly', 'Chrome', 'Kit', 'Signal_Red', 'Mat', 'Gun_Black', 'Gun_Steel', 'Gun_Brass', 'Gun_Copper', 'Mint', 'Floor', 'Blue', 'Lit_Green', 'Seat_Brown'); PAINT = 40
if not FIVE: SHEET = {f'{K}_{n}': 'Truck' + TYPE[:-1] for n in ('Body', 'Canvas', 'Benches')}      # one sheet of its own; the inside of the cab stays on that of the 5 t
if MIV: SHEET = {K + '_Body': 'Trailer', K + '_Mine': 'Trailer', K + '_Load': 'Trailer'}
if BOX: SHEET = {K + '_Body': 'Shelter', K + '_Antennas': 'Shelter', K + '_Ladder': 'Shelter', K + '_Ladder_Rail': 'Shelter', K + '_Door': 'Shelter', K + '_Room': 'Workshop' if TYPE == 'workshop' else 'Post'}
# the bed with its boards, and the tank on it: a second sheet per type, so that both get sharper. Canvas and benches of 7 t and 10 t lie on it too
BEDS = None if OWN else 'Bed' + ('' if FIVE else TYPE[:-1]); BED_PART = re.compile(r'(Bed_|Board|Post_|Rail|Gate_|Step_[LR]_)')
if BEDS and not FIVE: SHEET[K + '_Canvas'] = SHEET[K + '_Benches'] = BEDS
SHEET[K + '_Tank'] = BEDS or SHEET[K + '_Body']; SHEET[K + '_Tank_Wreck'] = SHEET[K + '_Wreck'] = 'Truck'      # wrecks get a material of their own
# outside of the cab on a sheet of its own: everything ahead of the rear wall but the drive. 7 t and 10 t use the sheet of the 5 t for each part that is the same there (front_parts.json, written by the export of the 5 t)
SAME = os.path.join(HERE, 'export', 'front_parts.json'); sign = lambda o: [o.type, len(getattr(o.data, 'vertices', ())), *(round(x, 4) for f in (min, max) for x in (f((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for i in range(3)))]; OF5 = json.load(open(SAME)) if TYPE in ('7t', '10t') else {}
FRONT = TYPE in ('5t', '7t', '10t') and re.compile(r'(?!In_|Door_In_|Steering_|Needle_|Frame|Cross|Engine|Gearbox|Transfer|Shaft|Axle|Diff|Track_Rod|Drum|Spring|Arm_|Damper|Wheel_House|Winch|Mark_|Tyre|Tread|Rim|Hub|Spare_[LR]?\d)')
INSIDE = re.compile(r'(In_|Door_In_|Steering_|Needle_)')      # a sheet of its own: seen from half a metre
# painted, but never in camouflage: drive, boxes, spare wheel, inside of the bed
GREEN = re.compile(r'(MG3_|Mount_|Hatch_|Rim|Hub|Axle|Diff|Storage|Mudguard_(?!Bar)|Intake|Silencer|Exhaust|Spare|Ladder|Rung|Winch|Rail_|Rail_Mid|Bed_Floor|Board_Front|Fire_Box|Bench|Gate_(?!Swage|Stiff|Hooks|Latch)|Roof_Frame|Roof_Ring|Roof_Hatch|Front_Handle|Can_|Chock|Kerb|Fuel_|Convoy|Tow_Hook_Rear|Tow_Hook_Wings|Tow_Lever|Rear_Stop|Indicator_Cage)')
if MIV: GREEN = re.compile(r'(Bar_|Jack_|Support_|Share_|Opener_|Desk_|Hydraulic_|Seat_|Mine_|Load_|Shaft_|Catcher|Drum_|Arm_|Spring_|Chock|Walk_Mesh|Engine_(?!Bed|Guard)|Chute_(Floor|Trough|Wing))')
if BOX: GREEN = re.compile(r'(Unit_|Ladder_|Mast_|Step_|Vent_Lid|Door_Window_Cover|Room_|Antenna_|Rail_)')
PLAIN = bpy.data.materials.new('Paint_Plain')
PICTURE = re.compile(r'(Dials|Radio|Placards|Text_Tank\d|Load_Class_\d+|Number_Plate|Plate_Digit\d|Sign_\w+)$')      # materials with a picture of their own, not on the sheets


def asset(o):
    if re.match(r'(Tyre|Tread|Rim|Hub)(_\w+)?_[LR]\d$', o.name): return 'Wheel' if o.name.endswith('R1') and not OWN else None
    if BOX: return 'Antennas' if o.name.startswith('Antenna_') else 'Ladder_Rail' if o.name.startswith('Rail_Ladder') else 'Ladder' if o.name.startswith('Ladder_') else 'Door' if o.name.startswith('Door_') else 'Room' if o.name.startswith(('Room_', 'Mark_Room_')) else 'Body'
    if MIV: return {'Mine': 'Mine', 'Load': 'Load'}.get(o.name.split('_')[0], 'Body')
    if o.name.startswith(('MG3_', 'Mount_Jaw_')): return 'MG3'
    if o.name.startswith(('Mount_', 'Hatch_')): return o.name.split('_')[0]
    if o.name.startswith(('Fuel_', 'Mark_Fuel_')): return 'Tank'
    return o.name.split('_')[0] if o.name.startswith(('Hook_', 'Cable_')) else 'Canvas' if o.name.startswith('Canvas') else 'Benches' if o.name.startswith('Bench_') else 'Body'


CLOSE = ('Body', 'Door', 'Ladder', 'Ladder_Rail', None) if BOX else ('Body', 'Wheel', 'Tank', None)      # models that get one more level in front
if [o.name for o in FINE if asset(o) not in CLOSE]: raise SystemExit('close-up parts of a model without a level for them: %s' % [(o.name, asset(o)) for o in FINE if asset(o) not in CLOSE])


def bone(o):
    if MIV: return {'Support': 'v_support', 'Opener': 'v_opener', 'Share': 'v_plough'}.get(o.name.split('_')[0], 'v_body')
    if o.name.startswith('Mount_'): return {'Base': 'v_root', 'Ring': 'v_turret_01', 'Jaw': 'w_root'}[o.name.split('_')[1]]
    if o.name.startswith('MG3_'): r = re.match(r'MG3_(?:Round|Link)_(\d+)$', o.name); g = re.match(r'MG3_(Cover|Handle|Bolt|Barrel|Trigger|Box|Lid)(_|$)', o.name); return 'w_belt_' + r[1] if r else 'w_' + g[1].lower() if g else 'w_turret_vertical' if o.name.startswith('MG3_Cradle') else 'w_gun'
    m = re.match(r'Door_(?:\w+_)?([LR])$', o.name)
    if o.name == 'Board_Rear' or o.name.startswith('Gate_') or re.match(r'Mark_Rear_[A-Z]', o.name): return 'v_tailgate'      # with the sign on it; Mark_Rear_1 to 6 are the digits of the plate
    q = re.match(r'(?:Board|Board_Ends|Board_Eyes|Board_Latches|Rail|Rail_Mid|Rail_Foot)_([LR]\d)(?:_[A-Z]\w*)?$', o.name)      # with their loops, bolts and chains
    if q: return 'v_board_' + q[1].lower()
    if o.name.startswith('Step_'): return 'v_step_' + o.name[5].lower()
    if o.name in ('Needle_Speed', 'Needle_Oil', 'Needle_Tank'): return 'v_' + o.name.lower()
    return SIDE[m.group(1)] if m else 'v_steering_wheel' if o.name.startswith('Steering_') else 'v_body'


def of_cab(name):
    """the same material on the sheet of the cab"""
    n = ('Paint_Plain' if name == 'Paint_Green' else name) + '@Cab'; return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def tag_cab(o, me):
    if OWN: return
    if INSIDE.match(o.name):
        for i, m in enumerate(me.materials):
            if m.name != 'Dials': me.materials[i] = of_cab(m.name)
    elif o.name in ('Cab', 'Door_L', 'Door_R'):            # inner faces of the shell
        k = len(me.materials); me.materials.append(of_cab('Paint_Green')); mid = Vector((0, AXLES[0] + .75, 2.0))
        for p in me.polygons:
            c = p.center
            if AXLES[0] + .1 < c.y < P['door_l'].y + .02 and c.z > 1.355 and abs(c.x) < 1.235 - .13 * max(c.z - 1.86, 0) and p.normal.dot(mid - c) > 0 and not (c.z > 2.77): p.material_index = k


def in_front(o): return bool(FRONT) and asset(o) == 'Body' and bool(FRONT.match(o.name)) and min((o.matrix_world @ Vector(c)).y for c in o.bound_box) >= .90 and (FIVE or OF5.get(o.name) == sign(o))


def tag_front(o, me):
    if not in_front(o): return
    for i, m in enumerate(me.materials):
        if '@' not in m.name and not PICTURE.match(m.name) and m.name != 'Glass': n = m.name + '@Front'; me.materials[i] = bpy.data.materials.get(n) or bpy.data.materials.new(n)


def tag_bed(o, me, name):
    if not BEDS or name != K + '_Body' or not BED_PART.match(o.name): return      # not the wreck: it has a material of its own
    for i, m in enumerate(me.materials):
        if '@' not in m.name and not PICTURE.match(m.name) and m.name != 'Glass': n = m.name + '@' + BEDS; me.materials[i] = bpy.data.materials.get(n) or bpy.data.materials.new(n)


def coll(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c


def armature(name, col, bones=BONES):
    a = O.new(name + '_Armature', bpy.data.armatures.new(name + '_Skeleton')); col.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b, p, m in bones:
        e = a.data.edit_bones.new(b); e.head = (0, 0, 0); e.tail = (0, .1, 0); e.matrix = m.normalized(); e.length = .1; e.parent = a.data.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return a


def link(o, col, arm, b):
    m = o.matrix_world.copy(); col.objects.link(o)
    if arm: o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = m


def lod(name, objs, inv, arm, k, col):
    """one joined mesh per detail level, every part weighted 100 % to its bone"""
    if GUN and SHEET[name] != 'Gun': return
    more = [o for o in FINE if name == f'{K}_{asset(o)}']; five = bool(more); q = max(k - 1, 0) if five else k      # q: today's level. With close-up parts the body has one more, the levels behind it stay as they were
    if five and not k: objs = [o for o in objs if 'coarse' not in o] + more
    dg = bpy.context.evaluated_depsgraph_get(); new = []; marks = []
    for o in objs:
        for m in o.modifiers: m.show_viewport = not q
    dg.update()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg); me.transform(inv @ o.matrix_world)
        if not me.polygons or o.get('size', Vector(o.dimensions).length) < (0, .12, .5, 1)[q]: continue
        for w in [w.name for w in me.uv_layers if w.name != 'dial']: me.uv_layers.remove(me.uv_layers[w])
        if GREEN.match(o.name):
            for i, m in enumerate(me.materials):
                if m.name == 'Paint_Green': me.materials[i] = PLAIN      # survives the joining and thinning out
        tag_cab(o, me); tag_front(o, me); tag_bed(o, me, name); n = O.new('tmp', me); col.objects.link(n)
        if arm: n.vertex_groups.new(name=bone(o)).add(range(len(me.vertices)), 1, 'REPLACE')
        (marks if o.name.startswith('Mark_') else new).append(n)      # pictures join after the thinning, which would tear them
    bpy.ops.object.select_all(action='DESELECT')
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); n = bpy.context.view_layer.objects.active; n.name = f'{name}_LOD{k}'; me = n.data; me.name = n.name
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.dissolve_degenerate(b, dist=.0002, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces, ngon_method='EAR_CLIP'); b.to_mesh(me); b.free()
    if q: m = n.modifiers.new('d', 'DECIMATE'); m.ratio = (1, .6, .35, .2)[q]; bpy.ops.object.modifier_apply(modifier='d')
    if marks:
        bpy.ops.object.select_all(action='DESELECT')
        for w in [*marks, n]: w.select_set(True)
        bpy.context.view_layer.objects.active = n; bpy.ops.object.join(); me = n.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    dial = [tuple(q.uv) for q in me.uv_layers['dial'].data] if 'dial' in me.uv_layers else None
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='UV_Metres'); u, w = me.uv_layers['UVMap'].data, me.uv_layers['UV_Metres'].data
    sw = me.attributes.new('swatch', 'INT', 'FACE').data; used = [m.name.partition('@') for m in me.materials]; final = [k + s for s in ([SHEET[name], 'Cab'] + ['Front'] * bool(FRONT) + [BEDS] * bool(BEDS) if name in (K + '_Body', K + '_Wreck') else [SHEET[name]]) for k in ('Paint_', 'Parts_')] + ['Dials', 'Glass'] + sorted({m[0] for m in used if PICTURE.match(m[0])}); new = []
    for p in me.polygons:
        ax = max(range(3), key=lambda q: abs(p.normal[q])); i, j = ((1, 2), (0, 2), (0, 1))[ax]; m, _, s = used[p.material_index]; s = s or SHEET[name]; paint = m.startswith('Paint'); at = [me.vertices[k].co for k in p.vertices]
        camo = m == 'Paint_Green' and s.startswith(('Truck', 'Bed', 'Front', 'Trailer', 'Shelter')) and name in (K + '_Body', K + '_Door'); q5 = on5t(p.center if camo else None); f = CP.skewed(p.center) if camo and MIV else CP.place(CP.view(q5(p.center), p.normal) if camo else 'P', p.normal); sw[p.index].value = PAINT if paint else SWATCH.index(m) if m in SWATCH else 0
        new.append(final.index(m if m == 'Glass' or PICTURE.match(m) else ('Paint_' if paint else 'Parts_') + s))
        for l, c in zip(p.loop_indices, at): u[l].uv = w[l].uv = dial[l] if PICTURE.match(m) else f(q5(c)); w[l].uv = w[l].uv if PICTURE.match(m) else (c[i], c[j])
    me.materials.clear()
    for q in final: me.materials.append(bpy.data.materials.get(q) or bpy.data.materials.new(q))
    me.polygons.foreach_set('material_index', new)
    for i in reversed(range(len(final))):
        if i not in new: me.materials.pop(index=i)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    if arm: n.parent = arm; n.modifiers.new('Armature', 'ARMATURE').object = arm
    print('LOD', n.name, 'tris', len(me.polygons), 'materials', len(me.materials))


def collider(name, me, col, arm, b, usage, gm=METAL):
    me.materials.clear(); me.materials.append(GM[gm])
    for p in me.polygons: p.material_index = 0
    o = O.new(name, me); link(o, col, arm, b); o['usage'] = usage


def raw(names, inv=Matrix()):
    b = bmesh.new()
    for n in names: me = O[n].data.copy() if O[n].type == 'MESH' else bpy.data.meshes.new_from_object(O[n]); me.transform(inv @ O[n].matrix_world); b.from_mesh(me)
    return b


def hull(b, y=(-9, 9), z=(-9, 9)):
    for co, no in (((0, y[0], 0), (0, -1, 0)), ((0, y[1], 0), (0, 1, 0)), ((0, 0, z[0]), (0, 0, -1)), ((0, 0, z[1]), (0, 0, 1))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new()
    for v in vs: b.verts.new(v)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.015); r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def tri(b):
    bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.dissolve_degenerate(b, dist=.0005, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def cube(name, x, y, z, col, arm, b, usage, gm=METAL):
    """x, y, z: from/to"""
    q = bmesh.new(); bmesh.ops.create_cube(q, size=1); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); r = (x, y, z); me.transform(Matrix.Diagonal((*(abs(a[1] - a[0]) for a in r), 1)))
    if gm: me.materials.append(GM[gm])
    o = O.new(name, me); o.matrix_world = T([(a[0] + a[1]) / 2 for a in r]); link(o, col, arm, b)      # not o.location: it only counts once the object is in the scene
    if usage: o['usage'] = usage


plain = lambda n: re.sub(r'(_used)?(\.\d{3})?$', '', n)
MAN = {}


def save(col, folder='', lift=0):
    """lift: height of the model's origin above the ground"""
    if GUN and col.name not in ('KAT1_Mount', 'KAT1_MG3', 'KAT1_Mount_Wreck'): MAN[col.name] = {}; return
    for o in list(col.all_objects):                                    # free the plain name for this file
        b = re.sub(r'\.\d{3}$', '', o.name)
        if b != o.name:
            if b in O: O[b].name = b + '_used'
            o.name = b
    f = os.path.join(OUT, folder, col.name + '.fbx'); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f, collection=col.name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))   # no user name in shared files
    m = MAN[col.name] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
    for o in sorted(col.all_objects, key=lambda x: x.name):
        if o.type == 'ARMATURE':
            m['bones'] = {b.name: [round(v, 4) for v in (o.matrix_world @ b.matrix_local).translation] for b in o.data.bones}
        elif o.type == 'EMPTY': m['points'][o.name] = [round(v, 4) for v in o.matrix_world.translation]
        elif o.name.startswith('BOXVOL_'): pass
        elif re.match(r'(UCX|UTM)_', o.name): m['colliders'][o.name] = {'usage': o['usage'], 'materials': [s.material.name for s in o.material_slots]}
        else: m['meshes'][o.name] = len(o.data.polygons); m['materials'] = sorted(set(m['materials']) | {s.material.name for s in o.material_slots})
    low = [o.name for o in col.all_objects if o.name.startswith('UCX_') and o.get('usage') == 'Vehicle' and min((o.matrix_world @ v.co).z for v in o.data.vertices) + lift < .8 and not re.search('Wreck|Load', col.name)]
    if low: raise SystemExit(f'colliders too close to the ground: {low}')
    print('FBX', col.name, round(os.path.getsize(f) / 1e6, 2), 'MB', len(m['colliders']), 'colliders')


if BOX: LEVELS = 4; exec(compile(open(os.path.join(HERE, 'export_shelter.py'), encoding='utf8').read(), 'export_shelter.py', 'exec')); sys.exit()
if MIV: LEVELS = 4; exec(compile(open(os.path.join(HERE, 'export_miv.py'), encoding='utf8').read(), 'export_miv.py', 'exec')); sys.exit()
LEVELS = 4; by = {k: [o for o in SRC if asset(o) == k] for k in ('Body', 'Wheel', 'Canvas', 'Benches', 'Mount', 'MG3', 'Hatch', 'Hook', 'Cable', 'Tank')}
F = AXLES[0]; bb = lambda n: [(min((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices), max((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices)) for i in range(3)]
C = coll(K + '_Body'); A = armature(K + '_Body', C)
for k in range(LEVELS + bool(FINE)): lod(K + '_Body', by['Body'], Matrix(), A, k, C)
# what the truck bumps into things with
for n, y, z in (('Cab_Upper', (-9, 9), (1.55, 9)), ('Cab_Front', (F + .75, 9), (.9, 1.6)), ('Cab_Rear', (-9, F - .55), (.9, 1.6))): collider('UCX_' + n, hull(raw(['Cab']), y, z), C, A, 'v_body', 'Vehicle')
floor, front, rear = bb('Bed_Floor'), bb('Board_Front'), bb('Board_Rear'); fr = bb('Frame_1')
BED = {'Floor': (floor[0], (rear[1][0], front[1][1]), (1.42, bb('Bed_Planks')[2][1])), 'Front': front, 'Rear': rear}
BED.update({k.capitalize(): (tuple(sorted((s * 1.20, s * 1.25))), bb(f'Board_{k[6:].upper()}')[1], (1.5, 2.32)) for k in BOARDS for s in [-1 if k[6] == 'l' else 1]})
PARTS = {'Frame': ((-.46, .46), fr[1], (.98, 1.42)), 'Bumper': bb('Bumper'), 'Storage_L': bb('Storage_-1'), 'Storage_R': bb('Storage_1'), **{'Bed_' + k: v for k, v in BED.items()}}
for n, r in PARTS.items():
    b = 'v_tailgate' if n == 'Bed_Rear' else 'v_' + n[4:].lower() if n.startswith('Bed_Board_') else 'v_body'; cube('UCX_' + n, *r, C, A, b, 'Vehicle'); cube('UCX_FG_' + n, *r, C, A, b, 'FireGeo')
collider('UTM_FG_Cab', tri(raw(['Cab'])), C, A, 'v_body', 'FireGeo')
for s, b in SIDE.items(): cube('UCX_FG_Door_' + s, *bb('Door_' + s), C, A, b, 'FireGeo')
# names the damage zones look up; the size of the tank is a guess
for n, x, y, z, g in (('Engine', *bb('Engine'), 'engine_0B9EB7B9C8DCC6A5'), ('Gearbox', *bb('Gearbox'), 'differential_427C6C77966E41CB'), ('FuelTank', (.75, 1.2), (F - 1.2, F - .6), (1.0, 1.5), 'fuel_tank_2E934203697527B6'), ('Battery', (-1.18, -.80), (F - 1.18, F - .80), (.98, 1.55), 'vehicle_battery_5D38201F93B9DE65')):
    cube('UCX_FG_' + n, x, y, z, C, A, 'v_body', 'FireGeo', g)
for i, y in enumerate(AXLES, 1):
    for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}0{i}', (s * (TX - .18), s * (TX + .18)), (y - .45, y + .45), (0.02, 1.2), C, A, 'v_body', 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B')
cab = bb('Cab'); cube('BOXVOL_Cabin', cab[0], (F + .08, cab[1][1] + .02), (1.12, 2.84), C, A, 'v_body', None, None)      # tells the engine where the cabin is
FACE = {'driver_getin': ('getin_l', -90), 'passenger_getin': ('getin_r', 90), 'driver_idle': ('driver_idle', 0), 'passenger_m_idle': ('passenger_m_idle', 0), 'passenger_r_idle': ('passenger_r_idle', 0), 'v_fuel_cap': ('fuel', 0), 'v_fx_exhaust': ('exhaust', 0), 'COM_KAT1': ('com', 0), 'winch_front': ('winch_front', 0), 'winch_rear': ('winch_rear', 0), 'mount_slot': ('mount', 0)}
for n, (p, r) in FACE.items():
    e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(P[p]) @ Matrix.Rotation(math.radians(r), 4, 'Z'); link(e, C, A, 'v_body')
save(C)
if FIVE:
    C = coll('KAT1_Wheel'); inv = T((-TX, -AXLES[0], -RADIUS))
    for k in range(LEVELS + bool(FINE)): lod('KAT1_Wheel', by['Wheel'], inv, None, k, C)
    for n, u in (('VC', 'VehicleComplex'), ('FG', 'FireGeo')): collider(f'UCX_{n}_Wheel', hull(raw(['Tyre_R1', 'Tread_R1'], inv)), C, None, None, u, 'rubber_tire_4mm_min_C2BF4F9689827271')
    save(C)
if by['Tank']:      # tank unit of the tanker, on the bed
    C = coll(K + '_Tank')
    for k in range(LEVELS + bool(FINE)): lod(K + '_Tank', by['Tank'], Matrix(), None, k, C)
    SHELLS = [i for i in (1, 2, 3) if f'Fuel_Shell_{i}' in O]
    PUMP = ((-1.03, 1.03), bb('Fuel_Tray')[1], (1.58, 2.60))
    for i in SHELLS:
        collider(f'UCX_FG_Tank_{i}', hull(raw([f'Fuel_Shell_{i}'])), C, None, None, 'FireGeo', 'fuel_tank_2E934203697527B6'); collider(f'UCX_Tank_{i}', hull(raw([f'Fuel_Shell_{i}'])), C, None, None, 'Vehicle')
    cube('UCX_FG_Pump', *PUMP, C, None, None, 'FireGeo'); cube('UCX_Pump', *PUMP, C, None, None, 'Vehicle')
    for n, p in (('COM_FuelTank', P['tank_com']), ('fuel_cap', P['tank_cap']), ('pump', P['tank_pump'])): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(p); C.objects.link(e)
    save(C)
# benches with their seats; people on them look inwards
C = coll(K + '_Benches')
for k in range(LEVELS): lod(K + '_Benches', by['Benches'], Matrix(), None, k, C)
b0, b1 = bb('Bench_Slat_L0'), bb('Bench_Slat_L2')
for s, n in ((-1, 'L'), (1, 'R')): cube('UCX_FG_Bench_' + n, (s * .76, s * 1.16), b0[1], b0[2], C, None, None, 'FireGeo')


def empty(name, p, turn=0):
    e = O.new(name, None); e.empty_display_size = .1; e.matrix_world = T(p) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); C.objects.link(e)


S = {o.name[2:]: o.matrix_world.translation.copy() for o in O if o.type == 'EMPTY' and o.name.startswith('S_')}
for n, p in S.items():
    if n != 'rear': empty(f'passenger_{n.lower()}_idle', p, -90 if n[0] == 'L' else 90)
y = S['rear'].y; empty('passenger_getin', (0, y - .75, 0)); empty('passenger_getout_l', (-.5, y - .7, 0), 180); empty('passenger_getout_r', (.5, y - .7, 0), 180); empty('door_rear', (0, y, 1.9)); save(C)
if FIVE:
    # ring with the machine gun; the names of the bones are those of the game's HMMWV, whose animations drive them. The gun with its fork is a weapon of its own
    at = lambda n: T(P[n] - P['mount']); inv = T(-P['mount']); RINGBONES = [('v_root', None, Matrix()), ('v_turret_01', 'v_root', Matrix()), ('gunner_idle', 'v_root', at('gunner'))]
    C = coll('KAT1_Mount'); A = armature('KAT1_Mount', C, RINGBONES)
    for k in range(LEVELS): lod('KAT1_Mount', by['Mount'], inv, A, k, C)
    for n, p in (('gun_slot', P['jaw']), ('hatch_top', P['mount'])): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = inv @ T(p); link(e, C, A, 'v_turret_01' if n == 'gun_slot' else 'v_root')
    collider('UCX_FG_Ring', hull(raw(['Mount_Ring_Race'], inv)), C, A, 'v_turret_01', 'FireGeo'); collider('UCX_FG_Lid', hull(raw(['Mount_Base_Lid'], inv)), C, A, 'v_root', 'FireGeo'); save(C)
    C = coll('KAT1_MG3'); inv = T(-P['jaw']); at = lambda n: T(P[n] - P['jaw'])
    # box, lid and belt hang on the post, not on the gun: the script bends the belt between the two (Andx_CoreMG3Component)
    A = armature('KAT1_MG3', C, [('w_root', None, Matrix()), ('w_turret_vertical', 'w_root', at('pitch')), ('w_gun', 'w_turret_vertical', at('pitch'))] + [('w_' + n[4:], 'w_root' if n.startswith(('gun_belt', 'gun_box', 'gun_lid')) else 'w_gun', at(n)) for n in P if n.startswith('gun_')])
    for k in range(LEVELS): lod('KAT1_MG3', by['MG3'], inv, A, k, C)
    for n, p in (('mount_bore', P['port']), ('mount_muzzle', P['muzzle'])): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = inv @ T(p); link(e, C, A, 'w_gun')
    collider('UCX_FG_MG3', hull(raw(['MG3_Receiver', 'MG3_Stock', 'MG3_Barrel'], inv)), C, A, 'w_turret_vertical', 'FireGeo'); save(C)
    C = coll('KAT1_Hatch'); inv = T(-HINGE)
    for k in range(LEVELS): lod('KAT1_Hatch', by['Hatch'], inv, None, k, C)
    collider('UCX_FG_Hatch', hull(raw(['Hatch_Lid'], inv)), C, None, None, 'FireGeo'); save(C)
if FIVE:
    for k_ in ('Hook', 'Cable'):      # winch: what the players carry, and one metre of rope, which the game stretches
        C = coll('KAT1_' + k_); inv = T(-P[k_.lower()])
        for k in range(2): lod('KAT1_' + k_, by[k_], inv, None, k, C)
        save(C)
MAN['lift'] = {'KAT1_Hook': 1, 'KAT1_Cable': 1, 'KAT1_Mount': P['mount'].z, 'KAT1_Hatch': HINGE.z, 'KAT1_MG3': P['jaw'].z}      # height above the ground, for the dust
if not FIVE: MAN['lift'] = {}
# lamps: a thin shell over each lens that glows, with hit box and repair point as the game's lamp prefab needs them
for side in 'LR':
    for n, src in (('Head', 'Headlight_'), ('Indicator_F', 'Indicator_'), ('Indicator_R', 'Rear_Turn_'), ('Rear', 'Rear_Light_'))[0 if FIVE else 2:]:
        name = f'{K}_Light_{n}' + ('' if n.startswith('Ind') else '_') + side; C = coll(name); q = raw([src + side]); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.normal_update()
        for v in q.verts: v.co += v.normal * .0015
        bmesh.ops.triangulate(q, faces=q.faces); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); me.materials.append(O[src + side].data.materials[0]); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(name + '_LOD0', me))
        r = bb(src + side); cube('UCX_FG_Light', *r, C, None, None, 'FireGeo', 'glass_4mm_979682359EDD197C'); centre = [(a + b) / 2 for a, b in r]; empty('interaction_point', centre); save(C, 'Lights'); MAN[name]['centre'] = [round(v, 3) for v in centre]


def shell(name, parts, gap=.0008):
    """thin glowing copy just in front of the unlit parts: (mesh, material), no hit box"""
    C = coll(name); q = bmesh.new(); me = bpy.data.meshes.new(name)
    for i, (p, m) in enumerate(parts):
        n0 = len(q.faces); q.from_mesh(p); q.faces.ensure_lookup_table(); me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        for g in q.faces[n0:]: g.material_index = i
    q.normal_update()
    for v in q.verts: v.co += v.normal * gap
    bmesh.ops.triangulate(q, faces=q.faces); q.to_mesh(me); q.free()
    if not me.uv_layers: me.uv_layers.new(name='UV_Metres')
    C.objects.link(O.new(name + '_LOD0', me)); save(C, 'Lights')


def moved(n): me = O[n].data.copy(); me.transform(O[n].matrix_world); return me


# blackout lights at the rear: white cross and two small red lamps; 8312 to 8317 show none at the front
shell(K + '_Light_Convoy', [(moved('Convoy_Cross'), 'Glow_Cross'), (moved('Convoy_Lens_L'), 'Glow_Convoy'), (moved('Convoy_Lens_R'), 'Glow_Convoy')], .004); r_ = [bb('Convoy_Cross')[i] for i in range(3)]; MAN[K + '_Light_Convoy']['centre'] = [round((a + b) / 2, 3) for a, b in r_]
if FIVE:
    shell('KAT1_Light_Dials', [(moved('In_Dial_' + n), 'Dials_Glow') for n in ('Speed', 'Air', 'Oil', 'Tank')])
    # warning lamps: one field each of the picture 'warn', 8 across and 3 down
    q = moved('In_Warn'); uv = [Vector(d.uv) for d in q.uv_layers['dial'].data]; co = [q.vertices[l.vertex_index].co.copy() for l in q.loops]; lo = [min(p[i] for p in uv) for i in (0, 1)]; hi = [max(p[i] for p in uv) for i in (0, 1)]
    corner = lambda u, v: co[min(range(len(uv)), key=lambda i: (uv[i] - Vector((u, v))).length)]; a, eu_, ev = corner(*lo), corner(hi[0], lo[1]) - corner(*lo), corner(lo[0], hi[1]) - corner(*lo)
    for n, i, j in (('High', 3, 0), ('Blink', 3, 1), ('Handbrake', 4, 2), ('Battery', 5, 0), ('Oil', 6, 0), ('Heat', 6, 2)):
        s = [((i + x) / 8, 1 - (j + y) / 3) for x, y in ((.05, .95), (.95, .95), (.95, .05), (.05, .05))]; me = bpy.data.meshes.new('w'); me.from_pydata([tuple(a + eu_ * x + ev * y) for x, y in s], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name='dial').data
        for k, (x, y) in enumerate(s): u[k].uv = (lo[0] + (hi[0] - lo[0]) * x, lo[1] + (hi[1] - lo[1]) * y)
        shell('KAT1_Light_Warn_' + n, [(me, 'Dials_Glow')])
# burnt-out wrecks: no glass, tyres, wood, canvas or small parts; on the rims, a little lopsided, driver's door open. The gun on its ring is a second one, which replaces the ring
GONE = re.compile(r'Tyre|Tread|Glass|Mirror|Windscreen|Wiper|Seal$|Seal_|^Mark_|^Plate_|^Marker|^Indicator|^Headlight_[LR]|^Lamp_|^Rear_(Light|Turn|Reflector)|^Reflector|^Convoy|^Needle|^Gate_Reflector|^In_(?!Console|Bench|Wall|Hatch|Column|Roof)|Mudflap|^Can_|^Chock|^Bed_Planks|^Bench|^Canvas|^MG3_|^Mount_|^Fuel_|^Hook_|^Cable_|^Winch_(Rope|Eye|Ferrule)|^Fire_|Label|Bolts|Nuts|^Exhaust_Mouth|^Bumper_Rubber')
rim = (bb('Rim_R1')[2][1] - bb('Rim_R1')[2][0]) / 2; DN = T((0, 0, rim - RADIUS)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y'); WRECK = bpy.data.materials.new('Wreck_Burnt')
turn = T(P['door_l']) @ Matrix.Rotation(math.radians(-48), 4, 'Z') @ T(-P['door_l'])
for o in SRC:
    if bone(o) == 'v_door_l01': o.matrix_world = turn @ o.matrix_world
bpy.context.view_layer.update()


def wreck(name, objs, inv):
    C = coll(name)
    if GUN and SHEET[name] != 'Gun': return C
    for k in range(LEVELS):
        lod(name, objs, inv, None, k, C); me = O[f'{name}_LOD{k}'].data; me.materials.clear(); me.materials.append(WRECK); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); u, w = me.uv_layers['UVMap'].data, me.uv_layers['UV_Metres'].data
        for p in me.polygons:
            i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]
            for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; u[l].uv = w[l].uv = (c[i] / 2, c[j] / 2)
    return C


C = wreck(K + '_Wreck', [o for o in SRC if not GONE.search(o.name) and Vector(o.dimensions).length > .12], DN); d = rim - RADIUS
collider('UCX_Cab_Upper', hull(raw(['Cab'], DN), (-9, 9), (1.55 + d, 9)), C, None, None, 'Vehicle'); cube('UCX_Cab_Lower', *bb('Cab')[:2], (.65, 1.6 + d), C, None, None, 'Vehicle')
for n, (x, y, z) in PARTS.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, None, None, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, None, None, 'FireGeo')
for i, y in enumerate(AXLES, 1): cube(f'UCX_Axle_{i}', (-TX - .15, TX + .15), (y - rim * .8, y + rim * .8), (0, 2 * rim), C, None, None, 'Vehicle')
collider('UTM_FG_Cab', tri(raw(['Cab'], DN)), C, None, None, 'FireGeo'); save(C)
if by['Tank']:
    C = wreck(K + '_Tank_Wreck', [o for o in by['Tank'] if not re.search(r'^Mark_|Hose|Chain|Nozzle|Bolts', o.name) and Vector(o.dimensions).length > .12], DN)
    for i in SHELLS: collider(f'UCX_FG_Tank_{i}', hull(raw([f'Fuel_Shell_{i}'], DN)), C, None, None, 'FireGeo'); collider(f'UCX_Tank_{i}', hull(raw([f'Fuel_Shell_{i}'], DN)), C, None, None, 'Vehicle')
    save(C)
# places are those on the truck: the wreck has no mount_slot, so the game puts the ring to the origin of the truck
if FIVE: C = wreck('KAT1_Mount_Wreck', [o for o in by['Mount'] + by['MG3'] if Vector(o.dimensions).length > .05], DN); collider('UCX_FG_Ring', hull(raw(['Mount_Ring_Race'], DN)), C, None, None, 'FireGeo'); save(C)
MAN['wheel'] = {'radius': RADIUS, 'x': TX, 'axles': AXLES}
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f'kat1_export{"_gun" if GUN else TAIL}.blend'))
if GUN: OLD = json.load(open(os.path.join(HERE, 'export', 'manifest.json'))); OLD.update({n: MAN[n] for n in ('lift', 'KAT1_Mount', 'KAT1_MG3', 'KAT1_Mount_Wreck')}); MAN = OLD
LAST = os.path.join(HERE, 'export', f'manifest{TAIL}.json')
if FIVE and not GUN: json.dump({o.name: sign(o) for o in SRC + FINE if in_front(o)}, open(SAME, 'w'))
elif OF5: print('FRONT not the same as on the 5 t:', sorted(o.name for o in SRC + FINE if o.name in OF5 and not in_front(o)))
if FIVE and not GUN and os.path.exists(LAST): MAN['sheets'] = json.load(open(LAST)).get('sheets', {})      # bake_surface.py -- body renews only two of them
json.dump(MAN, open(LAST, 'w'), indent=1)
