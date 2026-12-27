"""Cable winch Rotzler 7000H/2-58 beside the frame, right side, ahead of the first rear axle: refs/ulrich10 (006, 044 rating plate), refs/mns 5338 to 5341 (10 t) and 2327 (7 t).
The cable has two ends: front right below the bumper (2314) and rear right beside the bracket of the stop (2344, 5310), each through a pair of rollers. Run by build_kat1.py with its variables.
Hook_... and Cable_... are the parts players carry: models of their own, built beside the truck."""
WY, WZ, X0, X1 = pick(-1.24, -.93, -2.35), 1.0, .47, .80      # centre of the drum; inner and outer mounting plate


def arc(r, a, b, n): return [(WY + r * math.cos(math.radians(a + (b - a) * i / n)), WZ + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


turns = [(.165 + .006 * (i % 2), -.115 + i * .0072) for i in range(33)]      # the rope on the drum
lathe('Winch_Drum', [(.03, -.135), (.225, -.135), (.225, -.122), *turns, (.225, .122), (.225, .135), (.03, .135)], (.635, WY, WZ), DARK, 40)
for n, x in (('Inner', X0), ('Outer', X1 - .02)): prism('Winch_Plate_' + n, [(WY + y, WZ + z) for y, z in ((-.35, -.10), (-.14, -.10), (-.08, -.165), (.08, -.165), (.14, -.10), (.35, -.10), (.35, .09), (.18, .125), (-.18, .125), (-.35, .09))], 'x', x, x + .02, DARK, .003)
prism('Winch_Cover', arc(.252, 28, 152, 14) + arc(.240, 152, 28, 14), 'x', .505, .765, DARK)
boxes('Winch_Arms', [((X0 - .03, X1 - .01), (WY + s * .335 - .02, WY + s * .335 + .02), (WZ - .09, WZ + .08)) for s in (-1, 1)], DARK, 1)
studs('Winch_Bolts', [((X1, WY + .062 * math.cos(a), WZ + .062 * math.sin(a)), (1, 0, 0)) for a in (i * math.pi / 4 for i in range(8))] + [((X1, WY + s * .315, WZ + z), (1, 0, 0)) for s in (-1, 1) for z in (-.065, -.005, .055)], .013, .010)
wires('Winch_Lever', [[(X1 + .022, WY - .16, WZ - .075), (X1 + .022, WY + .33, WZ + .12)]], .010, s=.3, n=6); box('Winch_Rating_Plate', (X1, X1 + .002), (WY + .17, WY + .27), (WZ - .045, WZ + .025), WHITE, 0).__setitem__('size', .15)
# rollers at both ends, rope from the drum along the frame to them, eyes of the rope
FX, FY, FZ = .55, F0 - .175, .885; END_X, END_Y, END_Z = pick(.56, .56, .53), YR - .10, 1.17; HALF = pick(.09, .09, .065); ROPE = .007
for n, x, y, z, d, w in (('Front', FX, FY, FZ, 1, .10), ('Rear', END_X, END_Y, END_Z, -1, HALF)):
    for e, h in (('Low', -.036), ('High', .038)): lathe(f'Winch_Roller_{n}_{e}', [(.028, -w), (.028, w)], (x, y, z + h), DARK, 16)
    boxes('Winch_Fairlead_' + n, [((x + s * w - .006, x + s * w + .006), (y - .05, y + .05), (z - .075, z + .078)) for s in (-1, 1)], DARK, .5)
    lathe('Winch_Ferrule_' + n, [(.004, -.045), (.013, -.045), (.016, .03), (.010, .045)], (x, y + d * .075, z - .002), DARK, 12, 'y').__setitem__('size', .3)
    loop = [(0, .045), (.022, .075), (.028, .105), (.018, .132), (0, .140), (-.018, .132), (-.028, .105), (-.022, .075), (0, .045)]; wires('Winch_Eye_' + n, [[(x + a, y + d * (.075 + b * .75), z - .002 - max(b - .045, 0) * .75) for a, b in loop]], .009, s=.3, n=6)
    point('P_winch_' + n.lower(), (x, y + d * .10, z))
wires('Winch_Rope', [[(.60, WY + .02, WZ - .168), (.484, WY + .45, .915), (.484, 3.0, .905), (FX, FY, FZ)], [(.62, WY - .02, WZ - .168), (.484, WY - .45, .930), (.484, RA - .55, .945), (END_X, END_Y + .06, END_Z - .02), (END_X, END_Y, END_Z)]], ROPE, s=.5, n=6)
# ---- the hook on the pulled out rope, and one metre of rope. Origin of the hook: end of the rope; both point forwards
HP = Vector((3, 0, 1)); hv = lambda *p: tuple(HP + Vector(p)); point('P_hook', HP); point('P_cable', (3.5, 0, 1))
lathe('Hook_Ferrule', [(.004, -.05), (.014, -.05), (.018, .035), (.010, .05)], tuple(HP), DARK, 14, 'y'); wires('Hook_Eye', [[hv(0, .045 + b, a) for a, b in ((0, 0), (.024, .03), (.030, .062), (.020, .092), (0, .102), (-.020, .092), (-.030, .062), (-.024, .03), (0, 0))]], .010, s=.4, n=8)
wires('Hook_Shackle', [bend([hv(.030, .215, 0), hv(.030, .125, 0), hv(-.030, .125, 0), hv(-.030, .215, 0)], .03), [hv(-.052, .205, 0), hv(.052, .205, 0)]], .012, s=.4, n=8)
tube('Hook_Bow', [hv(0, .195 + .028 * math.cos(math.radians(a)), .028 * math.sin(math.radians(a))) for a in range(0, 360, 30)], .013, DARK, True, 1); tube('Hook_Body', [hv(0, .225, 0), hv(0, .262, 0), hv(0, .285, -.015)] + [hv(0, .325 + .050 * math.cos(math.radians(a)), -.040 + .055 * math.sin(math.radians(a))) for a in (125, 90, 50, 10, -30, -70, -110, -150, -185)], .017, DARK, res=2); wires('Hook_Latch', [[hv(0, .282, -.012), hv(0, .277, -.045)]], .006, s=.4, n=6)
lathe('Cable_Rope', [(ROPE, 0), (ROPE, 1)], (3.5, 0, 1), DARK, 8, 'y')
for o in col.objects:
    if o.name.startswith(('Hook_', 'Cable_')): o['size'] = 2
