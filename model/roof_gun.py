"""MG3 on its ring over the hatch, the lid of the hatch as a part of its own, and the platform the gunner stands on.
Run by build_kat1.py with its variables. The gun is the one of Andx' Fennek with pistol grip and stock; ring, post and opened lid follow refs/ring (Bundeswehr pictures of KAT1 and MULTI, kit of the mount), the box for the belt is an estimate.
Names: Mount_ = ring (Mount_Base_ stays, Mount_Ring_ turns, Mount_Jaw_ swings and Mount_Pitch_ goes up and down with the gun: both belong to its model), MG3_ = gun, Hatch_ = closed lid."""
GUNB = mat('Gun_Black', (.021, .0215, .023), .5); GUNS = mat('Gun_Steel', (.16, .16, .155), .35); BRASS = mat('Gun_Brass', (.42, .26, .09), .35); COPPER = mat('Gun_Copper', (.36, .15, .07), .35)
RZ = 2.975; JAW = Vector((0, RY + .50, 3.248)); GY, GZ = JAW.y - .148, 3.30      # ring, pivot of the gun, weapon mount and bore


def mg3(tx, y0, Z0):
    """after model/fennek_guns.py of the Fennek; bore axis = +Y, belt from the left"""
    GB, GS, GP, CB, CC = GUNB, GUNS, BLACK, BRASS, COPPER; make, turn, sweep = globals()['mesh'], globals()['lathe'], globals()['tube']

    def mesh(name, v, f, m, bevel=0): return make(name, v, f, m, bevel)
    def move(o, c, rot):
        if rot: o.data.transform(Matrix.Translation(c) @ Matrix.LocRotScale(None, __import__('mathutils').Euler(rot), None) @ Matrix.Translation(-Vector(c)))
        return o
    def box(name, c, s, m=GREEN, bevel=.003, rot=None): return move(globals()['box'](name, *((c[i] - s[i] / 2, c[i] + s[i] / 2) for i in range(3)), m, bevel), c, rot)
    def prof(name, x0, x1, pts, m, bevel=.003): return prism(name, pts, 'x', x0, x1, m, bevel)
    def lathe(name, pr, axis, c, m, n=24, rot=None, caps=True): return move(turn(name, pr, c, m, n, axis, caps), c, rot)
    def cyl(name, r, h, axis, c, m, n=16): return lathe(name, [(r, -h / 2), (r, h / 2)], axis, c, m, n)
    def fillet(pts, rad): return bend(pts, rad)
    def tube(name, pts, r, m, n=8): return sweep(name, pts, r, m, res=1)
    def sect(name,y_0,y_1,pts,m,bevel=.0015):
        """(x,z) outline between two y"""
        k=len(pts); return mesh(name,[(x,y,z) for y in(y_0,y_1) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
    def rbox(w,h,r,n=3,cx=0,cz=0):
        """outline of a rounded rectangle"""
        return [(cx+sx_*(w/2-r)+r*math.cos(a),cz+sz_*(h/2-r)+r*math.sin(a)) for sx_,sz_,q in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in((q+i/n)*math.pi/2 for i in range(n+1))]
    def perf(name,surf,nu,nv,du,dv,hole,m,depth=.003,stagger=False,skip=()):
        """sheet with real holes: surf(u,v,d) gives the point at depth d; hole=(half length u, half length v, corner radius); without a radius the ends are round"""
        v=[];f=[]; sq=[(1,0),(1,.5),(1,1),(.5,1),(0,1),(-.5,1),(-1,1),(-1,.5),(-1,0),(-1,-.5),(-1,-1),(-.5,-1),(0,-1),(.5,-1),(1,-1),(1,-.5)]; hu,hv=hole[:2]; r=hole[2] if len(hole)>2 else min(hu,hv)
        for j in range(nv):
            for i in range(nu):
                cu=(i+.5+(.5 if stagger and j%2 else 0))*du; cv=(j+.5)*dv; k=len(v); full=(i,j) in skip
                for a,b in sq: v.append(surf(cu+a*du/2,cv+b*dv/2,0))
                if full: f.append(tuple(range(k,k+16))); continue
                H=[]
                for q in range(16):
                    c,s=math.cos(q*math.pi/8),math.sin(q*math.pi/8); H.append((cu+c*r+(hu-r)*(0 if abs(c)<1e-6 else math.copysign(1,c)),cv+s*r+(hv-r)*(0 if abs(s)<1e-6 else math.copysign(1,s))))
                for d in(0,depth): v+=[surf(a,b,d) for a,b in H]
                for q in range(16): p=(q+1)%16; f+=[(k+q,k+p,k+16+p,k+16+q),(k+16+q,k+16+p,k+32+p,k+32+q)]
        o=mesh(name,v,f,m); return o
    def outward(o,axis):
        """recalculated normals of an open sheet may point inwards: turn them away from the axis"""
        s=sum((p.center-axis(p.center)).dot(p.normal)*p.area for p in o.data.polygons)
        if s<0: o.data.flip_normals()
        for p in o.data.polygons: p.use_smooth=True
        o.data.set_sharp_from_angle(angle=math.radians(35)); return o
    def round_belt(p,pts,cal,n0=0):
        """linked cartridges lying across the belt; pts = (x,z) of every round, y = rear end of the cases"""
        y,L_,R,B_=cal; nk=R*.62
        for i,(x,z) in enumerate(pts):
            lathe('%s_Round_%d'%(p,i+n0),[(0,0),(R*.86,0),(R,.0015),(R*.97,L_*.76),(nk,L_*.86),(nk,L_)],'y',(x,y,z),CB,10); lathe('%s_Tip_%d'%(p,i+n0),[(nk*.94,L_),(nk*.9,L_+(B_-L_)*.35),(nk*.5,L_+(B_-L_)*.8),(0,B_)],'y',(x,y,z),CC,8)
            for q,(a,b) in enumerate(((.22,.40),(.52,.66))): lathe('%s_Link_%d_%d'%(p,i+n0,q),[(R*1.0,L_*a),(R*1.13,L_*a),(R*1.13,L_*b),(R*1.0,L_*b)],'y',(x,y,z),GB,8,caps=False)
    def rivets(p,X_,pts,r=.0042,m=None):
        for i,(y,z) in enumerate(pts):
            for s in(-1,1): lathe('%s_Rivet_%d_%d'%(p,i,s+1),[(r,0),(r*.8,r*.35),(0,r*.5)],'x',(tx+s*X_,y,z),m or GB,8,rot=(0,0,math.pi if s<0 else 0))
    P='MG3_'; Y=y0; Z=Z0; n=lambda s:P+s
    sect(n('Receiver'),Y-.235,Y+.150,[(tx-.027,Z-.052),(tx+.027,Z-.052),(tx+.031,Z-.046),(tx+.031,Z-.018),(tx+.027,Z-.012),(tx+.027,Z+.006),(tx+.031,Z+.012),(tx+.031,Z+.026),(tx-.031,Z+.026),(tx-.031,Z+.012),(tx-.027,Z+.006),(tx-.027,Z-.012),(tx-.031,Z-.018),(tx-.031,Z-.046)],GB,.0018)
    # cover: narrow at the latch, wide over the feed
    prof(n('Cover'),tx-.024,tx+.024,[(Y-.205,Z+.026),(Y+.146,Z+.026),(Y+.146,Z+.048),(Y+.120,Z+.057),(Y-.050,Z+.061),(Y-.190,Z+.052),(Y-.205,Z+.044)],GB,.004); prof(n('Cover_Feed'),tx-.041,tx+.036,[(Y-.005,Z+.024),(Y+.142,Z+.024),(Y+.142,Z+.043),(Y+.120,Z+.051),(Y+.020,Z+.051),(Y-.005,Z+.043)],GB,.003)
    prof(n('Cover_Rib'),tx-.006,tx+.006,[(Y-.180,Z+.050),(Y+.110,Z+.056),(Y+.100,Z+.064),(Y-.050,Z+.067),(Y-.170,Z+.058)],GB,.0015); box(n('Cover_Latch'),(tx,Y-.206,Z+.036),(.052,.016,.020),GB,.003); cyl(n('Cover_Hinge'),.0075,.074,'x',(tx,Y+.152,Z+.036),GB,14); cyl(n('Cover_Hinge_End'),.0045,.082,'x',(tx,Y+.152,Z+.036),GS,10)
    # buffer housing instead of the stock, trigger unit below
    lathe(n('Buffer'),[(0,-.075),(.019,-.075),(.024,-.070),(.024,-.048),(.0275,-.044),(.0275,0),(0,0)],'y',(tx,Y-.235,Z-.012),GB,22); box(n('Buffer_Catch'),(tx,Y-.258,Z-.044),(.020,.030,.010),GS,.002)
    prof(n('Trigger_Box'),tx-.016,tx+.016,[(Y-.205,Z-.052),(Y-.070,Z-.052),(Y-.078,Z-.074),(Y-.150,Z-.080),(Y-.205,Z-.068)],GB,.003)
    # feed on the left, ejection below, charging slide on the right
    prof(n('Feed_Tray'),tx-.074,tx-.029,[(Y+.010,Z+.006),(Y+.125,Z+.006),(Y+.125,Z+.011),(Y+.010,Z+.011)],GB,.001); box(n('Feed_Mouth'),(tx-.0316,Y+.068,Z+.018),(.0015,.110,.014),GP,0)
    for s in(-1,1): box(n('Feed_Side_%d'%(s+1)),(tx-.052,Y+.0675+s*.058,Z+.016),(.044,.003,.020),GB,.0008)
    box(n('Slide_Slot'),(tx+.0274,Y-.045,Z-.003),(.0012,.230,.011),GP,0); prof(n('Slide'),tx+.028,tx+.036,[(Y+.020,Z-.012),(Y+.110,Z-.012),(Y+.110,Z+.006),(Y+.020,Z+.006)],GB,.0015); tube(n('Charger'),fillet([(tx+.034,Y+.034,Z-.003),(tx+.066,Y+.034,Z-.003),(tx+.082,Y+.046,Z-.003)],.010),.0062,GB,10); lathe(n('Charger_Knob'),[(0,-.014),(.0085,-.012),(.0100,0),(.0085,.012),(0,.014)],'y',(tx+.083,Y+.052,Z-.003),GP,12)
    rivets(P+'A',.0312,[(Y-.215+.052*i,Z-.033) for i in range(7)]+[(Y-.215,Z+.019),(Y-.12,Z+.019)],.0034)
    # jacket: folded sheet, long holes on the left and on top, open on the right for the barrel change
    ya,L_=Y+.152,.496; w,h=.0250,.0270; c_=.0065; nv=8; dv=L_/nv
    def side(sx_): return lambda u,v,d:(tx+sx_*(w-d),ya+v,Z-(h-c_)+u)
    def topb(sz_): return lambda u,v,d:(tx-(w-c_)+u,ya+v,Z+sz_*(h-d))
    A=lambda c:Vector((tx,c.y,Z)); fu=2*(h-c_); ft=2*(w-c_)
    outward(perf(n('Jacket_L'),side(-1),1,nv,fu,dv,(.0085,.0225),GB,.0025),A); outward(perf(n('Jacket_T'),topb(1),1,nv,ft,dv,(.0075,.0225),GB,.0025,skip=((0,7),)),A); outward(perf(n('Jacket_B'),topb(-1),1,nv,ft,dv,(.0070,.0200),GB,.0025,skip=((0,0),(0,6))),A)
    outward(perf(n('Jacket_R'),side(1),1,nv,fu,dv,(.0125,dv*.499),GB,.0025,skip=((0,0),(0,7))),A)
    v=[];f=[]
    for sx_,sz_ in((1,1),(-1,1),(-1,-1),(1,-1)):                     # rounded edges
        k=len(v); q=[(tx+sx_*(w-c_+c_*math.cos(a)),Z+sz_*(h-c_+c_*math.sin(a))) for a in(i*math.pi/8 for i in range(5))]; v+=[(x,y,z) for y in(ya,ya+L_) for x,z in q]; f+=[(k+i,k+i+1,k+i+6,k+i+5) for i in range(4)]
    outward(mesh(n('Jacket_Edge'),v,f,GB),A)
    sect(n('Jacket_Front'),ya+L_-.004,ya+L_+.016,[(tx+x,Z+z) for x,z in rbox(.054,.058,.010)],GB,.0015); sect(n('Jacket_Rear'),ya-.004,ya+.014,[(tx+x,Z+z) for x,z in rbox(.056,.060,.009)],GB,.0015)
    box(n('Bipod_Lug'),(tx,ya+L_-.045,Z-.032),(.030,.034,.014),GB,.002); cyl(n('Bipod_Pin'),.0055,.040,'x',(tx,ya+L_-.045,Z-.034),GS,10)
    # sights in use, after the Bundeswehr's close-ups (refs/SOURCES.md): radius .430, line .088 above the bore, notch and bead a little wider than the real ones to be seen on a screen
    YR = Y + .169; YF = YR + .430; ZS = .088
    prof(n('Rear_Ramp'), tx - .0125, tx + .0125, [(YR + .008, Z + .025), (YR + .135, Z + .025), (YR + .135, Z + .035), (YR + .095, Z + .040), (YR + .008, Z + .045)], GB, .0012)
    prof(n('Rear_Leaf'), tx - .0085, tx + .0085, [(YR + .002, Z + .0500), (YR + .098, Z + .0415), (YR + .098, Z + .0455), (YR + .002, Z + .0545)], GB, .0006); cyl(n('Rear_Hinge'), .0045, .030, 'x', (tx, YR + .096, Z + .042), GS, 12)
    cyl(n('Rear_Knobs'), .0062, .038, 'x', (tx, YR + .012, Z + .051), GS, 16)
    h = [(.0050, .050), (.0050, .066), (.0062, .073), (.0105, .080), (.0110, ZS), (.0027, ZS)]; sect(n('Rear_Notch'), YR - .0025, YR + .0025, [(tx + x, Z + z) for x, z in h + [(0, ZS - .0048)] + [(-x, z) for x, z in h[::-1]]], GB, 0)
    # anti-aircraft sight folded down under its plate
    k = [(.105, .010), (.135, .012), (.158, .028), (.190, .030), (.213, .015), (.224, .013)]; o = [(tx + w_, YR + y) for y, w_ in k] + [(tx - w_, YR + y) for y, w_ in k[::-1]]; c = len(o)
    mesh(n('AA_Sight'), [(x, y, Z + z) for z in (.0415, .0455) for x, y in o], [tuple(range(c))[::-1], tuple(range(c, 2 * c))] + [(i, (i + 1) % c, (i + 1) % c + c, i + c) for i in range(c)], GB, bevel=.001)
    # front: folding stem without ears, bead shaped like a roof
    prof(n('Front_Base'), tx - .011, tx + .011, [(YF - .022, Z + .026), (YF + .062, Z + .026), (YF + .062, Z + .031), (YF + .012, Z + .036), (YF - .010, Z + .036)], GB, .0015)
    prof(n('Front_Stem'), tx - .0050, tx + .0050, [(YF - .007, Z + .034), (YF + .007, Z + .034), (YF + .005, Z + .074), (YF - .005, Z + .074)], GB, .0008); box(n('Front_Head'), (tx, YF, Z + .0755), (.0130, .0125, .006), GB, .0008)
    sect(n('Front_Bead'), YF - .0055, YF + .0055, [(tx + x, Z + z) for x, z in ((-.0045, .078), (.0045, .078), (.0010, ZS), (-.0010, ZS))], GB, 0)
    # barrel and recoil booster with its slots
    lathe(n('Barrel'),[(0,0),(.0150,0),(.0150,.10),(.0125,.16),(.0115,.50),(0,.50)],'y',(tx,ya+.01,Z),GS,18)
    lathe(n('Booster'),[(.0,-.004),(.0215,-.004),(.0215,.020),(.0180,.026),(.0180,.034),(.0225,.060),(.0265,.116),(.0265,.124),(.0225,.124),(.0100,.082),(.0045,.082),(.0045,.06),(0,.06)],'y',(tx,ya+L_+.014,Z),GB,24)
    for i in range(6): a=math.pi*i/3+.52; box(n('Booster_Slot_%d'%i),(tx+.0205*math.cos(a),ya+L_+.056,Z+.0205*math.sin(a)),(.0035,.022,.0065),GP,.001,rot=(0,-a,0))
    # cradle with spring buffer
    box(n('Cradle'),(tx,Y+.03,Z-.068),(.076,.34,.012),GREEN,.003)
    for s in(-1,1): prof(n('Cradle_Rail_%d'%(s+1)),*sorted((tx+s*.0365,tx+s*.0425)),[(Y-.130,Z-.074),(Y+.200,Z-.074),(Y+.200,Z-.058),(Y+.165,Z-.040),(Y+.130,Z-.040),(Y+.105,Z-.056),(Y-.095,Z-.056),(Y-.130,Z-.062)],GREEN,.0015); cyl(n('Cradle_Pin_%d'%(s+1)),.0075,.012,'x',(tx+s*.044,Y+.148,Z-.052),GS,12)
    lathe(n('Damper'),[(0,0),(.012,0),(.012,.13),(.007,.134),(.007,.19),(0,.19)],'y',(tx,Y+.02,Z-.083),GB,14); lathe(n('Damper_Spring'),[q for i in range(7) for q in((.0074,.136+.0078*i),(.0106,.1385+.0078*i),(.0106,.1405+.0078*i))]+[(.0074,.19)],'y',(tx,Y+.02,Z-.083),GS,12,caps=False)
    round_belt('MG3', [(tx - .040 - .0142 * i, Z + .0195 - .0013 * i * i * .55) for i in range(11)] + [(tx - x, Z - z) for x, z in ((.1905, .067), (.1940, .082), (.1950, .097), (.1950, .112))]      # down into the box
               + [(tx - .137 - .0142 * i, Z - .126) for i in range(9)], (Y + .026, .051, .0060, .071))                                                                    # folded belt lying in it
    # pistol grip and stock, which the Fennek's station does without
    prof(n('Grip'), tx - .014, tx + .014, [(Y - .128, Z - .076), (Y - .172, Z - .078), (Y - .212, Z - .172), (Y - .205, Z - .182), (Y - .172, Z - .182), (Y - .164, Z - .172)], GP, .006)
    prof(n('Trigger'), tx - .004, tx + .004, [(Y - .098, Z - .076), (Y - .106, Z - .076), (Y - .116, Z - .112), (Y - .108, Z - .110)], GS, .001)
    tube(n('Guard'), fillet([(tx, Y - .075, Z - .074), (tx, Y - .078, Z - .122), (tx, Y - .172, Z - .126)], .02), .0035, GB)
    prof(n('Stock'), tx - .019, tx + .019, [(Y - .290, Z + .014), (Y - .330, Z + .008), (Y - .400, Z + .022), (Y - .435, Z + .024), (Y - .440, Z - .100), (Y - .418, Z - .108), (Y - .360, Z - .052), (Y - .290, Z - .040)], GP, .008)


mg3(0, GY, GZ)
for o in col.objects:
    if o.name.startswith('MG3_') and 'size' not in o:
        q = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == 'MESH' else []; d = max((a - b).length for a in q for b in q) if q else .1; o['size'] = .05 if re.search('Rivet|Link|Tip|Round|Pin|Slot', o.name) else 2 if d > .3 else .3 if d > .09 else .05
# ---- what stays: ring plate on the studs of the square frame, platform, opened lid lying on the bar behind the hatch
lathe('Mount_Base_Plate', [(.415, 0), (.495, 0), (.495, .012), (.415, .012), (.415, 0)], (0, RY, RZ - .008), GREEN, 48, 'z', False)
boxes('Mount_Base_Clamps', [((x * .47 - .03, x * .47 + .03), (RY + y * .47 - .03, RY + y * .47 + .03), (RZ - .010, RZ + .008)) for x, y in ((-1, -.4), (-1, .4), (1, -.4), (1, .4), (-.4, 1), (.4, 1), (-.4, -1), (.4, -1))], GREEN, .2)
LX, LZ = -.87, 2.772      # the lid swivels flat under the frame and lies on the left of the roof
lathe('Mount_Base_Lid', [(.435, .052), (.445, .060), (.445, .100), (.435, .110), (.10, .114)], (LX, RY, LZ), GREEN, 40, 'z'); lathe('Mount_Base_Lid_Pad', [(.355, -.0), (.372, .004), (.372, .056), (.02, .056), (.02, 0)], (LX, RY, LZ), PAD, 32, 'z', False)
box('Mount_Base_Pivot', (-.52, -.42), (RY + .37, RY + .46), (2.79, 2.875), GREEN, .008); lathe('Mount_Base_Pivot_Pin', [(.018, 0), (.018, .012), (.012, .016)], (-.47, RY + .415, 2.875), DARK, 12, 'z')
STAND = 1.925; lathe('Mount_Base_Stand', [(.362, -.018), (.37, -.014), (.37, 0), (0, 0)], (0, RY - .03, STAND), DARK, 28, 'z'); wires('Mount_Base_Stand_Legs', [[(a * .20, RY + b * .24, STAND - .01), (a * .20, RY + b * .27, z)] for a, b, z in ((-1, 1, FLOOR), (1, 1, FLOOR), (-1, -1, STEP), (1, -1, STEP))], .014, s=.5, n=8)
# ---- what turns: ring with rollers, arm to the pivot, brake, back rest
RT = RZ + .055; polar = lambda deg, rad=.449: Vector((rad * math.sin(math.radians(deg)), RY + rad * math.cos(math.radians(deg)), RT))      # 0 = at the gun, negative = left of it
lathe('Mount_Ring_Race', [(.42, .006), (.47, .006), (.478, .014), (.478, .047), (.47, .055), (.42, .055), (.42, .006)], (0, RY, RZ), GREEN, 48, 'z', False)
studs('Mount_Ring_Bolts', [((.487 * math.cos(a), RY + .487 * math.sin(a), RZ + .003), (0, 0, 1)) for a in (math.pi * (k + .5) / 6 for k in range(12))], .010, .010)
box('Mount_Ring_Foot', (-.075, .075), (RY + .385, RY + .530), (RT - .004, RT + .014), GREEN, .004); studs('Mount_Ring_Foot_Bolts', [((x, RY + y, RT + .013), (0, 0, 1)) for x in (-.055, .055) for y in (.405, .50)], .009, .008)
lathe('Mount_Ring_Socket', [(.040, 0), (.034, .012), (.027, .020), (.027, .085), (.031, .088), (.031, .098), (.02, .098)], (0, JAW.y, RT + .012), DARK, 20, 'z')
# holder with its lever right of the gun; roller, brake with ball knob and clamp on the left. They sit further from the gun than on the pictures, to leave room for the box
c = polar(24); boxes('Mount_Ring_Holder', [((c.x - .035, c.x + .035), (c.y - .035, c.y + .035), (RT - .002, RT + .012))] + [((c.x + s * .032 - .003, c.x + s * .032 + .003), (c.y - .03, c.y + .03), (RT + .010, RT + .085)) for s in (-1, 1)] + [((c.x - .032, c.x + .032), (c.y + .024, c.y + .030), (RT + .010, RT + .060))], GREEN, .3)
tube('Mount_Ring_Holder_Lever', [(c.x + .045, c.y, RT + .012), (c.x + .045, c.y - .045, RT + .055)], .008, GREEN, res=1)
c = polar(-62); box('Mount_Ring_Roller_Foot', (c.x - .04, c.x + .04), (c.y - .035, c.y + .035), (RT - .002, RT + .012), GREEN, .003); lathe('Mount_Ring_Roller', [(0, -.055), (.044, -.055), (.044, -.046), (.017, -.038), (.017, .038), (.044, .046), (.044, .055), (0, .055)], (c.x + .02, c.y, RT + .056), GREEN, 20, 'x')
c = polar(-92); box('Mount_Ring_Brake', (c.x - .045, c.x + .045), (c.y - .06, c.y + .06), (RT - .002, RT + .024), GREEN, .006); tube('Mount_Ring_Brake_Lever', bend([(c.x + .055, c.y - .02, RT + .010), (c.x + .062, c.y + .02, RT + .040), (c.x + .062, c.y + .03, RT + .095)], .02), .007, GREEN, res=1); lathe('Mount_Ring_Brake_Knob', [(.006, -.016), (.014, -.010), (.017, 0), (.014, .010), (.006, .016)], (c.x + .062, c.y + .032, RT + .108), DARK, 12, 'z')
c = polar(-122); box('Mount_Ring_Clamp', (c.x - .045, c.x + .055), (c.y - .035, c.y + .035), (RT - .002, RT + .016), GREEN, .004); lathe('Mount_Ring_Clamp_Knob', [(.006, 0), (.006, .025), (.022, .027), (.022, .033)], (c.x + .055, c.y, RT - .012), DARK, 14, 'x')
# rail below the ring, back rest behind the gunner
tube('Mount_Ring_Rail', [(.398 * math.cos(a), RY + .398 * math.sin(a), RZ - .035) for a in (math.radians(-28 + 4 * k) for k in range(60))], .010, GREEN, res=1)
arc = [(q * math.cos(a), RY + q * math.sin(a)) for q, a in ((.392 - .03 * max(0, abs(k - 14) - 11) / 3, math.radians(-150 + k * 120 / 28)) for k in range(29))]; m = len(arc); v = [(x, y, z) for z in (RZ - .085, RZ - .005) for x, y in arc] + [(x * .99, RY + (y - RY) * .99, z) for z in (RZ - .085, RZ - .005) for x, y in arc]
mesh('Mount_Ring_Backrest', v, [(i, i + 1, i + 1 + m, i + m) for i in range(m - 1)] + [(i + 2 * m, i + 3 * m, i + 1 + 3 * m, i + 1 + 2 * m) for i in range(m - 1)] + [(i + m, i + 1 + m, i + 1 + 3 * m, i + 3 * m) for i in range(m - 1)] + [(i, i + 2 * m, i + 1 + 2 * m, i + 1) for i in range(m - 1)], GREEN)
# ---- post with fork, box for the belt: high at the feed, clear of the ring up to 45 degrees
lathe('Mount_Jaw_Post', [(.019, 0), (.019, .018), (.026, .024), (.026, .092), (.036, .098), (.036, .110)], (0, JAW.y, RT + .092), GREEN, 18, 'z')
boxes('Mount_Jaw_Fork', [((s * .050 - .005, s * .050 + .005), (JAW.y - .028, JAW.y + .028), (JAW.z - .012, JAW.z + .018)) for s in (-1, 1)] + [((-.055, .055), (JAW.y - .028, JAW.y + .028), (JAW.z - .022, JAW.z - .012))], GREEN, .3)
for n, x, y in (('L', (-.262, -.259), (.008, .118)), ('R', (-.131, -.128), (.008, .118)), ('Rear', (-.260, -.130), (.008, .011)), ('Front', (-.260, -.130), (.115, .118))): box('Mount_Pitch_Box_' + n, x, (GY + y[0], GY + y[1]), (GZ - .185, GZ - .060), GREEN, .001)
box('Mount_Pitch_Box_Floor', (-.260, -.130), (GY + .010, GY + .116), (GZ - .185, GZ - .134), GREEN, 0)      # raised, hidden under the belt; the box is open beside its lid
box('Mount_Pitch_Box_Lid', (-.266, -.205), (GY + .004, GY + .122), (GZ - .060, GZ - .050), GREEN, .003)
boxes('Mount_Pitch_Bracket', [((-.128, -.036), (GY + .03, GY + .09), (GZ - .082, GZ - .074)), ((-.128, -.120), (GY + .03, GY + .09), (GZ - .15, GZ - .074))], GREEN, .3)
# ---- closed lid, the same as the open one above
lathe('Hatch_Lid', [(.435, .052), (.445, .060), (.445, .100), (.435, .110), (.10, .114)], (0, RY, 2.80), GREEN, 48, 'z'); lathe('Hatch_Pad', [(.355, 0), (.372, .004), (.372, .06), (.02, .06), (.02, 0)], (0, RY, 2.785), PAD, 40, 'z', False)
tube('Hatch_Handle', bend([(-.09, RY - .20, 2.782), (-.09, RY - .245, 2.782), (.09, RY - .245, 2.782), (.09, RY - .20, 2.782)], .015), .007, DARK, res=1)      # folded flat (a guess), so that the open lid can lie on the roof as on the version with the gun
point('P_mount', (0, RY, RZ)); point('P_jaw', JAW); point('P_gun', (0, GY, GZ)); point('P_muzzle', (0, GY + .786, GZ)); point('P_gunner', (0, RY, STAND + .005))
