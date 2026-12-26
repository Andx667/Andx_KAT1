"""Export the KAT1 for the game: body with skeleton, wheel, canvas; detail levels, colliders, points. Writes export/manifest.json for tools/build_addon.py and export/kat1_export.blend for bake_surface.py, which has to run afterwards.
Run: blender -b --factory-startup kat1_5t.blend -P export_kat1.py
The same with kat1_7t.blend: only what differs from the 5 t (body, canvas, benches, rear lamps), names KAT1_7t_..., manifest_7t.json, kat1_export_7t.blend"""
import bpy, bmesh, json, math, os, re, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import camo_pattern as CP
OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1')
TYPE = re.search(r'kat1_(\w+)\.blend', bpy.data.filepath)[1]; FIVE = TYPE == '5t'; K = 'KAT1' if FIVE else f'KAT1_{TYPE}'; TAIL = '' if FIVE else '_' + TYPE
O = bpy.data.objects; sc = bpy.context.scene; SRC = [o for o in bpy.data.collections['KAT1'].objects if o.type != 'EMPTY']
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(HERE, 'export'), exist_ok=True); bpy.context.view_layer.update()
P = {o.name[2:]: o.matrix_world.translation.copy() for o in O if o.type == 'EMPTY' and o.name.startswith('P_')}
AXLES = sorted({round((min(v.co.y for v in o.data.vertices) + max(v.co.y for v in o.data.vertices)) / 2, 3) for o in SRC if o.name.startswith('Tyre_R')}, reverse=True)
tyre = O['Tyre_R1'].data.vertices; mid = lambda i: (min(v.co[i] for v in tyre) + max(v.co[i] for v in tyre)) / 2
TX, RADIUS = round(mid(0), 3), round(mid(2), 3)
GM = {k: bpy.data.materials.new(k) for k in ('metal_1mm_BF7032579F3C450F', 'engine_0B9EB7B9C8DCC6A5', 'fuel_tank_2E934203697527B6', 'vehicle_battery_5D38201F93B9DE65', 'differential_427C6C77966E41CB', 'rubber_tire_8F1BCCA995D7FA4B', 'rubber_tire_4mm_min_C2BF4F9689827271', 'glass_4mm_979682359EDD197C')}
METAL = 'metal_1mm_BF7032579F3C450F'
# ---- bones: name, parent, matrix
T = Matrix.Translation
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_door_l01', 'v_body', T(P['door_l'])), ('v_door_r01', 'v_body', T(P['door_r'])), ('v_steering_wheel', 'v_body', O['Steering_Rim'].matrix_world.copy()),
         ('v_tailgate', 'v_body', T(P['tailgate'])), ('v_step_l', 'v_tailgate', T(P['step_l'])), ('v_step_r', 'v_tailgate', T(P['step_r']))] + [('v_needle_' + n.lower(), 'v_body', O['Needle_' + n].matrix_world.copy()) for n in ('Speed', 'Oil', 'Tank')]
for i, y in enumerate(AXLES, 1):
    for s, side in ((-1, 'l'), (1, 'r')):
        n = f'{side}0{i}'; m = T((s * TX, y, RADIUS)); BONES.append(('v_suspension_' + n, 'v_body', m))
        if i == 1: BONES.append(('v_rotator_' + n, 'v_suspension_' + n, m))      # steered
        BONES.append(('v_wheel_' + n, ('v_rotator_' if i == 1 else 'v_suspension_') + n, m))
SIDE = {'L': 'v_door_l01', 'R': 'v_door_r01'}


BEDF, BEDR = max(v.co.y for v in O['Board_Front'].data.vertices), min(v.co.y for v in O['Board_Rear'].data.vertices)
def on5t(p): return p if FIVE or p[1] > BEDF else Vector((p[0], BEDF + (p[1] - BEDF) * 5.16 / (BEDF - BEDR), p[2]))      # the camouflage was traced on the 5 t: stretched along longer beds


# surfaces: two sheets, both with painted parts (camouflage in the first UV set) and plain-colour parts, whose colour is baked into the sheet
SHEET = {'KAT1_Body': 'Truck', 'KAT1_Wheel': 'Gear', 'KAT1_Canvas': 'Gear', 'KAT1_Benches': 'Gear', 'KAT1_Mount': 'Gear', 'KAT1_MG3': 'Gear', 'KAT1_Hatch': 'Gear'}
SWATCH = ('Rubber', 'Dark_Steel', 'Canvas', 'Lamp', 'Light_Orange', 'Light_Red', 'Plate_White', 'Wood', 'Seat', 'Pad', 'Panel', 'Poly', 'Chrome', 'Kit', 'Signal_Red', 'Mat', 'Gun_Black', 'Gun_Steel', 'Gun_Brass', 'Gun_Copper'); PAINT = 40
if not FIVE: SHEET = {f'{K}_{n}': 'Truck' + TYPE[:-1] for n in ('Body', 'Canvas', 'Benches')}      # one sheet of its own; the inside of the cab stays on that of the 5 t
INSIDE = re.compile(r'(In_|Door_In_|Steering_|Needle_)')      # a sheet of its own: seen from half a metre
# painted, but never in camouflage: drive, boxes, spare wheel, inside of the bed
GREEN = re.compile(r'(MG3_|Mount_|Hatch_|Rim|Hub|Axle|Diff|Storage|Intake|Silencer|Exhaust|Spare|Ladder|Rung|Winch|Rail_|Rail_Mid|Bed_Floor|Board_Front|Fire_Box|Bench|Gate_(?!Swage|Stiff|Hooks|Latch)|Roof_Frame|Roof_Ring|Roof_Hatch|Front_Handle|Can_|Chock|Kerb|Convoy|Tow_Hook_Rear|Tow_Hook_Wings|Tow_Lever|Rear_Stop|Indicator_Cage)'); PLAIN = bpy.data.materials.new('Paint_Plain')
PICTURE = re.compile(r'(Dials|Number_Plate|Plate_Digit\d|Sign_\w+)$')      # materials with a picture of their own, not on the sheets


def asset(o):
    if re.match(r'(Tyre|Tread|Rim|Hub|Hub_\w+)_[LR]\d$', o.name): return 'Wheel' if o.name.endswith('R1') else None
    if o.name.startswith(('MG3_', 'Mount_Jaw_', 'Mount_Pitch_')): return 'MG3'
    if o.name.startswith(('Mount_', 'Hatch_')): return o.name.split('_')[0]
    return 'Canvas' if o.name.startswith('Canvas') else 'Benches' if o.name.startswith('Bench_') else 'Body'


def bone(o):
    if o.name.startswith('Mount_'): return {'Base': 'v_root', 'Ring': 'v_turret_01', 'Jaw': 'w_root', 'Pitch': 'w_turret_vertical'}[o.name.split('_')[1]]
    if o.name.startswith('MG3_'): return 'w_turret_vertical'
    m = re.match(r'Door_(?:\w+_)?([LR])$', o.name)
    if o.name == 'Board_Rear' or o.name.startswith('Gate_') or re.match(r'Mark_Rear_[A-Z]', o.name): return 'v_tailgate'      # with the sign on it; Mark_Rear_1 to 6 are the digits of the plate
    if o.name.startswith('Step_'): return 'v_step_' + o.name[5].lower()
    if o.name in ('Needle_Speed', 'Needle_Oil', 'Needle_Tank'): return 'v_' + o.name.lower()
    return SIDE[m.group(1)] if m else 'v_steering_wheel' if o.name.startswith('Steering_') else 'v_body'


def of_cab(name):
    """the same material on the sheet of the cab"""
    n = ('Paint_Plain' if name == 'Paint_Green' else name) + '@Cab'; return bpy.data.materials.get(n) or bpy.data.materials.new(n)


def tag_cab(o, me):
    if INSIDE.match(o.name):
        for i, m in enumerate(me.materials):
            if m.name != 'Dials': me.materials[i] = of_cab(m.name)
    elif o.name in ('Cab', 'Door_L', 'Door_R'):            # inner faces of the shell
        k = len(me.materials); me.materials.append(of_cab('Paint_Green')); mid = Vector((0, AXLES[0] + .75, 2.0))
        for p in me.polygons:
            c = p.center
            if AXLES[0] + .1 < c.y < P['door_l'].y + .02 and c.z > 1.355 and abs(c.x) < 1.235 - .13 * max(c.z - 1.86, 0) and p.normal.dot(mid - c) > 0 and not (c.z > 2.77): p.material_index = k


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
    dg = bpy.context.evaluated_depsgraph_get(); new = []; marks = []
    for o in objs:
        for m in o.modifiers: m.show_viewport = not k
    dg.update()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg); me.transform(inv @ o.matrix_world)
        if not me.polygons or o.get('size', Vector(o.dimensions).length) < (0, .12, .5, 1)[k]: continue
        for q in [q.name for q in me.uv_layers if q.name != 'dial']: me.uv_layers.remove(me.uv_layers[q])
        if GREEN.match(o.name):
            for i, m in enumerate(me.materials):
                if m.name == 'Paint_Green': me.materials[i] = PLAIN      # survives the joining and thinning out
        tag_cab(o, me); n = O.new('tmp', me); col.objects.link(n)
        if arm: n.vertex_groups.new(name=bone(o)).add(range(len(me.vertices)), 1, 'REPLACE')
        (marks if o.name.startswith('Mark_') else new).append(n)      # pictures join after the thinning, which would tear them
    bpy.ops.object.select_all(action='DESELECT')
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); n = bpy.context.view_layer.objects.active; n.name = f'{name}_LOD{k}'; me = n.data; me.name = n.name
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.dissolve_degenerate(b, dist=.0002, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces, ngon_method='EAR_CLIP'); b.to_mesh(me); b.free()
    if k: m = n.modifiers.new('d', 'DECIMATE'); m.ratio = (1, .6, .35, .2)[k]; bpy.ops.object.modifier_apply(modifier='d')
    if marks:
        bpy.ops.object.select_all(action='DESELECT')
        for q in [*marks, n]: q.select_set(True)
        bpy.context.view_layer.objects.active = n; bpy.ops.object.join(); me = n.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    dial = [tuple(q.uv) for q in me.uv_layers['dial'].data] if 'dial' in me.uv_layers else None
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='UV_Metres'); u, w = me.uv_layers['UVMap'].data, me.uv_layers['UV_Metres'].data
    sw = me.attributes.new('swatch', 'INT', 'FACE').data; used = [m.name.partition('@') for m in me.materials]; final = [k + s for s in ([SHEET[name], 'Cab'] if name == K + '_Body' else [SHEET[name]]) for k in ('Paint_', 'Parts_')] + ['Dials', 'Glass'] + sorted({m[0] for m in used if PICTURE.match(m[0])}); new = []
    for p in me.polygons:
        ax = max(range(3), key=lambda q: abs(p.normal[q])); i, j = ((1, 2), (0, 2), (0, 1))[ax]; m, _, s = used[p.material_index]; s = s or SHEET[name]; paint = m.startswith('Paint'); at = [me.vertices[k].co for k in p.vertices]
        f = CP.place(CP.view(on5t(p.center), p.normal) if m == 'Paint_Green' and s.startswith('Truck') and name == K + '_Body' else 'P', p.normal); sw[p.index].value = PAINT if paint else SWATCH.index(m) if m in SWATCH else 0
        new.append(final.index(m if m == 'Glass' or PICTURE.match(m) else ('Paint_' if paint else 'Parts_') + s))
        for l, c in zip(p.loop_indices, at): u[l].uv = w[l].uv = dial[l] if PICTURE.match(m) else f(on5t(c)); w[l].uv = w[l].uv if PICTURE.match(m) else (c[i], c[j])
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
    for n in names: me = O[n].data.copy(); me.transform(inv @ O[n].matrix_world); b.from_mesh(me)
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


def save(col, folder=''):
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
    low = [o.name for o in col.all_objects if o.name.startswith('UCX_') and o.get('usage') == 'Vehicle' and min((o.matrix_world @ v.co).z for v in o.data.vertices) < .8]
    if low: raise SystemExit(f'colliders too close to the ground: {low}')
    print('FBX', col.name, round(os.path.getsize(f) / 1e6, 2), 'MB', len(m['colliders']), 'colliders')


LEVELS = 4; by = {k: [o for o in SRC if asset(o) == k] for k in ('Body', 'Wheel', 'Canvas', 'Benches', 'Mount', 'MG3', 'Hatch')}
F = AXLES[0]; bb = lambda n: [(min((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices), max((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices)) for i in range(3)]
C = coll(K + '_Body'); A = armature(K + '_Body', C)
for k in range(LEVELS): lod(K + '_Body', by['Body'], Matrix(), A, k, C)
# what the truck bumps into things with
for n, y, z in (('Cab_Upper', (-9, 9), (1.55, 9)), ('Cab_Front', (F + .75, 9), (.9, 1.6)), ('Cab_Rear', (-9, F - .55), (.9, 1.6))): collider('UCX_' + n, hull(raw(['Cab']), y, z), C, A, 'v_body', 'Vehicle')
floor, front, rear = bb('Bed_Floor'), bb('Board_Front'), bb('Board_Rear'); fr = bb('Frame_1')
BED = {'Floor': (floor[0], (rear[1][0], front[1][1]), (1.42, bb('Bed_Planks')[2][1])), 'Front': front, 'Rear': rear, 'Left': ((-1.25, -1.20), (rear[1][0], front[1][1]), (1.5, 2.32)), 'Right': ((1.20, 1.25), (rear[1][0], front[1][1]), (1.5, 2.32))}
PARTS = {'Frame': ((-.46, .46), fr[1], (.98, 1.42)), 'Bumper': bb('Bumper'), 'Storage_L': bb('Storage_-1'), 'Storage_R': bb('Storage_1'), **{'Bed_' + k: v for k, v in BED.items()}}
for n, r in PARTS.items():
    b = 'v_tailgate' if n == 'Bed_Rear' else 'v_body'; cube('UCX_' + n, *r, C, A, b, 'Vehicle'); cube('UCX_FG_' + n, *r, C, A, b, 'FireGeo')
collider('UTM_FG_Cab', tri(raw(['Cab'])), C, A, 'v_body', 'FireGeo')
for s, b in SIDE.items(): cube('UCX_FG_Door_' + s, *bb('Door_' + s), C, A, b, 'FireGeo')
# names the damage zones look up; the size of the tank is a guess
for n, x, y, z, g in (('Engine', *bb('Engine'), 'engine_0B9EB7B9C8DCC6A5'), ('Gearbox', *bb('Gearbox'), 'differential_427C6C77966E41CB'), ('FuelTank', (.75, 1.2), (F - 1.2, F - .6), (1.0, 1.5), 'fuel_tank_2E934203697527B6'), ('Battery', (-1.18, -.80), (F - 1.18, F - .80), (.98, 1.55), 'vehicle_battery_5D38201F93B9DE65')):
    cube('UCX_FG_' + n, x, y, z, C, A, 'v_body', 'FireGeo', g)
for i, y in enumerate(AXLES, 1):
    for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}0{i}', (s * (TX - .18), s * (TX + .18)), (y - .45, y + .45), (0.02, 1.2), C, A, 'v_body', 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B')
cab = bb('Cab'); cube('BOXVOL_Cabin', cab[0], (F + .08, cab[1][1] + .02), (1.12, 2.84), C, A, 'v_body', None, None)      # tells the engine where the cabin is
FACE = {'driver_getin': ('getin_l', -90), 'passenger_getin': ('getin_r', 90), 'driver_idle': ('driver_idle', 0), 'passenger_m_idle': ('passenger_m_idle', 0), 'passenger_r_idle': ('passenger_r_idle', 0), 'v_fuel_cap': ('fuel', 0), 'v_fx_exhaust': ('exhaust', 0), 'COM_KAT1': ('com', 0), 'mount_slot': ('mount', 0)}
for n, (p, r) in FACE.items():
    e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(P[p]) @ Matrix.Rotation(math.radians(r), 4, 'Z'); link(e, C, A, 'v_body')
save(C)
if FIVE:
    C = coll('KAT1_Wheel'); inv = T((-TX, -AXLES[0], -RADIUS))
    for k in range(LEVELS): lod('KAT1_Wheel', by['Wheel'], inv, None, k, C)
    for n, u in (('VC', 'VehicleComplex'), ('FG', 'FireGeo')): collider(f'UCX_{n}_Wheel', hull(raw(['Tyre_R1', 'Tread_R1'], inv)), C, None, None, u, 'rubber_tire_4mm_min_C2BF4F9689827271')
    save(C)
C = coll(K + '_Canvas')
for k in range(LEVELS): lod(K + '_Canvas', by['Canvas'], Matrix(), None, k, C)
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
    C = coll('KAT1_MG3'); inv = T(-P['jaw']); A = armature('KAT1_MG3', C, [('w_root', None, Matrix()), ('w_turret_vertical', 'w_root', Matrix())])
    for k in range(LEVELS): lod('KAT1_MG3', by['MG3'], inv, A, k, C)
    for n, p in (('mount_bore', P['gun']), ('mount_muzzle', P['muzzle'])): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = inv @ T(p); link(e, C, A, 'w_turret_vertical')
    collider('UCX_FG_MG3', hull(raw(['MG3_Receiver', 'MG3_Stock', 'MG3_Barrel'], inv)), C, A, 'w_turret_vertical', 'FireGeo'); save(C)
    C = coll('KAT1_Hatch'); inv = T(-P['mount'])
    for k in range(LEVELS): lod('KAT1_Hatch', by['Hatch'], inv, None, k, C)
    collider('UCX_FG_Hatch', hull(raw(['Hatch_Lid'], inv)), C, None, None, 'FireGeo'); save(C)
MAN['lift'] = {'KAT1_Mount': P['mount'].z, 'KAT1_Hatch': P['mount'].z, 'KAT1_MG3': P['jaw'].z}      # height above the ground, for the dust
if not FIVE: MAN['lift'] = {}
# lamps: a thin shell over each lens that glows, with hit box and repair point as the game's lamp prefab needs them
for side in 'LR':
    for n, src in (('Head', 'Headlight_'), ('Indicator_F', 'Indicator_'), ('Indicator_R', 'Rear_Turn_'), ('Rear', 'Rear_Light_'))[0 if FIVE else 2:]:
        name = f'{K}_Light_{n}' + ('' if n.startswith('Ind') else '_') + side; C = coll(name); q = raw([src + side]); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.normal_update()
        for v in q.verts: v.co += v.normal * .0015
        bmesh.ops.triangulate(q, faces=q.faces); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); me.materials.append(O[src + side].data.materials[0]); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(name + '_LOD0', me))
        r = bb(src + side); cube('UCX_FG_Light', *r, C, None, None, 'FireGeo', 'glass_4mm_979682359EDD197C'); centre = [(a + b) / 2 for a, b in r]; empty('interaction_point', centre); save(C, 'Lights'); MAN[name]['centre'] = [round(v, 3) for v in centre]
MAN['wheel'] = {'radius': RADIUS, 'x': TX, 'axles': AXLES}
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f'kat1_export{TAIL}.blend'))
json.dump(MAN, open(os.path.join(HERE, 'export', f'manifest{TAIL}.json'), 'w'), indent=1)
