"""Export of the mine laying trailer: run by export_kat1.py for kat1_miv.blend with its functions. The wheels are those of the truck.
v_wheel_l02 and r02 are not wheels one sees: a pair of small rollers below the drawbar, on which the trailer stands when it is not coupled"""
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_support', 'v_body', T(P['support'])), ('v_opener', 'v_body', T(P['opener'])), ('v_plough', 'v_body', T(P['plough']))]
SKID = .15      # radius of the rollers
for i, y, r in ((1, 0, RADIUS), (2, P['support'].y, SKID)):
    for s, side in ((-1, 'l'), (1, 'r')): m = T((s * (TX if i == 1 else .42), y, r)); BONES += [(f'v_suspension_{side}0{i}', 'v_body', m), (f'v_wheel_{side}0{i}', f'v_suspension_{side}0{i}', m)]
by = {k: [o for o in SRC if asset(o) == k] for k in ('Body', 'Mine', 'Load')}
bb = lambda n: [(min((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices), max((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices)) for i in range(3)]
C = coll(K + '_Body'); A = armature(K + '_Body', C, BONES)
for k in range(LEVELS + bool(FINE)): lod(K + '_Body', by['Body'], Matrix(), A, k, C)      # the first with the close-up parts of miv_closeup.py
SOLID = {'Frame': ((-.67, .67), (-1.38, 1.12), (.81, .95)), 'Rear': ((-1.05, 1.05), (-1.46, -1.28), (.82, 1.13)), 'Neck': ((-.24, .24), (1.12, 1.95), (.81, .95)), 'Box_Left': bb('Box_Left_Lid')[:2] + [(.95, 1.30)], 'Box_Right': bb('Box_Right_Lid')[:2] + [(.95, 1.226)], 'Tank': bb('Hydraulic_Tank'), 'Engine': ((-1.0, -.42), (.90, 1.44), (.93, 1.60)), 'Posts': ((-.38, .38), (1.12, 1.36), (.95, 1.30))}
for n, r in SOLID.items(): cube('UCX_' + n, *r, C, A, 'v_body', 'Vehicle'); cube('UCX_FG_' + n, *r, C, A, 'v_body', 'FireGeo')
for s in 'LR':
    q = raw([f'Guard_{s}']); me = hull(q, (-.62, .62), (1.27, 9)); collider(f'UCX_Guard_{s}', me, C, A, 'v_body', 'Vehicle')      # hollow below: the wheel is there
    for k, (y, z) in enumerate((((-.9, -.33), (.6, 1.45)), ((-.35, .41), (1.35, 1.45)), ((.38, .9), (.6, 1.45)))): collider(f'UCX_FG_Guard_{s}{k}', hull(raw([f'Guard_{s}']), y, z), C, A, 'v_body', 'FireGeo')
    collider(f'UCX_FG_Post_{s}', hull(raw([f'Post_{s}'])), C, A, 'v_body', 'FireGeo')
collider('UCX_Chute', hull(raw(['Chute_Side_L', 'Chute_Side_R', 'Chute_Trough_L', 'Chute_Trough_R'])), C, A, 'v_body', 'Vehicle'); collider('UCX_FG_Chute', hull(raw(['Chute_Side_L', 'Chute_Side_R', 'Chute_Trough_L', 'Chute_Trough_R'])), C, A, 'v_body', 'FireGeo')
collider('UCX_FG_Desk', hull(raw(['Desk_Box'])), C, A, 'v_body', 'FireGeo'); collider('UCX_FG_Bar', hull(raw(['Bar_Link', 'Bar_Shank'])), C, A, 'v_body', 'FireGeo'); collider('UCX_FG_Jack', hull(raw(['Jack_Tube'])), C, A, 'v_body', 'FireGeo')
collider('UCX_FG_Support', hull(raw(['Support_Wheel'])), C, A, 'v_support', 'FireGeo'); collider('UCX_FG_Opener', hull(raw(['Opener_Side_L', 'Opener_Side_R'])), C, A, 'v_opener', 'FireGeo')
for s in 'LR': cube(f'UCX_FG_Share_{s}', *bb(f'Share_{s}'), C, A, 'v_plough', 'FireGeo')
for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}01', (s * (TX - .18), s * (TX + .18)), (-.45, .45), (.02, 1.2), C, A, 'v_body', 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B')
FACE = {'eye': ('eye', 0), 'operator_idle': ('operator', 90), 'operator_getin': ('getin', 90), 'desk': ('desk', 0), 'jack': ('jack', 0), 'mine_drop': ('drop', 0), 'v_fx_exhaust': ('exhaust', 0), 'COM_KAT1': ('com', 0)}
for n, (p, r) in FACE.items(): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(P[p]) @ Matrix.Rotation(math.radians(r), 4, 'Z'); link(e, C, A, 'v_body')
save(C)
C = coll(K + '_Mine'); inv = T(-P['mine'])
for k in range(LEVELS): lod(K + '_Mine', by['Mine'], inv, None, k, C)
HIGH = .20      # taller than the mine: the volume below the wheels that sets off mines ends 2 cm above the ground, a buried mine has to reach it
q = bmesh.new(); bmesh.ops.create_cone(q, cap_ends=True, segments=12, radius1=.155, radius2=.155, depth=HIGH, matrix=T((0, 0, HIGH / 2))); me = bpy.data.meshes.new('m'); q.to_mesh(me); q.free()
collider('UCX_Mine', me, C, None, None, 'MineTriggerFire')      # the layer of the game's own mine
save(C); C = coll(K + '_Load'); inv = T(-P['load'])
for k in range(LEVELS): lod(K + '_Load', by['Load'], inv, None, k, C)
for i in range(4): q = [(a + d, b + d) for (a, b), d in zip(bb(f'Load_Posts_{i}'), -P['load'])]; cube(f'UCX_Cage_{i}', *q, C, None, None, 'Vehicle'); cube(f'UCX_FG_Cage_{i}', *q, C, None, None, 'FireGeo')
save(C); MAN['lift'] = {}


def lens(name, src):
    """lamp: thin shell in front of the lens, with hit box and repair point"""
    global C
    C = coll(name); q = raw([src]); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.normal_update()
    for v in q.verts: v.co += v.normal * .0015
    bmesh.ops.triangulate(q, faces=q.faces); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); me.materials.append(O[src].data.materials[0]); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(name + '_LOD0', me)); r = bb(src); c = [(a + b) / 2 for a, b in r]
    cube('UCX_FG_Light', *r, C, None, None, 'FireGeo', 'glass_4mm_979682359EDD197C'); e = O.new('interaction_point', None); e.matrix_world = T(c); C.objects.link(e); save(C, 'Lights'); MAN[name]['centre'] = [round(v, 3) for v in c]


for s in 'LR': lens(f'{K}_Light_Indicator_R{s}', 'Rear_Turn_' + s); lens(f'{K}_Light_Rear_{s}', 'Rear_Light_' + s)
GONE = re.compile(r'Tyre|Tread|^Mark_|^Rear_(Light|Turn|Reflector|Lever)|^Reflector|^Marker|^Convoy|^Triangle|Flap|^Chock|^Seat_|^Hose|Cable|^Junction_Lead|^Desk_(Knob|Gauge|Strap|Spiral)|^Engine_(Filter|Tank|Intake)|Bolts|Nuts|^(Mine|Load)_|^Plate_Back|^Bar_Plug|Labels')
rim = (bb('Rim_R1')[2][1] - bb('Rim_R1')[2][0]) / 2; DN = T((0, 0, rim - RADIUS)) @ Matrix.Rotation(math.radians(1.5), 4, 'Y') @ Matrix.Rotation(math.radians(-3), 4, 'X'); WRECK = bpy.data.materials.new('Wreck_Burnt'); SHEET[K + '_Wreck'] = 'Trailer'
C = coll(K + '_Wreck'); objs = [o for o in SRC if not GONE.search(o.name)]
for k in range(LEVELS):
    lod(K + '_Wreck', objs, DN, None, k, C); me = O[f'{K}_Wreck_LOD{k}'].data; me.materials.clear(); me.materials.append(WRECK); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); u, w = me.uv_layers['UVMap'].data, me.uv_layers['UV_Metres'].data
    for p in me.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]
        for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; u[l].uv = w[l].uv = (c[i] / 2, c[j] / 2)
for n, r in (('Frame', ((-1.0, 1.0), (-1.38, 1.12), (.35, .75))), ('Rear', ((-1.05, 1.05), (-1.4, -.85), (.5, 1.05))), ('Bar', ((-.2, .2), (1.1, 2.9), (.35, .75))), ('Wheels', ((-1.2, 1.2), (-.3, .3), (.05, 1.1)))):
    for pre, u in (('UCX_', 'Vehicle'), ('UCX_FG_', 'FireGeo')): cube(pre + n, *r, C, None, None, u)
save(C)
MAN['miv'] = {'eye': [round(v, 3) for v in P['eye']], 'skid': SKID, 'drop': [round(v, 3) for v in P['drop']]}
json.dump(MAN, open(os.path.join(HERE, 'export', f'manifest{TAIL}.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f'kat1_export{TAIL}.blend')); print('EXPORT DONE')
