"""Close-up parts of the mine laying trailer, only for the nearest detail level (issue 16). Run by miv.py at its end, with a copy of the variables. Helpers from cab_closeup.py and chassis_closeup.py.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Every place and size is that of the coarse part. What the photos show beyond that is in miv_details.py, run at the end.
Turned parts, thin bars and loops are made again with more sides from the calls miv.py has noted in CALLS, everything else is a copy with rounder edges. The stand-in mine and its cages stay as they are.
Not from a photo: heads and washers of the bolts, how round the edges are (PLAN.md, Estimates)."""
def borrow(file, *names_):      # not that of miv.py: it would put the functions into the variables there
    for n in ast.parse(open(os.path.join(HERE, file), encoding='utf8').read()).body:
        if isinstance(n, ast.FunctionDef) and n.name in names_: exec(compile(ast.Module([n], []), file, 'exec'), globals())


borrow('cab_closeup.py', 'new_name', 'fine', 'smooth', 'join', 'turned'); borrow('chassis_closeup.py', 'put')
Z = Vector((0, 0, 1)); LEAVE = re.compile(r'(Mine|Load|Mark|Tyre|Tread|Rim|Hub|Rear_(Light|Turn)|Plate_Back|Seat_Pan)(_|$)')      # lamps: the export makes their glowing shells from the coarse ones
PARTS = OLD = {o.name: o for o in col.objects if o.type != 'EMPTY' and not LEAVE.match(o.name)}
hexbolt = lambda c, d, r, h: [turned([(r * 1.5, 0), (r * 1.5, h * .22), (r * 1.4, h * .3)], c, d, 12), turned([(r, h * .25), (r, h * .95), (r * .84, h * 1.15)], c, d, 6)]


def again(name, **more):
    """the same call with more sides, in place of the coarse part"""
    f, a, k = CALLS[name]; o = f(new_name(name), *a, **{**k, **more})
    if name.startswith('Desk_'): o.data.transform(D)
    return fine(smooth(o, 40), name)


def edges(o, width, seg):
    q = o.modifiers.new('Bevel', 'BEVEL'); q.width = width; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(35); return o


for n, o in list(PARTS.items()):
    f, a, k = CALLS.get(n, (None, (), {})); kind = f.__name__ if f else ''; thin = min(o.dimensions)
    if kind == 'studs' and (k.get('n') or (a[4] if len(a) > 4 else 6)) == 6: put(n + '_Fine', [p for c, d in a[0] for p in hexbolt(c, d, a[1], a[2])], o.data.materials[0], n); continue
    if kind == 'studs': a = a[:4]; CALLS[n] = (f, a, {'s': .1}); again(n, n=24); continue
    if kind == 'lathe':
        s = k.get('n') or (a[3] if len(a) > 3 else 48); CALLS[n] = (f, a[:3], {'axis': a[4] if len(a) > 4 else k.get('axis', 'x'), 'caps': a[5] if len(a) > 5 else k.get('caps', True)}); q = again(n, n=min(max(24, 2 * s), 40))
        if max(o.dimensions) > .03: edges(q, .0015, 1)
        continue
    if kind == 'wires':
        s = k.get('n') or (a[4] if len(a) > 4 else 4); CALLS[n] = (f, a[:3], {'s': .1}); again(n, n={3: 4, 4: 8}.get(s, 12)); continue      # the many bars of grids and cages stay thin
    q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q, n)
    if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .02 else 1; continue
    b = [m for m in q.modifiers if m.type == 'BEVEL']
    if b: b[0].segments = 3
    elif thin > .002: edges(q, min(.002, thin * .3), 2)
    smooth(q, 35)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o]; print('TRAILER new', sum(map(count, NEW)), 'in place of', sum(count(o) for o in PARTS.values() if 'coarse' in o), sorted(((count(o), o.name) for o in NEW), reverse=True)[:16])
exec(compile(open(os.path.join(HERE, 'miv_details.py'), encoding='utf8').read(), 'miv_details.py', 'exec'), dict(globals()))
