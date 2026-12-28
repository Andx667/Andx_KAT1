"""All textures of the truck. After the Fennek's scripts; needs numpy and Pillow. Usage: python model/make_textures.py [Paint] [Truck] [Truck7] [Truck10] [Trailer] [Shelter] [Shelter_Camo] [Gear] [Gun] [Cab] [Dials] [Radio] [Wreck]     (nothing named: all, one after the other)
Paint: KAT1_Paint_Flecktarn_BCR, the traced camouflage for the first UV set (layout in camo_pattern.py), and KAT1_Paint_NMO, its fine grain.
Shelter_Camo: the same for the cabin FM2 (camo_shelter.py).
Dials: instruments and labels of the cab, _EM what glows of them. Radio: the same for the cabin FM2. Wreck: burnt metal.
Truck, Gear, Gun, Cab: from the baked maps of bake_surface.py, second UV set: _BCR colour + roughness of the plain-colour parts, _NMO normals, metal, shading, _Metal_NMO only the metal, _MCR tint of painted parts (grey = no change),
_MASK red = bare metal, blue = rubber, _VFX where dust and mud may lie."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import camo_pattern as CP, camo_shelter
Image.MAX_IMAGE_PIXELS = None; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1', 'Data'); N, T, F = 4096, 2048, 'float32'; TODO = sys.argv[1:] or ['Paint', 'Truck', 'Truck7', 'Truck10', 'Trailer', 'Shelter', 'Shelter_Camo', 'Gear', 'Gun', 'Cab', 'Dials', 'Radio', 'Wreck']
fx = np.fft.fftfreq(T, 1 / T)[:, None]; fy = np.fft.rfftfreq(T, 1 / T)[None]; R = np.hypot(fx, fy)


def noise(seed, lo, hi, p=0., full=True):
    """seamless noise with lo..hi waves per tile, mean 0, deviation 1"""
    s = np.fft.rfft2(np.random.default_rng(seed).standard_normal((T, T))); f = np.where(R > 0, R, 1); n = np.fft.irfft2(s * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (R > 0), s=(T, T))
    n = ((n - n.mean()) / n.std()).astype(F); return np.tile(n, (2, 2)) if full else n


def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)


def save(name, *ch, size=N):
    a = (np.dstack(ch) * 255).round().clip(0, 255).astype('uint8'); im = Image.fromarray(a, 'RGBA' if a.shape[2] == 4 else 'RGB')
    if size != N: im = im.resize((size, size), Image.BOX)
    im.save(os.path.join(OUT, f'KAT1_{name}.tif'), compression='tiff_lzw')


def paint(CP=CP, name='Paint_Flecktarn', size=N):
    pm = N / CP.SHEET; wob, cloud, blot, fine = noise(5, 12, 70, 1.), noise(11, 2, 60, 1.2), noise(71, 3, 26, 1.1), noise(12, 60, 500, .5)
    def shapes(colour):
        im = Image.new('L', (N, N))
        for v, polys in CP.VIEW.items():
            ox, oy, w, h = CP.AREA[v]; a0, b0 = CP.ORIGIN[v]; t = Image.new('L', (int(w * pm) + 1, int(h * pm) + 1)); q = ImageDraw.Draw(t)
            for c, p in polys: q.polygon([((x - a0) * pm, t.height - (y - b0) * pm) for x, y in p], fill=255 if c == colour else 0)
            im.paste(t, (int(ox * pm), N - int(oy * pm) - t.height))
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * pm)), F) / 255; return np.clip((m - .5 + wob * .035) / .16 + .5, 0, 1)      # sprayed: round corners, soft edge
    black = shapes('B'); brown = shapes('N') * (1 - black); C = lambda *c: np.array(c, F)[None, None]
    a = np.broadcast_to(C(66, 72, 56), (N, N, 3)).copy()
    for m, c in ((brown, (80, 67, 58)), (black, (43, 43, 42))): a += (C(*c) - a) * m[..., None]
    a *= (1 + .05 * cloud + .012 * fine + .035 * blot)[..., None]; save(name + '_BCR', a / 255, .72 + .035 * cloud + .02 * fine, size=size)
    if size != N: return print('PAINT', name)      # the grain is the same
    h = noise(31, 160, 900, .4, False) * .4; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .010; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .010; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
    save('Paint_NMO', -dx * z * .5 + .5, -dy * z * .5 + .5, np.zeros((T, T)), np.ones((T, T)))
    print('PAINT black %.2f brown %.2f' % (black.mean(), brown.mean()))


# swatches of export_kat1.py: colour (linear), roughness, metal, kind; kind: worn colour, roughness, metal, amount of wear, grain in the normals, dirt in recesses
WHAT = [((.017, .017, .0175), .90, 0, 'rubber'), ((.024, .025, .024), .62, .25, 'coat'), ((.050, .054, .034), .95, 0, 'cloth'), ((.62, .62, .58), .15, 0, 'gloss'), ((.62, .14, .012), .30, 0, 'gloss'), ((.42, .012, .010), .30, 0, 'gloss'), ((.58, .58, .56), .60, 0, 'plastic'), ((.128, .110, .078), .82, 0, 'wood'),
        ((.092, .088, .064), .52, 0, 'leather'), ((.020, .021, .021), .58, 0, 'leather'), ((.080, .078, .052), .55, .0, 'panel'), ((.50, .47, .39), .45, 0, 'plastic'), ((.48, .48, .47), .30, 1, 'metal'), ((.075, .080, .044), .6, 0, 'panel'), ((.38, .020, .014), .38, 0, 'plastic'), ((.026, .025, .023), .85, 0, 'mat'),
        ((.019, .0195, .021), .74, .12, 'gun'), ((.15, .148, .143), .38, .95, 'metal'), ((.41, .25, .08), .36, .95, 'metal'), ((.33, .135, .065), .38, .95, 'metal'),
        ((.235, .365, .235), .50, 0, 'wall'), ((.135, .135, .125), .80, 0, 'mat'), ((.02, .10, .32), .5, 0, 'plastic'), ((.06, .62, .14), .30, 0, 'gloss'), ((.090, .042, .024), .95, 0, 'cloth')]
KIND = {'wall': ((.30, .40, .30), .55, 0, .08, .015, .35), 'gun': ((.20, .197, .19), .33, .95, 1., .12, .6), 'coat': ((.20, .19, .18), .45, .5, .7, .16, .75), 'plastic': ((.40, .40, .39), .55, 0, .3, .1, .5), 'rubber': ((.040, .040, .040), .85, 0, .5, .45, .8), 'cloth': ((.085, .088, .06), .95, 0, .35, .55, .55), 'gloss': ((.5, .5, .5), .3, 0, 0, 0, .1), 'leather': ((.13, .125, .10), .42, 0, .35, .55, .6), 'panel': ((.19, .185, .15), .45, .3, .55, .14, .6), 'metal': ((.35, .35, .34), .35, 1, .4, .1, .6), 'mat': ((.050, .047, .040), .9, 0, .7, .3, 1.), 'wood': ((.185, .175, .150), .9, 0, .9, .5, .8)}
PAINTED = 40


def surface(s):
    cloud, blot, grit, fine = noise(1, 2, 14, 1.), noise(2, 12, 90, .8), noise(3, 90, 420, .4), noise(4, *((420, 900) if s == 'Cab' else (200, 560)), 0.)
    A, B, Q = (Image.open(os.path.join(H, 'export', f'surf_{s}_{k}.png')).convert('RGB') for k in 'ABN'); blur = lambda im, r: im.filter(ImageFilter.GaussianBlur(r)); ch = lambda im, i: np.asarray(im.getchannel(i), F) / 255
    As = blur(A, .8); dent, edge, wide, soft = ch(As, 0), ch(As, 1), ch(blur(A, 2.5), 2), ch(blur(A, 4), 1)
    ident = np.floor(np.asarray(B.getchannel(0).filter(ImageFilter.ModeFilter(5)), F) / 255 * 50).astype(int); hgt, up = ch(B, 1) * 3.6, ch(B, 2) * 2 - 1
    paint = ident == PAINTED; ident = np.where(ident < len(WHAT), ident, 0); tab = np.array([[*c, r, m, *KIND[k][0], *KIND[k][1:]] for c, r, m, k in WHAT], F); L = lambda i: tab[:, i][ident]; K = lambda n: np.array([w[3] == n for w in WHAT])[ident] & ~paint
    amount = np.where(paint, .7, L(10)); recess = np.clip(dent * .8 + wide * .5, 0, 1)
    worn = np.clip(step(edge, .12, .55) * step(grit * .5 + blot * .7, -.1, 1.2) + step(soft, .10, .45) * step(blot, .7, 1.7) * .4, 0, 1) * (1 - step(dent, .5, .85)) * amount
    dirt = np.clip(step(recess, .18, .85) * (.5 + .22 * blot), 0, .85) * np.where(paint, .8, L(12))
    cab = s == 'Cab'; low = step(-hgt, *((-1.62, -1.38) if cab else (-1.45, -.45))) * (.6 if s == 'Gear' else 1); lie = step(up, .55, .95) * (.45 + .30 * cloud + .18 * blot); care = np.where(K('gun') | K('metal'), .12, 1) if s == 'Gun' else 1.; dust = np.clip((low * (.42 + .11 * blot) + lie * .34) * (1 - .5 * edge) * care, 0, .75)      # on what faces up, and low down; the crew keeps the steel of its gun clean
    planks = K('wood'); worn = np.where(planks, np.maximum(worn, step(blot * .6 + grit * .45 + cloud * .5, -.4, 1.8) * .7), worn); dirt = np.where(planks, np.clip(dirt + .20 + .12 * cloud + .06 * blot, 0, .8), dirt)      # the bed's floor: scuffed by boots and boxes
    col = np.dstack([L(0), L(1), L(2)]) * (1 + (.085 * cloud + .05 * blot + .035 * grit) * np.where(K('wall'), .2, 1))[..., None]; rough = L(3) + (.05 * cloud + .05 * blot + .03 * grit) * np.where(K('wall') | K('gun'), .3, 1); metal = L(4)      # walls of the cabin: smooth, large and close to the eye
    w = worn[..., None]; col = col * (1 - w) + np.dstack([L(5), L(6), L(7)]) * w; rough = rough * (1 - worn) + L(8) * worn; metal = metal * (1 - worn) + L(9) * worn
    col = col * (1 + (soft * .20 * (1 - worn))[..., None]); d = dirt[..., None]; col = col * (1 - d) + np.array([.026, .022, .016], F) * d; rough = rough * (1 - dirt) + .90 * dirt; metal = metal * (1 - dirt)
    u = dust * np.where(K('gloss'), .15, .8) * .6; col = col * (1 - u[..., None]) + np.array([.155, .130, .095], F) * u[..., None]; rough = rough * (1 - u) + .93 * u; metal = np.where(paint, 0, np.clip(metal * (1 - u), 0, 1))
    save(s + '_BCR', srgb(col * (1 - .35 * wide[..., None])), np.clip(rough, .05, 1))
    # normals (the game reads green downwards): rounded edges from the bake, grain by kind of surface, chips are dents
    q = np.asarray(Q, F) / 255 * 2 - 1; g = np.where(paint, .06, L(11)); h = (fine * .5 * g + grit * (.12 if s == 'Cab' else .35) * g - worn * .55).astype(F); dy, dx = np.gradient(h); nz = np.maximum(q[..., 2], .25); nx, ny = q[..., 0] / nz - dx * .5, q[..., 1] / nz + dy * .5
    if cab:      # rubber mat: raised blocks every 40 mm, both ways the same, so the turn of its place on the sheet does not matter
        px = N / json.load(open(os.path.join(H, 'export', 'manifest.json')))['sheets']['Cab'] * .04; w = np.arange(N, dtype=F) * 2 * np.pi / px; grid = K('mat') * (up > .9); ny += grid * np.sin(w)[:, None] * .55; nx += grid * np.sin(w)[None] * .55
    empty = np.asarray(B.convert('L'), F) == 0; nx[empty] = ny[empty] = 0; ln = np.sqrt(nx * nx + ny * ny + 1); save(s + '_NMO', nx / ln * .5 + .5, -ny / ln * .5 + .5, metal, np.clip(1 - .55 * dent - .75 * wide, .12, 1))
    flat = np.ones((N, N), F); save(s + '_Metal_NMO', flat * .5, flat * .5, metal, flat, size=1024)
    m = np.ones((N, N, 3), F) * .5 + (soft * .055)[..., None]                       # painted parts, around the middle grey. No noise here: the game multiplies strongly and the compression makes steps out of it, which gives pale blotches
    calm = step(recess, .18, .85) * .5 * np.where(paint, .8, L(12)); film = np.clip((low * .42 + step(up, .55, .95) * .15) * (1 - .5 * edge) * care, 0, .75)      # dirt and dust without their noise
    for k, c in ((calm * .55, (.27, .26, .245)), (step(up, .55, .95) * .12, (.56, .545, .52))):      # nothing by height: over so few steps red, green and blue change at different places, seen as coloured bands
        m = m * (1 - k[..., None]) + np.array(c, F) * k[..., None]
    save(s + '_MCR', m, np.clip(.5 + .22 * film + .12 * calm - .10 * worn, 0, 1), size=T); save(s + '_MASK', np.where(paint, step(worn, .30, .62), 0), flat * 0, K('rubber') * 1., size=T)
    v = np.clip(.10 + 1.1 * dust + .6 * recess, 0, 1) * np.where(K('gloss'), .1, 1); save(s + '_VFX', np.clip(low * (.55 + .3 * blot) + .35 * recess * low, 0, 1) * np.where(K('gloss'), 0, 1), v, v, v, size=T)
    print('SURFACE', s, 'worn %.3f dirt %.3f dust %.3f paint %.2f' % (worn.mean(), dirt.mean(), dust.mean(), paint.mean()))


def wreck():
    """burnt steel: grey, rust and soot"""
    C = lambda *c: np.array(c, F)[None, None]; soot = step(noise(41, 1, 60, 1.2, False), -1.2, 1.6)[..., None]; rust = step(noise(42, 2, 200, 1.1, False), -.4, 2.6)[..., None]
    a = C(66, 62, 59) * (1 + .05 * noise(12, 60, 500, .5, False))[..., None]; a = a + (C(96, 62, 44) - a) * rust; a = a + (C(20, 19, 19) - a) * soot * .9; save('Wreck_BCR', a / 255, .93 - .1 * rust[..., 0], size=T); print('WRECK')


def dials():
    """drawn from scratch after the photos: speedometer, small gauges, warning lights, heater, labels, first-aid box, stop paddle"""
    M = 4096; im = Image.new('RGB', (M, M), (20, 21, 21)); d = ImageDraw.Draw(im); W, K, G = (228, 228, 220), (17, 17, 18), (120, 122, 112)
    font = lambda s: ImageFont.truetype('bahnschrift.ttf', int(s))
    def area(n): x, y, w, h = CP.ATLAS[n]; return x * M, (1 - y - h) * M, w * M, h * M
    def text(x, y, t, s, c=W): d.text((x, y), t, font=font(s), fill=c, anchor='mm', align='center')
    def at(cx, cy, r, deg): q = math.radians(deg); return cx + r * math.sin(q), cy - r * math.cos(q)      # degrees clockwise from the top
    x, y, w, h = area('speed'); cx, cy, r = x + w / 2, y + h / 2, w / 2; d.rectangle((x, y, x + w, y + h), fill=K)
    for i in range(0, 122, 2):
        a = -135 + i * 2.25; k = i % 20 == 0; d.line((*at(cx, cy, r * .97, a), *at(cx, cy, r * (.86 if k else .90 if i % 10 == 0 else .93), a)), fill=W, width=14 if k else 8)
        if k: text(*at(cx, cy, r * .73, a), str(i), 118)
    for i in range(31): a = -135 + i * 270 / 33; d.line((*at(cx, cy, r * .57, a), *at(cx, cy, r * (.51 if i % 5 == 0 else .54), a)), fill=(214, 178, 40), width=8); i % 5 == 0 and i and text(*at(cx, cy, r * .43, a), str(i), 62, (214, 178, 40))
    text(cx, cy + r * .40, 'km/h', 92); d.rounded_rectangle((cx - 230, cy + r * .54, cx + 230, cy + r * .69), 14, fill=(6, 6, 6), outline=G, width=6)
    for i, c in enumerate('038254'): text(cx - 188 + i * 75, cy + r * .615, c, 100)
    for n, label in (('air', 'LUFT'), ('oil', 'OEL\nTEMP'), ('tank', 'TANK')):
        x, y, w, h = area(n); cx, cy, r = x + w / 2, y + h / 2, w / 2; d.rectangle((x, y, x + w, y + h), fill=K)
        if n == 'air':
            for i in range(0, 21): a = -135 + i * 13.5; d.line((*at(cx, cy, r * .95, a), *at(cx, cy, r * (.80 if i % 4 == 0 else .87), a)), fill=W, width=11 if i % 4 == 0 else 6); i % 4 == 0 and i and text(*at(cx, cy, r * .62, a), str(i // 2), 100)
            text(cx, cy + r * .42, 'bar', 74); text(cx, cy + r * .70, label, 86); continue
        cy += r * .35 * .87; box = lambda q: (cx - q, cy - q, cx + q, cy + q)
        if n == 'oil':
            for a, b, c in ((-60, 5, (38, 130, 62)), (5, 35, (214, 120, 30)), (35, 60, (190, 32, 28))): d.arc(box(r * 1.0), a - 90, b - 90, fill=c, width=66)
            text(cx, cy + r * .28, label, 74)
        else:
            for a, t in ((-60, 'E'), (-30, ''), (0, '\u00bd'), (30, ''), (60, 'F')): d.line((*at(cx, cy, r * 1.0, a), *at(cx, cy, r * .84, a)), fill=W, width=14 if t else 8); t and text(*at(cx, cy, r * .66, a), t, 108)
            text(cx, cy + r * .32, label, 84)
    x, y, w, h = area('warn'); d.rectangle((x, y, x + w, y + h), fill=K); cw, chh = w / 8, h / 3; Y, B, GR, R_ = (118, 101, 24), (18, 27, 66), (17, 48, 30), (68, 13, 16)      # unlit
    rows = (('WANDLER', 'KIPPER', 'WINDE', 'FERN\nLICHT', 'BREMSE\nI', 'BATT.', 'ÖLDRUCK\nMOTOR', 'ÖLTEMP.\nGETR.'), ('NEBEN\nANTR.', 'SPERRE\nV', 'LAMPE', 'BLINK\nI', 'BREMSE\nII', '', 'ÖLTEMP.\nMOTOR', ''), ('KLEINE\nGÄNGE', 'SPERRE\nH', 'IR', 'BLINK\nII', 'HAND\nBREMSE', '', 'ZYL.KOPF\nTEMP.', 'LENK\nHYDR.'))
    def lamps(d, Y, B, GR, R_, dark, light):
        for j, row in enumerate(rows):
            for i, t in enumerate(row): c = Y if i < 3 else (B if j == 0 else GR) if i == 3 else R_; d.rounded_rectangle((x + i * cw + 12, y + j * chh + 12, x + (i + 1) * cw - 12, y + (j + 1) * chh - 12), 10, fill=c); d.multiline_text((x + (i + .5) * cw, y + (j + .5) * chh), t, font=font(50), fill=dark if i < 3 else light, anchor='mm', align='center')
    lamps(d, Y, B, GR, R_, (20, 17, 6), (180, 172, 166))
    # what glows: marks of the four gauges, and the fields of the warning lamps as they look when lit
    glow = Image.new('RGB', (M, M)); lamps(ImageDraw.Draw(glow), (255, 190, 40), (40, 90, 255), (40, 225, 90), (255, 34, 24), (30, 20, 0), (20, 0, 0))
    for n in ('speed', 'air', 'oil', 'tank'): q = [int(v) for v in area(n)]; box = (q[0], q[1], q[0] + q[2], q[1] + q[3]); p = im.crop(box); glow.paste(p, box, p.convert('L').point(lambda v: 255 * (v > 45)))
    glow.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, 'KAT1_Dials_EM.tif'), compression='tiff_lzw')
    x, y, w, h = area('heater'); d.rectangle((x, y, x + w, y + h), fill=G); d.rectangle((x + 16, y + 16, x + w - 16, y + h - 16), fill=(30, 40, 56)); text(x + w / 2, y + 95, 'HEIZUNG', 110, (205, 208, 204))
    for tx, ty, t in ((.20, .41, 'Ein'), (.70, .47, 'Temperatur'), (.62, .92, 'Sicherung')): text(x + w * tx, y + h * ty + 30, t, 62, (205, 208, 204))
    for i in range(7): d.line((x + 70, y + h * .52 + i * 58, x + w * (.44 if i % 3 else .48), y + h * .52 + i * 58), fill=(120, 126, 128), width=10)
    x, y, w, h = area('kit'); d.rectangle((x, y, x + w, y + h), fill=(74, 77, 56)); d.rounded_rectangle((x + w * .40, y + h * .10, x + w * .60, y + h * .50), 24, fill=(24, 104, 60)); d.rectangle((x + w * .48, y + h * .15, x + w * .52, y + h * .45), fill=W); d.rectangle((x + w * .425, y + h * .26, x + w * .575, y + h * .34), fill=W); text(x + w / 2, y + h * .74, 'VERBANDKASTEN KFZ', 84)
    x, y, w, h = area('plate'); d.rectangle((x, y, x + w, y + h), fill=(14, 14, 15)); d.rectangle((x + 8, y + 8, x + w - 8, y + h - 8), outline=G, width=5); text(x + w / 2, y + 60, 'LKW 5t gl', 48)
    for i in range(7): d.rectangle((x + 24, y + 110 + i * 54, x + w - 24, y + 146 + i * 54), outline=G, width=4)
    x, y, w, h = area('stop'); cx, cy, r = x + w / 2, y + h / 2, w / 2; d.rectangle((x, y, x + w, y + h), fill=(196, 34, 28)); d.ellipse((cx - r * .72, cy - r * .72, cx + r * .72, cy + r * .72), fill=(226, 224, 216)); d.ellipse((cx - r * .40, cy - r * .40, cx + r * .40, cy + r * .40), fill=(196, 34, 28))
    for n, t in (('l_ir', 'IR-Schalter'), ('l_diff', 'Diff.-Sperre'), ('l_neben', 'Nebenabtr.'), ('l_wisch', 'Wischer'), ('l_warn', 'Warnblinker'), ('l_fan', 'Gebl\u00e4se')): x, y, w, h = area(n); d.rectangle((x, y, x + w, y + h), fill=K); text(x + w / 2, y + h / 2, t, 82)
    im = im.resize((2048, 2048), Image.LANCZOS); im.putalpha(110); im.save(os.path.join(OUT, 'KAT1_Dials_BCR.tif'), compression='tiff_lzw'); print('DIALS')


def radio():
    """drawn from scratch after refs/fm2: fronts of the sets, screen, signs and papers of the cabin (layout: radio_panels.py). _EM: displays, lamps, screen"""
    import radio_panels as RP
    M = RP.M; im = Image.new('RGB', (M, M), (40, 42, 34)); d = ImageDraw.Draw(im); glow = Image.new('RGB', (M, M)); g = ImageDraw.Draw(glow); rnd = np.random.default_rng(3); fonts = {}
    W, K, OL, BR, GY = (222, 222, 212), (16, 16, 17), (74, 80, 60), (68, 63, 49), (196, 194, 184); RD, GN, YL, OFF = (255, 48, 30), (70, 255, 90), (255, 190, 40), (52, 20, 18)
    def font(s): return fonts.setdefault(int(s), ImageFont.truetype('bahnschrift.ttf', int(s)))
    A = lambda n: RP.AREA[n]
    class At:      # draws in the coordinates of one panel
        def __init__(s, n, fill): s.x, s.y, s.w, s.h = A(n); d.rectangle((s.x, s.y, s.x + s.w - 1, s.y + s.h - 1), fill=fill)
        def t(s, x, y, t, z=24, c=W, a='mm'): d.multiline_text((s.x + x, s.y + y), t, font=font(z), fill=c, anchor=a, align='center', spacing=2)
        def r(s, x0, y0, x1, y1, c=None, o=None, w=3, k=0): d.rounded_rectangle((s.x + x0, s.y + y0, s.x + x1, s.y + y1), k, fill=c, outline=o, width=w)
        def l(s, *q, c=W, w=3): d.line([(s.x + q[i], s.y + q[i + 1]) for i in range(0, len(q), 2)], fill=c, width=w)
        def c(s, x, y, r, c=None, o=None, w=3): d.ellipse((s.x + x - r, s.y + y - r, s.x + x + r, s.y + y + r), fill=c, outline=o, width=w)
        def led(s, x, y, c, on=True, r=9):
            s.c(x, y, r + 6, (30, 31, 30)); s.c(x, y, r, tuple(int(v * (.9 if on else .25)) for v in c))
            if on: g.ellipse((s.x + x - r, s.y + y - r, s.x + x + r, s.y + y + r), fill=c)
        def lit(s, x, y, t, z, c, a='lm'):
            for q in (d, g): q.multiline_text((s.x + x, s.y + y), t, font=ImageFont.truetype('consola.ttf', z), fill=c, anchor=a, spacing=10)
        def screw(s, *q):
            for x, y in q: s.c(x, y, 13, (120, 118, 108)); s.c(x, y, 13, None, (30, 30, 28), 2); a = rnd.uniform(0, 3.14); s.l(x - 9 * math.cos(a), y - 9 * math.sin(a), x + 9 * math.cos(a), y + 9 * math.sin(a), c=(40, 40, 38), w=4)
        def label(s, x, y, t, z=20, bg=(226, 224, 214), c=K): w = font(z).getlength(t) / 2 + 9; s.r(x - w, y - z * .72, x + w, y + z * .72, bg); s.t(x, y, t, z, c)
        def around(s, n, no=2):      # scale and number of every knob and plug
            for i, (k, x, y, r) in enumerate(RP.PARTS[n]):
                if k == 'knob' and r > 20:
                    for a in range(-120, 121, 40): q = math.radians(a); s.l(x + (r + 7) * math.sin(q), y - (r + 7) * math.cos(q), x + (r + 17) * math.sin(q), y - (r + 17) * math.cos(q), w=3)
                if r > 24: s.t(x + (0 if k != 'cap' else -60), y + (r + 30 if k != 'cap' else 0), f"{'S' if k == 'knob' else 'X'}{no}{i + 1:02d}", 19)
    # CTM 250: three modules, displays, keys, dark ground for the cooling fins
    p = At('ctm', BR); [p.l(x, 0, x, 1080, c=(34, 31, 24), w=9) for x in (448, 896)]; [p.l(x + 7, 0, x + 7, 1080, c=(92, 86, 68), w=3) for x in (448, 896)]; p.screw(*[(x, y) for x in (30, 418, 478, 866, 926, 1506) for y in (32, 1048)]); p.r(80, 190, 400, 500, (56, 52, 40), (36, 33, 26), 5, 10)
    for i in range(3): p.led(170 + i * 70, 550, (GN, YL, RD)[i], i == 0)
    p.t(385, 640, 'A / V', 24); p.r(500, 100, 850, 400, (40, 38, 32), (28, 26, 20), 5, 12)
    for y, t in ((180, 'RX LEVEL OK'), (310, ' CTM 250')): p.r(520, y - 45, 830, y + 45, (6, 24, 20), K, 5); p.lit(536, y, t, 44, (70, 255, 150))
    for j, row in enumerate(RP.KEYS):
        for i, t in enumerate(row): p.r(500 + i * 71, 436 + j * 72, 565 + i * 71, 502 + j * 72, (218, 208, 176) if i in (0, 4) or j == 4 else (222, 190, 158), (30, 28, 22), 3, 7); p.t(532 + i * 71, 469 + j * 72, t, 19 if chr(10) in t else 17, K)
    for i in range(5): p.led(530 + i * 60, 832, GN, i in (0, 1, 3), 8)
    p.t(640, 868, '1    2    3    P    ROI', 20); p.r(950, 230, 1490, 690, (40, 37, 29)); p.around('ctm'); p.label(180, 60, '6148', 24); p.label(670, 60, '5820-12-326', 22); p.t(1190, 210, '4X3          4X2          4X1', 20); p.l(950, 1050, 1490, 1050, c=(90, 84, 66))
    # line units: lamps on the right behind a line, groups in brackets
    for n, name, z in (('oa', 'LTU-OA01', 0), ('oe', 'LTU-OE02', 1)):
        p = At(n, OL); p.r(6, 6, 1530, 570, None, (50, 55, 41), 8, 16); p.screw((36, 36), (1500, 36), (36, 540), (1500, 540)); p.l(1190, 50, 1190, 520); p.around(n); p.t(1400, 530, name, 34); p.led(1290, 90, RD); p.led(1290, 260 if not z else 250, RD, not z); p.t(1375, 235, 'ALARM', 24); p.led(1435, 320, GN); p.t(1420, 356, 'BETRIEB', 24)
        if not z:
            for x in (400, 960): p.l(x - 60, 236, x - 60, 214, x - 24, 214); p.l(x + 60, 236, x + 60, 214, x + 24, 214); p.t(x, 214, 'BE' if x < 500 else 'BII', 22); p.t(x + 62, 384, '2/8 Mbit', 18); p.t(x - 62, 384, 'AUS EIN', 18)
            p.r(470, 420, 660, 510, (222, 176, 30), K, 5); p.t(565, 466, 'LASER KLASSE 1', 21, K); p.led(270, 260, GN); p.led(830, 260, GN, False); d.polygon([(p.x + 565 + a, p.y + 110 + b) for a, b in ((0, -44), (48, 38), (-48, 38))], fill=(222, 176, 30), outline=K); p.t(565, 124, '!', 50, K)
        else:
            for i in range(4): p.led(330 + i * 62, 320, (YL, RD, YL, GN)[i], i == 3); p.t(330 + i * 62, 284, f'10-{i + 3}', 20)
            p.t(230, 360, 'RUF', 24); p.l(560, 300, 560, 330, 860, 330, 860, 300); p.t(710, 312, 'SEL', 22); p.led(840, 170, GN); p.led(1100, 170, GN)
    # light grey units of the tower
    for n in ('mux', 'leo'):
        p = At(n, GY); p.r(3, 3, 1533, 437, None, (120, 118, 110), 6); p.screw((30, 40), (30, 400), (1506, 40), (1506, 400), (300, 30), (700, 30), (700, 410)); p.l(1060, 0, 1060, 440, c=(110, 108, 100), w=5); p.l(1200, 0, 1200, 440, c=(110, 108, 100), w=5); p.label(780, 70, 'FMIA 120/240K 01 B 27', 21, (236, 236, 230)); p.r(1260, 60, 1480, 400, (150, 148, 140))
        if n == 'mux':
            p.r(90, 60, 170, 230, K); g.rectangle((p.x + 108, p.y + 90, p.x + 150, p.y + 130), fill=(255, 40, 26)); p.r(108, 90, 150, 130, (240, 50, 36)); p.r(95, 330, 165, 380, K); p.t(130, 408, 'NETZ', 20, K); p.t(330, 185, 'MESS', 20, K)
            for i in range(4): p.r(470 + i * 150, 110, 530 + i * 150, 145, K); p.led(486 + i * 150, 128, RD, True, 7); p.led(514 + i * 150, 128, RD, i % 2 == 0, 7); p.t(500 + i * 150, 172, f'K{i * 30 + 1}-{i * 30 + 30}', 20, K)
        else:
            p.r(80, 60, 330, 390, K); [p.l(96 + i * 20, 72, 96 + i * 20, 378, c=(64, 64, 62), w=7) for i in range(12)]; [(p.led(960, 120 + i * 70, RD, i < 2, 8), p.t(1010, 120 + i * 70, 'ABC'[i], 22, K)) for i in range(3)]
        for i in range(3): p.led(1100, 70 + i * 45, (RD, GN, YL)[i], i == 1, 7); p.led(1230, 60 + i * 40, (GN, RD, YL)[i], i == 0, 7)
        p.t(620, 380, 'STMX 2-8' if n == 'mux' else 'LEON 1-120', 26, (60, 60, 58))
    p = At('cards', (178, 178, 172)); p.r(3, 3, 1533, 637, None, (110, 110, 104), 6)
    for i in range(14): x = 60 + i * 72; p.r(x, 20, x + 68, 610, (206, 204, 196), (120, 118, 110), 3); p.c(x + 34, 150, 9, (80, 78, 70)); p.t(x + 34, 60, f'{i + 1:02d}', 22, K); p.r(x + 16, 520, x + 52, 600, (232, 230, 220), (150, 146, 136), 3); p.l(x + 34, 535, x + 34, 585, c=(214, 110, 40), w=8); p.led(x + 34, 230, GN, i % 5 != 3, 7)
    p.r(1080, 20, 1500, 610, (198, 198, 192), (120, 118, 110), 4); [p.led(1400, 100 + i * 50, (RD, YL, GN)[i], i == 2) for i in range(3)]; p.t(1240, 100, 'STROMVERSORGUNG', 28, K); p.t(1240, 560, '48 V / 60 V', 30, K)
    # screen, keyboard, sets on the desk
    p = At('screen', (8, 16, 12)); g.rectangle((p.x, p.y, p.x + p.w, p.y + p.h), fill=(0, 2, 1)); rows = ['FERNMELDEZENTRALE  VERMITTLUNG 3', '', 'RIVO   PEGEL  BER    BETRIEB', ' 1     -52    10-8   DUPLEX', ' 2     -57    10-7   DUPLEX', ' 3     ---    ---    RESERVE', '', 'NETZ 1  FREI    NETZ 2  BELEGT', 'EINGANG  04     AUSGANG 02', '', '> _']
    for i, t in enumerate(rows): p.lit(50, 60 + i * 64, t, 46, (40, 190, 90))
    p = At('keys', (176, 170, 150))
    for j in range(5):
        for i in range(14): p.r(24 + i * 68, 20 + j * 66, 84 + i * 68, 78 + j * 66, (214, 208, 188) if 0 < i < 12 else (150, 146, 132), (96, 92, 80), 3, 8); j < 4 and 0 < i < 11 and p.t(48 + i * 68, 42 + j * 66, ('1234567890', 'QWERTZUIOP', 'ASDFGHJKL\u00d6', 'YXCVBNM,.-')[j][i - 1], 26, K)
    p.r(228, 284, 696, 342, (214, 208, 188), (96, 92, 80), 3, 8)
    p = At('set1', OL); p.r(6, 6, 994, 474, None, (48, 53, 40), 8, 12); p.screw((34, 34), (966, 34), (34, 446), (966, 446)); p.r(280, 50, 720, 180, (6, 24, 20), K, 8); p.lit(310, 115, '47.250 MHz', 68, (70, 255, 150)); p.around('set1', 4)
    for j in range(3):
        for i in range(5): p.r(290 + i * 86, 220 + j * 74, 366 + i * 86, 284 + j * 74, (214, 206, 180), K, 4, 8); p.t(328 + i * 86, 252 + j * 74, ('123AF', '456BR', '7890#')[j][i], 38, K)
    p.t(130, 440, 'LAUT', 26); p.t(860, 440, 'KANAL', 26)
    p = At('set2', OL); p.r(6, 6, 994, 404, None, (48, 53, 40), 8, 12); p.screw((34, 34), (966, 34), (34, 376), (966, 376)); p.r(80, 70, 740, 340, (24, 25, 24), K, 6, 14); [p.l(100, 90 + i * 30, 720, 90 + i * 30, c=(62, 64, 58), w=12) for i in range(9)]; p.t(880, 330, 'LAUTSPR.', 28); p.led(880, 90, GN)
    # connector strip on the rack posts, distribution board, switch box
    p = At('strip', (78, 74, 62)); p.r(4, 4, 236, 1196, None, (44, 42, 35), 6, 10); p.screw((30, 30), (210, 30), (30, 1170), (210, 1170)); [(p.t(120, 95 + i * 260, f'X{i + 1}', 40), p.r(50, 130 + i * 260, 190, 270 + i * 260, (60, 57, 47))) for i in range(4)]
    p = At('dist', OL); p.r(6, 6, 634, 814, None, (48, 53, 40), 8, 12); p.screw((34, 34), (606, 34), (34, 786), (606, 786)); p.t(320, 60, 'NETZVERTEILUNG', 40)
    for i, u in enumerate(('V', 'A')):
        p.r(70 + i * 260, 110, 310 + i * 260, 300, (232, 230, 218), K, 10); cx = 190 + i * 260; q = math.radians((-12, 14)[i]); p.l(cx, 280, cx + 130 * math.sin(q), 280 - 130 * math.cos(q), c=K, w=5); p.t(cx, 262, u, 30, K)
        for a in range(-45, 46, 15): q = math.radians(a); p.l(cx + 122 * math.sin(q), 280 - 122 * math.cos(q), cx + 142 * math.sin(q), 280 - 142 * math.cos(q), c=K, w=4)
    p.r(60, 350, 580, 520, (28, 29, 28), K, 5, 8)
    for i in range(8): p.r(76 + i * 62, 375, 128 + i * 62, 495, (62, 62, 58), (12, 12, 12), 3, 5); p.r(88 + i * 62, 395, 116 + i * 62, 435, (222, 222, 212)); p.t(102 + i * 62, 545, f'F{i + 1}', 24)
    p.led(120, 640, GN, True, 16); p.led(220, 640, RD, False, 16); p.t(120, 690, 'NETZ', 26); p.t(240, 690, 'STÖRUNG', 24); p.t(540, 720, 'EIN / AUS', 28); p.label(320, 765, '230 V ~  50 Hz', 30)
    p = At('switch', (34, 35, 34)); p.t(240, 70, 'LICHT', 44); [p.led(110 + i * 130, 150, (RD, RD, GN)[i], i != 1, 16) for i in range(3)]
    for j in range(3): p.r(120, 230 + j * 210, 360, 390 + j * 210, (62, 63, 60), K, 6, 14); p.r(150, 250 + j * 210, 330, 310 + j * 210, (92, 93, 88)); p.t(240, 412 + j * 210, ('RAUM', 'TISCH', 'LÜFTER')[j], 28)
    # sign, folders, clock, papers, labels
    p = At('sign', (232, 232, 226)); p.r(250 - 110, 262, 330, 296, K); p.r(338, 262, 372, 296, (180, 60, 30)); p.l(380, 256, 400, 220, 376, 190, 396, 150, c=(90, 90, 90), w=8); p.c(256, 256, 212, None, (206, 30, 26), 44); p.l(116, 116, 396, 396, c=(206, 30, 26), w=44)
    for i, t in enumerate(('DIENST\nVORSCHRIFT', 'FUNK\nUNTERLAGEN', 'KARTEN', 'MELDUNGEN')): p = At(f'spine{i}', (34, 92, 158)); p.r(22, 60, 138, 400, (236, 234, 224), K, 3); q = Image.new('RGB', (330, 108), (236, 234, 224)); ImageDraw.Draw(q).multiline_text((165, 54), t, font=font(38), fill=K, anchor='mm', align='center'); im.paste(q.rotate(90, expand=True), (p.x + 26, p.y + 65)); p.c(80, 560, 34, (20, 20, 22), (150, 150, 150), 10)
    p = At('clock', (232, 232, 226)); p.c(256, 256, 250, (238, 238, 232), K, 14)
    for i in range(60): q = math.radians(i * 6); a = 222; b = 190 if i % 5 == 0 else 208; p.l(256 + a * math.sin(q), 256 - a * math.cos(q), 256 + b * math.sin(q), 256 - b * math.cos(q), c=K, w=10 if i % 5 == 0 else 4); i % 5 == 0 and p.t(256 + 158 * math.sin(q), 256 - 158 * math.cos(q), str(i // 5 or 12), 42, K)
    for a, r, w in ((305, 105, 14), (48, 165, 9)): q = math.radians(a); p.l(256, 256, 256 + r * math.sin(q), 256 - r * math.cos(q), c=K, w=w)
    p.c(256, 256, 16, K)
    for n, t in (('form', 'FERNSPRUCH / FUNKSPRUCH'), ('list', 'BETRIEBSBUCH')):
        p = At(n, (232, 228, 212)); p.t(350, 60, t, 40, K); p.r(40, 110, 660, 950, None, K, 4)
        for i in range(13): p.l(40, 170 + i * 60, 660, 170 + i * 60, c=(90, 90, 88), w=2)
        for x in ((220, 480) if n == 'form' else (150, 290, 540)): p.l(x, 110, x, 650, c=(90, 90, 88), w=2)
        for i in range(8):      # handwriting: nothing to read
            x = 60 + rnd.uniform(0, 20)
            while x < 600 * rnd.uniform(.7, 1): w = rnd.uniform(24, 90); q = np.arange(0, w, 5); p.l(*np.column_stack([x + q, 152 + i * 60 + 9 * np.sin(q * .55 + rnd.uniform(0, 6)) * rnd.uniform(.5, 1.2, len(q))]).ravel(), c=(36, 48, 104), w=3); x += w + 16
    p = At('lamp', (250, 250, 244)); g.rectangle((p.x, p.y, p.x + p.w, p.y + p.h), fill=(255, 250, 236)); p = At('vent', (150, 170, 146)); [p.r(14, 14 + i * 28, 386, 28 + i * 28, (40, 46, 40)) for i in range(8)]
    for i, t in enumerate(RP.TAGS): dark = i < 6; p = At(f'tag{i}', K if dark else (222, 176, 30) if t == 'KC' else (232, 230, 220)); p.t(170, 46, t, 50 if len(t) < 10 else 40, W if dark else K)
    p = At('order', (232, 228, 212)); p.t(209, 40, 'ARBEITSAUFTRAG', 34, K); p.r(24, 74, 394, 560, None, K, 3); [p.l(24, 74 + i * 54, 394, 74 + i * 54, c=(90, 90, 88), w=2) for i in range(1, 9)]; p.l(150, 74, 150, 506, c=(90, 90, 88), w=2)
    for i, t in enumerate(('FAHRZEUG', 'KM-STAND', 'MANGEL', '', '', 'TEILE', '', 'GEPRÜFT')):
        t and p.t(87, 101 + i * 54, t, 20, K); q = np.arange(0, 60 + (i * 67) % 150, 4); p.l(*np.column_stack([164 + q, 103 + i * 54 + 7 * np.sin(q * .55 + i) * (.6 + .4 * np.sin(q * .13 + 2 * i))]).ravel(), c=(36, 48, 104), w=3)
    glow.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, 'KAT1_Radio_EM.tif'), compression='tiff_lzw')
    im = im.resize((2048, 2048), Image.LANCZOS); im.putalpha(125); im.save(os.path.join(OUT, 'KAT1_Radio_BCR.tif'), compression='tiff_lzw'); print('RADIO')


os.makedirs(OUT, exist_ok=True)
for t in TODO: paint() if t == 'Paint' else paint(camo_shelter, 'Shelter_Camo', T) if t == 'Shelter_Camo' else dials() if t == 'Dials' else radio() if t == 'Radio' else wreck() if t == 'Wreck' else surface(t)
