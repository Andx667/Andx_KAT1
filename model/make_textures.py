"""All textures of the truck. After the Fennek's scripts; needs numpy and Pillow. Usage: python model/make_textures.py [Paint] [Truck] [Truck7] [Truck10] [Trailer] [Gear] [Cab] [Dials] [Wreck]     (nothing named: all, one after the other)
Paint: KAT1_Paint_Flecktarn_BCR, the traced camouflage for the first UV set (layout in camo_pattern.py), and KAT1_Paint_NMO, its fine grain.
Dials: instruments and labels of the cab, _EM what glows of them. Wreck: burnt metal.
Truck, Gear, Cab: from the baked maps of bake_surface.py, second UV set: _BCR colour + roughness of the plain-colour parts, _NMO normals, metal, shading, _Metal_NMO only the metal, _MCR tint of painted parts (grey = no change),
_MASK red = bare metal, blue = rubber, _VFX where dust and mud may lie."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import camo_pattern as CP
Image.MAX_IMAGE_PIXELS = None; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1', 'Data'); N, T, F = 4096, 2048, 'float32'; TODO = sys.argv[1:] or ['Paint', 'Truck', 'Truck7', 'Truck10', 'Trailer', 'Gear', 'Cab', 'Dials', 'Wreck']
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


def paint():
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
    a *= (1 + .05 * cloud + .012 * fine + .035 * blot)[..., None]; save('Paint_Flecktarn_BCR', a / 255, .72 + .035 * cloud + .02 * fine)
    h = noise(31, 160, 900, .4, False) * .4; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .010; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .010; z = 1 / np.sqrt(1 + dx * dx + dy * dy)
    save('Paint_NMO', -dx * z * .5 + .5, -dy * z * .5 + .5, np.zeros((T, T)), np.ones((T, T)))
    print('PAINT black %.2f brown %.2f' % (black.mean(), brown.mean()))


# swatches of export_kat1.py: colour (linear), roughness, metal, kind; kind: worn colour, roughness, metal, amount of wear, grain in the normals, dirt in recesses
WHAT = [((.017, .017, .0175), .90, 0, 'rubber'), ((.024, .025, .024), .62, .25, 'coat'), ((.050, .054, .034), .95, 0, 'cloth'), ((.62, .62, .58), .15, 0, 'gloss'), ((.62, .14, .012), .30, 0, 'gloss'), ((.42, .012, .010), .30, 0, 'gloss'), ((.58, .58, .56), .60, 0, 'plastic'), ((.128, .110, .078), .82, 0, 'wood'),
        ((.092, .088, .064), .52, 0, 'leather'), ((.020, .021, .021), .58, 0, 'leather'), ((.080, .078, .052), .55, .0, 'panel'), ((.50, .47, .39), .45, 0, 'plastic'), ((.48, .48, .47), .30, 1, 'metal'), ((.075, .080, .044), .6, 0, 'panel'), ((.38, .020, .014), .38, 0, 'plastic'), ((.026, .025, .023), .85, 0, 'mat'),
        ((.0215, .022, .0235), .50, .45, 'gun'), ((.15, .148, .143), .38, .95, 'metal'), ((.41, .25, .08), .36, .95, 'metal'), ((.33, .135, .065), .38, .95, 'metal')]
KIND = {'gun': ((.20, .197, .19), .33, .95, 1., .12, .6), 'coat': ((.20, .19, .18), .45, .5, .7, .16, .75), 'plastic': ((.40, .40, .39), .55, 0, .3, .1, .5), 'rubber': ((.040, .040, .040), .85, 0, .5, .45, .8), 'cloth': ((.085, .088, .06), .95, 0, .35, .55, .55), 'gloss': ((.5, .5, .5), .3, 0, 0, 0, .1), 'leather': ((.13, .125, .10), .42, 0, .35, .55, .6), 'panel': ((.19, .185, .15), .45, .3, .55, .14, .6), 'metal': ((.35, .35, .34), .35, 1, .4, .1, .6), 'mat': ((.050, .047, .040), .9, 0, .7, .3, 1.), 'wood': ((.185, .175, .150), .9, 0, .9, .5, .8)}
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
    cab = s == 'Cab'; low = step(-hgt, *((-1.62, -1.38) if cab else (-1.45, -.45))) * (.6 if s == 'Gear' else 1); lie = step(up, .55, .95) * (.45 + .30 * cloud + .18 * blot); dust = np.clip((low * (.42 + .11 * blot) + lie * .34) * (1 - .5 * edge), 0, .75)      # on what faces up, and low down
    planks = K('wood'); worn = np.where(planks, np.maximum(worn, step(blot * .6 + grit * .45 + cloud * .5, -.4, 1.8) * .7), worn); dirt = np.where(planks, np.clip(dirt + .20 + .12 * cloud + .06 * blot, 0, .8), dirt)      # the bed's floor: scuffed by boots and boxes
    col = np.dstack([L(0), L(1), L(2)]) * (1 + .085 * cloud + .05 * blot + .035 * grit)[..., None]; rough = L(3) + .05 * cloud + .05 * blot + .03 * grit; metal = L(4)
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
    calm = step(recess, .18, .85) * .5 * np.where(paint, .8, L(12)); film = np.clip((low * .42 + step(up, .55, .95) * .15) * (1 - .5 * edge), 0, .75)      # dirt and dust without their noise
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


os.makedirs(OUT, exist_ok=True)
for t in TODO: paint() if t == 'Paint' else dials() if t == 'Dials' else wreck() if t == 'Wreck' else surface(t)
