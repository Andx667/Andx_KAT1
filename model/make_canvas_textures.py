"""Cloth of the canvas, unrolled as canvas.py lays it on the sheet: KAT1_Canvas_BCR plain olive, KAT1_Canvas_Camo_BCR with the camouflage. Needs numpy and Pillow. Run: python model/make_canvas_textures.py
Traced by hand: right side refs/ulrich/canvas_70, left refs/ulrich7/010, rear refs/ulrich/canvas_47. The middle of the roof and the front are guesses"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import canvas as C
N, F = 2048, 'float32'; PM = N / C.SHEET; ARCH = C.lengths()[-1]; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'KAT1', 'Data')
fx, fy = np.fft.fftfreq(N, 1 / N)[:, None], np.fft.rfftfreq(N, 1 / N)[None]


def noise(seed, lo, hi, p=0., sx=1., sy=1.):
    """seamless noise with lo..hi waves over the sheet; sx, sy stretch it to folds"""
    r = np.hypot(fx * sy, fy * sx); f = np.where(r > 0, r, 1); n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N))) * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (r > 0), s=(N, N)); return ((n - n.mean()) / n.std()).astype(F)


# places on the photos -> metres on the sheet. Sides: length, height; above the fold of the roof the photos look flat over the cloth, so it is stretched to the crown
right = lambda x, y: (C.MAIN[0] + np.interp(y, (35, 100, 290), (2.05, .80, 0)), C.MAIN[1] + (x - 105) / 1190 * C.LONG)
left = lambda x, y: (C.MAIN[0] + ARCH - np.interp(y, (650, 715, 910), (2.05, .80, 0)), C.MAIN[1] + (1325 - x) / 1265 * C.LONG)
rear = lambda x, y: (C.REAR[0] + (3.47 - (y - 30) / 290) - C.LOW, C.REAR[1] + (x - 442) / 322 + 1.25)
roof = lambda s, y: (C.MAIN[0] + s, C.MAIN[1] + y); front = lambda x, z: (C.FRONT[0] + z - C.LOW, C.FRONT[1] + x + 1.25)
SHAPES = [
    (right, 'B', [(60, 105), (60, 180), (160, 205), (245, 185), (255, 270), (340, 275), (385, 330), (490, 330), (497, 215), (480, 180), (400, 185), (380, 150), (370, 105), (410, 45), (330, 50), (200, 70)]),
    (right, 'N', [(370, 105), (410, 45), (500, 42), (480, 90), (470, 130), (470, 180), (400, 183), (380, 150)]), (right, 'N', [(200, 68), (225, 36), (340, 38), (330, 50)]),
    (right, 'B', [(530, 105), (540, 180), (575, 215), (610, 285), (640, 275), (650, 240), (730, 232), (780, 242), (782, 228), (745, 200), (750, 170), (830, 140), (830, 80), (780, 70), (700, 70), (650, 40), (545, 40), (560, 70)]),
    (right, 'N', [(980, 110), (940, 75), (1000, 50), (1140, 48), (1110, 85), (1145, 120), (1170, 190), (1105, 215), (1060, 185), (1010, 150)]),
    (right, 'B', [(1110, 85), (1140, 48), (1340, 45), (1340, 240), (1240, 295), (1150, 340), (940, 340), (850, 290), (850, 262), (880, 240), (900, 235), (915, 270), (930, 290), (980, 285), (1030, 255), (1090, 250), (1105, 215), (1170, 190), (1145, 120)]),
    (left, 'B', [(20, 890), (20, 765), (120, 765), (150, 795), (175, 790), (190, 720), (175, 690), (350, 690), (370, 660), (540, 665), (620, 690), (680, 725), (700, 770), (730, 830), (820, 885), (825, 950), (750, 950), (740, 890), (650, 880), (590, 845), (560, 800), (545, 720), (480, 705), (410, 712), (395, 790), (350, 830), (270, 850), (180, 865), (100, 870)]),
    (left, 'N', [(20, 765), (20, 690), (185, 685), (190, 730), (175, 790), (150, 790), (120, 765)]), (left, 'N', [(475, 950), (480, 880), (540, 855), (595, 865), (605, 900), (600, 950)]),
    (left, 'B', [(840, 680), (1000, 690), (1130, 700), (1230, 722), (1290, 725), (1370, 760), (1370, 810), (1260, 830), (1225, 880), (1090, 890), (1080, 950), (940, 950), (940, 890), (980, 840), (1040, 830), (1095, 830), (1098, 750), (1060, 735), (980, 730), (960, 720), (890, 705)]),
    (left, 'N', [(975, 735), (1095, 745), (1095, 830), (1030, 822), (1000, 780), (985, 770)]),
    (roof, 'B', [(1.9, .15), (1.9, 1.15), (2.3, 1.30), (2.7, 1.75), (2.75, .70), (2.3, .30)]), (roof, 'B', [(1.9, 1.95), (1.9, 2.55), (2.35, 3.05), (2.7, 3.85), (2.75, 2.95), (2.3, 2.40)]), (roof, 'N', [(1.8, 3.75), (1.8, 4.40), (2.3, 4.55), (2.6, 4.35), (2.4, 3.95)]),
    (rear, 'B', [(0, 220), (0, 100), (180, 60), (290, 70), (350, 105), (460, 130), (465, 250), (470, 330), (500, 375), (560, 345), (620, 330), (615, 180), (665, 90), (760, 60), (900, 120), (900, 305), (750, 320), (690, 390), (660, 480), (160, 480), (165, 380), (210, 358), (270, 362), (310, 390), (340, 395), (335, 350), (370, 310), (320, 260), (295, 210), (230, 215), (150, 205)]),
    (rear, 'N', [(470, 40), (480, 0), (680, 0), (680, 75), (610, 195), (560, 160), (530, 110)]),
    (front, 'B', [(-1.3, 2.9), (-.7, 3.2), (-.2, 2.9), (-.4, 2.4), (-.9, 2.3), (-1.3, 2.5)]), (front, 'B', [(.3, 3.6), (.9, 3.6), (1.3, 2.9), (1.0, 2.2), (.6, 2.4), (.5, 3.0)]), (front, 'N', [(-.1, 1.9), (.4, 1.9), (.5, 2.5), (.1, 2.7)])]


def mask(colour):
    im = Image.new('L', (N, N)); boxes = ((C.MAIN, ARCH, C.LONG), (C.REAR, 1.55, 2.5), (C.FRONT, 1.55, 2.5))
    for (x0, y0), w, h in boxes:      # every piece for itself, so that nothing runs over to its neighbour
        t = Image.new('L', (N, N)); q = ImageDraw.Draw(t); own = {C.MAIN: (right, left, roof), C.REAR: (rear,), C.FRONT: (front,)}[x0, y0]
        for at, c, p in SHAPES:
            if at in own: q.polygon([(u * PM, N - v * PM) for u, v in (at(*k) for k in p)], fill=255 if c == colour else 0)
        b = tuple(int(k) for k in ((x0 - .04) * PM, N - (y0 + h + .04) * PM, (x0 + w + .04) * PM, N - (y0 - .04) * PM)); im.paste(t.crop(b), b[:2])
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * PM)), F) / 255; return np.clip((m - .5 + noise(5, 10, 60, 1.) * .04) / .20 + .5, 0, 1)


def save(name, rgb, rough):
    a = (np.dstack([rgb, rough]) * 255).round().clip(0, 255).astype('uint8'); Image.fromarray(a, 'RGBA').save(os.path.join(OUT, f'KAT1_{name}.tif'), compression='tiff_lzw')


step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
v, u = np.meshgrid((N - .5 - np.arange(N)) / PM, (np.arange(N) + .5) / PM, indexing='ij'); s, y = u - C.MAIN[0], v - C.MAIN[1]; main = (u < 4.75).astype(F); side = np.minimum(s, ARCH - s); high = u - C.REAR[0]
cloud, blot, weave = noise(1, 1, 12, 1.), noise(2, 10, 80, .8), noise(3, 300, 900); folds = noise(4, 4, 60, .8, 6, 1) * main + noise(6, 4, 60, .8, 1, 6) * (1 - main)
dirt = np.clip(np.where(main > 0, step(-side, -.40, -.02) * .22, step(-high, -.40, -.05) * .16) * (1 + .3 * blot) + .03 * cloud, 0, .45); rub = np.zeros((N, N), F)
for i in range(5): rub = np.maximum(rub, np.exp(-((y - .08 - i * (C.LONG - .19) / 4) / .022) ** 2))      # over the bows
rub = rub * main * step(side, .55, .80) * np.clip(.45 + .35 * blot, 0, 1)
light = 1 + .07 * cloud + .05 * blot + .05 * folds + .05 * weave
black, brown = mask('B'), mask('N'); brown = brown * (1 - black); lin = lambda *c: ((np.array(c, F) / 255 + .055) / 1.055)[None, None] ** 2.4; camo = np.broadcast_to(lin(64, 71, 52), (N, N, 3)).copy()
for m, c in ((brown, (82, 66, 55)), (black, (42, 42, 42))): camo += (lin(*c) - camo) * m[..., None]
for name, col in (('Canvas_BCR', np.broadcast_to(np.array([.066, .066, .044], F), (N, N, 3))), ('Canvas_Camo_BCR', camo)):
    c = col * light[..., None]; c = c + (np.array([.105, .105, .08], F) - c) * (rub * .5)[..., None]; c = c + (np.array([.085, .072, .052], F) - c) * dirt[..., None]; save(name, srgb(c), np.clip(.88 + .03 * cloud + .04 * dirt, 0, 1))
print('CANVAS black %.2f brown %.2f arch %.2f m' % (black.mean(), brown.mean(), ARCH))
