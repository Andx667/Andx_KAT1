"""Export of the cabin: run by export_kat1.py for kat1_shelter.blend with its functions. Models in the coordinates of the truck, no bones"""
A_, B_, FL, H, W = CP.REAR, CP.FRONT, CP.FLOOR, CP.TALL, CP.WIDE / 2; by = {k: [o for o in SRC if asset(o) == k] for k in ('Body', 'Antennas', 'Ladder', 'Ladder_Rail', 'Door', 'Room')}
bb = lambda n: [(min((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices), max((O[n].matrix_world @ v.co)[i] for v in O[n].data.vertices)) for i in range(3)]
TH, FF = .05, ((-W, W), (A_, B_)); SOLID = {'Floor': (*FF, (FL + .02, FL + .06)), 'Roof': (*FF, (FL + H - TH, FL + H)), 'Left': ((-W, -W + TH), (A_, B_), (FL + .06, FL + H - TH)), 'Right': ((W - TH, W), (A_, B_), (FL + .06, FL + H - TH)), 'Front': ((-W, W), (B_ - TH, B_), (FL + .06, FL + H - TH)),
         'Rear_Left': ((-W, -.525), (A_, A_ + TH), (FL + .06, FL + H - TH)), 'Rear_Right': ((.405, W), (A_, A_ + TH), (FL + .06, FL + H - TH)), 'Rear_Top': ((-.525, .405), (A_, A_ + TH), (FL + 1.965, FL + H - TH)),
         'Units': ((-.80, .80), (B_, .745), (FL + .02, 3.04)), 'Top': ((-.55, .55), (B_, B_ + .50), (3.04, 3.54))}
y0, y1, f0 = A_ + TH, B_ - TH, FL + .06      # racks and desks collide with the cabin, not with the room: colliders of two attached units push each other away and the truck jumps
FURNITURE = {'Rack_L': ((-W + TH, -.60), (y0 + .16, y0 + 1.46), (f0, f0 + 1.80)), 'Rack_R': ((.60, W - TH), (y0 + .16, y0 + 2.08), (f0, f0 + 1.80)), 'Desk_Front': ((-W + TH, .44), (y1 - .58, y1), (f0 + .70, f0 + .74)), 'Desk_Right': ((.49, W - TH), (y0 + 2.14, y1), (f0 + .70, f0 + .74))}
levels = lambda n: LEVELS + any(asset(o) == n for o in FINE)      # one more in front with the close-up parts of cabin_closeup.py


def room():
    """a unit of its own, with the seats"""
    global C
    C = coll(K + '_Room')
    for k in range(LEVELS): lod(K + '_Room', by['Room'], Matrix(), None, k, C)
    for n, r in FURNITURE.items(): cube('UCX_FG_' + n, *r, C, None, None, 'FireGeo')      # hit by bullets only
    def empty(n, p, turn=0): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(p) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); C.objects.link(e)
    empty('passenger_l1_idle', P['op1_idle']); empty('passenger_r1_idle', P['op2_idle'], -90); g = P['door']; empty('door_rear', (g.x, A_, FL + 1.0))
    for n, x, turn in (('getin', 0, 0), ('getout_l', -.35, 180), ('getout_r', .35, 180)): empty('passenger_' + n, (g.x + x, A_ - 1.75, 0), turn)
    for n in ('lamp1', 'lamp2'): empty(n, P[n])
    save(C)


if TYPE == 'workshop':      # the repair truck: only the inside is its own, cabin, door, ladder and wreck are those of the command post
    room(); MAN['lift'] = {}; json.dump(MAN, open(os.path.join(HERE, 'export', f'manifest{TAIL}.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f'kat1_export{TAIL}.blend')); print('EXPORT DONE'); sys.exit()
C = coll(K + '_Body')
for k in range(levels('Body')): lod(K + '_Body', by['Body'], Matrix(), None, k, C)
for n, r in SOLID.items(): cube('UCX_' + n, *r, C, None, None, 'Vehicle'); cube('UCX_FG_' + n, *r, C, None, None, 'FireGeo')
for n, r in FURNITURE.items(): cube('UCX_' + n, *r, C, None, None, 'Vehicle')
for n in ('door', 'com'): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = T(P[n]); C.objects.link(e)
save(C); room(); C = coll(K + '_Antennas')
for k in range(LEVELS): lod(K + '_Antennas', by['Antennas'], Matrix(), None, k, C)
save(C); MAN['lift'] = {}
for n, p in (('Ladder', 'ladder'), ('Ladder_Rail', 'rail'), ('Door', 'hinge')):      # each around its hinge. No colliders on the ladder: one that reaches the ground would lift the truck
    C = coll(f'{K}_{n}')
    for k in range(levels(n)): lod(f'{K}_{n}', by[n], T(-P[p]), None, k, C)
    if n == 'Door': cube('UCX_FG_Door', (-1.025, -.095), (.0, .05), (.06, 1.965), C, None, None, 'FireGeo'); cube('UCX_Door', (-1.0, -.12), (.0, .05), (.085, 1.94), C, None, None, 'Vehicle')      # stops bullets, and people: 2.5 cm clear of floor and frame, a door that touches the truck throws it about
    save(C, lift=P[p].z)
# burnt: shell, castings, units, door; as lopsided as the wreck of the 7 t (DN of export_kat1.py)
rim = (bb('Rim_R1')[2][1] - bb('Rim_R1')[2][0]) / 2; DN = T((0, 0, rim - RADIUS)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y'); WRECK = bpy.data.materials.new('Wreck_Burnt'); SHEET[K + '_Wreck'] = 'Shelter'
GONE = re.compile(r'Antenna|Chain|Window_(Pane|Rubber|Bars)|_In_|Rivets|Bolts|Warning|Ladder_(Rail|Slots)|Openings|Loops|Knob|Stay'); C = coll(K + '_Wreck'); objs = [o for o in by['Body'] + by['Door'] if not GONE.search(o.name) and Vector(o.dimensions).length > .12]
for k in range(LEVELS):
    lod(K + '_Wreck', objs, DN, None, k, C); me = O[f'{K}_Wreck_LOD{k}'].data; me.materials.clear(); me.materials.append(WRECK); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); u, w = me.uv_layers['UVMap'].data, me.uv_layers['UV_Metres'].data
    for p in me.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]
        for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; u[l].uv = w[l].uv = (c[i] / 2, c[j] / 2)
d = rim - RADIUS
for n, (x, y, z) in {**SOLID, 'Door': ((-.525, .405), (A_, A_ + TH), (FL + .06, FL + 1.965))}.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, None, None, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, None, None, 'FireGeo')
save(C); MAN['shelter'] = {'rear': round(A_, 3), 'front': round(B_, 3), 'floor': FL, 'top': round(FL + H, 3), 'ladder': [round(v, 3) for v in P['ladder']], 'hinge': [round(v, 3) for v in P['hinge']], 'rail': [round(v, 3) for v in P['rail'] - P['ladder']]}
json.dump(MAN, open(os.path.join(HERE, 'export', f'manifest{TAIL}.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f'kat1_export{TAIL}.blend')); print('EXPORT DONE')
