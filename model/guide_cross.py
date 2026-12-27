"""Guide cross for convoys without lights (Leitkreuz), the same part on trucks and trailer. Run by build_kat1.py with its variables.
Measured on the MiV 85 (refs/mns, _DSC0880) against the number plate, 110 mm high: plate 270 mm wide with a straight top, bars 52 mm wide and 240 mm long, clamp with four arms in front. The truck has the same (refs/ulrich7 110)."""


def guide_cross(x, y, z):
    """x, z: middle of the cross; y: rear face of the vehicle that carries it, the part points to the rear"""
    prism('Convoy_Plate', [(x - .135, z + .130), (x - .135, z)] + [(x - .135 * math.cos(a), z - .130 * math.sin(a)) for a in (math.pi * k / 14 for k in range(1, 14))] + [(x + .135, z), (x + .135, z + .130)], 'y', y - .010, y, GREEN, .002)
    f, g = y - .014, y - .010; b = .026
    boxes('Convoy_Cross', [((x - b, x + b), (f, g), (z - .118, z + .116)), ((x - .120, x - b), (f, g), (z - b, z + b)), ((x + b, x + .120), (f, g), (z - b, z + b))], WHITE, .4)
    k = lathe('Convoy_Knob', [(.004, -.026), (.016, -.025), (.024, -.016), (.025, 0)], (x, f, z), GREEN, 16, 'y'); k['size'] = .1
    for i, (s, u) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        e = (x + s * .062, f - .008, z + u * .066); tube(f'Convoy_Clamp_{i}', [(x, f - .018, z), (x + s * .045, f - .014, z + u * .048), e], .0055, GREEN, res=1)['size'] = .1
        lathe(f'Convoy_Clamp_End_{i}', [(.003, -.012), (.010, -.011), (.010, .008)], e, GREEN, 10, 'y')['size'] = .1
