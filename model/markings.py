"""Number plates and tactical signs: flat faces with their own materials, which the vehicle's marking component exchanges. Places after refs/mns, 8303 to 8315, 8389, 8399 and 8405.
Run by build_kat1.py with its variables. Names start with Mark_: the export keeps their picture coordinates and leaves them out of the thinning."""


def mark(name, c, right, up, w, h, m, uv=(0, 0, 1, 1), lift=.002):
    """picture of w x h metres around c, seen from the side the picture faces"""
    r, u = Vector(right).normalized(), Vector(up).normalized(); c = Vector(c) + r.cross(u) * lift; me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c + r * a * w / 2 + u * b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); me.materials.append(m); q = me.uv_layers.new(name='dial').data
    for l, (a, b) in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): q[l.index].uv = (uv[0] + a * uv[2], uv[1] + b * uv[3])
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = .6; return o


slot = lambda n: bpy.data.materials.get(n) or mat(n, (.6, .6, .55)); PLATE = slot('Number_Plate')
# picture of the plates (make_sign_textures.py): the long one above, the square one below left
FRONT, REAR = (0, 1 - .11 / .54, 1, .11 / .54), (0, .10, .28 / .54, .18 / .27); REAR = (0, 1 - (.12 + .18) / .54, .28 / .54, .18 / .54)
R, U = Vector((-1, 0, 0)), Vector((0, 0, 1)); c = Vector((0, F0 + .006, 1.22)); mark('Mark_Plate_Front', c, R, U, .54, .11, PLATE, FRONT, .001)
for i, x in enumerate((.385, .485, .580, .725, .820, .918)): mark(f'Mark_Front_{i + 1}', c + R * (x - .5) * .54, R, U, .052, .084, slot(f'Plate_Digit{i + 1}'), lift=.002)
R = Vector((1, 0, 0)); c = Vector((-.98, PY, .825)); mark('Mark_Plate_Rear', c, R, U, .28, .18, PLATE, REAR, .001)
for i, (x, y) in enumerate(((.65, .28), (.87, .28), (.29, .72), (.49, .72), (.69, .72), (.89, .72))): mark(f'Mark_Rear_{i + 1}', c + R * (x - .5) * .28 + U * (.5 - y) * .18, R, U, .047, .076, slot(f'Plate_Digit{i + 1}'), lift=.002)


def sign(tag, c, right, up, k=1.):
    """echelon above, symbol in its frame, two characters left and three right of it"""
    r, u = Vector(right).normalized(), Vector(up).normalized()
    for n, x, y, w, h in [('Symbol', 0, 0, .200, .150), ('Echelon', 0, .080, .100, .030)] + [(f'Left{i + 1}', -.156 + .042 * i, -.033, .040, .064) for i in range(2)] + [(f'Right{i + 1}', .114 + .042 * i, -.033, .040, .064) for i in range(3)]:
        mark(f'Mark_{tag}_{n}', Vector(c) + r * x * k + u * y * k, r, u, w * k, h * k, slot('Sign_' + n), lift=.0025)


CLASS = pick(15, 20, 25); k = pick(.25, .19, .18); LC = slot(f'Load_Class_{CLASS}')      # load class of bridges: ring on the front, left as seen from ahead (8303, 2307, 2681), and on the cab above both wheel arches (8327, 2320, 5363)
s = (.026 - .012) / (1.855 - 1.375); FRONT_AT = lambda z: CF + .012 + s * (z - 1.375); x, z = pick(.70, .90, .87), 1.62; mark('Mark_Class_Front', (x, FRONT_AT(z), z), (-1, 0, 0), (0, s, 1), k, k, LC, lift=.0025); k = pick(.235, .19, .235)
for e, n in ((1, 'R'), (-1, 'L')): mark('Mark_Class_' + n, (e * 1.245, 2.373, 1.755), (0, e, 0), (0, 0, 1), k, k, LC, lift=.002)
sign('Front', (-.62, CF + .012 + s * (1.72 - 1.375), 1.72), (-1, 0, 0), (0, s, 1)); sign('Rear', (.72, BR - .017, 1.775), (1, 0, 0), (0, 0, 1), .7)   # above the hooks
