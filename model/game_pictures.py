"""Take the pictures for the guide and the Workshop page in the running game.
Before: tools/workbench.py start, tool open worlds/GameMaster/GM_Arland.ent, tool play. Make the World Editor window large: a picture has the size of its view. Its shape does not matter.
Run: python model/game_pictures.py [name ...]      without names: all. Needs Pillow"""
import math
import re
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import workbench as wb

DOCS, SHOP = HERE.parent / "docs" / "images", HERE.parent / "workshop"
ONLY = sys.argv[1:]
PREFABS = "Prefabs/Vehicles/Wheeled/KAT1/"
PLACE = "2960 1640 200"      # x, z, direction: the front faces the sun


def t(cmd, arg="", wait=0.0):
    r = wb.tool(cmd, arg, 60)
    time.sleep(wait)
    return r


OPEN = []


def truck(name, place=PLACE, clock="14", crew=()):
    guid = re.search(r"\{[0-9A-F]{16}\}", (wb.ROOT / f"{PREFABS}{name}.et.meta").read_text()).group(0)
    t("time", clock); t("weather", "Clear")
    print(name, t("spawn", f"{guid}{PREFABS}{name}.et {place}", 0.5))
    t("user", "-12 0 -25"); t("gm", "KAT1", 0 if "opened true" in OPEN else 2); OPEN.append("opened true")
    t("drive", "1 0 0 1", 3)      # wakes the truck, so that it stands on its wheels
    for seat in crew:
        t("crew", str(seat), 1.5)


def act(name):
    line = next(x for x in t("actions").splitlines() if f"'{name}'" in x)
    t("act", line.split()[0], 4)


def grab(name):
    file = wb.PROFILE / "profile" / f"kat1_{name}.png"
    file.unlink(missing_ok=True)
    t("shot", file.stem)
    size, end = -1, time.time() + 30
    while time.time() < end:
        time.sleep(0.5)
        now = file.stat().st_size if file.exists() else -1
        if now > 0 and now == size:
            break
        size = now
    return Image.open(file).convert("RGB")


VIEW = []


def shot(name, cam=None):
    """cam: x y z  tx ty tz  height of the picture in degrees. That is meant for a wide view: a narrow one gets a larger angle, so that the same section fits its width"""
    if cam:
        if not VIEW:
            VIEW.extend(grab("size").size)
        *place, angle = cam.split()
        more = max(1, VIEW[1] / (VIEW[0] * 9 / 16))
        t("cam", " ".join(place) + f" {2 * math.degrees(math.atan(math.tan(math.radians(float(angle) / 2)) * more)):.2f}", 2)
    return grab(name)


def save(image, path, w, h, x=0.5, y=0.5):
    """Largest section with the wanted shape"""
    k = min(image.width / w, image.height / h)
    x0, y0 = int((image.width - w * k) * x), int((image.height - h * k) * y)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.crop((x0, y0, x0 + int(w * k), y0 + int(h * k))).resize((w, h), Image.LANCZOS).save(path, quality=88, optimize=True, progressive=True)
    print(path.name)


def guide(name, image, **k):
    save(image, DOCS / f"{name}.jpg", 1400, 875, **k)


def shop(name, image, **k):
    save(image, SHOP / f"{name}.jpg", 1920, 1080, **k)


def first_person(seat):
    t("crew", str(seat), 3); t("me", "", 3)
    for _ in range(3):
        OPEN.clear()
        if "false" in t("gm", "close", 2):
            break


def types():
    truck("KAT1_5t_canvas", crew=(0, 1))
    a = shot("5t", "6.5 2.6 9.5 0 1.7 -0.2 28"); guide("5t", a); shop("01_5t_canvas", a); shop("preview", a)
    save(a, DOCS / "hero.jpg", 1800, 1012)
    truck("KAT1_7t_canvas_MG3", crew=(0,))
    a = shot("7t", "-7 2.6 9.5 0 1.7 -0.4 29"); guide("7t", a); shop("02_7t_canvas_mg3", a)
    truck("KAT1_10t", crew=(0,))
    a = shot("10t", "7.5 2.8 10.5 0 1.5 -0.4 28"); guide("10t", a); shop("03_10t", a)


def bed():
    truck("KAT1_10t_troops")
    t("fill", "", 5)
    a = shot("10t-troops", "7 3.6 10 0 1.7 -0.6 29"); guide("10t-troops", a); shop("04_10t_troops", a)
    truck("KAT1_5t", place="2960 1640 20")
    a = shot("bed", "0.6 4.2 -7 0 1.9 -1 45"); guide("bed", a)
    act("Open tailgate")
    a = shot("tailgate", "2.6 2.2 -8.6 0 1.4 -3.5 40"); guide("tailgate", a); shop("05_tailgate", a)


def details():
    truck("KAT1_5t")
    guide("sign", shot("sign", "-0.9 2.2 5.6 -0.5 1.7 3.6 40"))
    act("Open roof hatch")
    guide("hatch", shot("hatch", "2.2 4.2 5 0 2.95 2.6 38"))
    act("Tape over number plate")
    guide("plate-tape", shot("plate-tape", "0.8 1.5 6.2 0 1.15 3.7 32"))
    truck("KAT1_5t_MG3")
    first = t("crew", "2", 4); print("gunner", first)
    a = shot("mg3", "3.2 3.9 6 0 3.1 2.6 38"); guide("mg3", a); shop("06_mg3", a)


def cab():
    truck("KAT1_5t_canvas")
    first_person(0)
    a = shot("driver"); guide("driver", a, y=0.8); shop("07_driver", a, y=0.8)
    t("gm", "KAT1", 3)
    a = shot("mirror", "-0.55 2.42 2.98 1.4 2.29 3.9 13"); guide("mirror", a); shop("08_mirror", a)


def night():
    truck("KAT1_5t_canvas", clock="20.4")
    print(t("lights", "SearchLight", 2)[-200:])
    a = shot("blackout", "2 1.7 -8.5 0 1.3 -3.6 35"); guide("blackout", a); shop("09_blackout_lights", a)


def specials():
    truck("KAT1_10t_tanker", crew=(0,))
    a = shot("tanker", "-7.6 4.4 8.6 0 1.7 -1.1 31"); guide("tanker", a); shop("10_tanker", a)
    truck("KAT1_7t")
    guide("winch", shot("winch", "2.0 1.35 5.7 0.45 0.92 3.6 34"))
    truck("KAT1_MiV_85", place="2962.7 1647.5 200")
    guid = re.search(r"\{[0-9A-F]{16}\}", (wb.ROOT / f"{PREFABS}KAT1_7t_canvas_mines.et.meta").read_text()).group(0)
    print(t("spawn", f"{guid}{PREFABS}KAT1_7t_canvas_mines.et {PLACE} keep", 2))
    t("user", "2961.4 1645.4", 1.5)
    act("Couple trailer")
    print(t("trailer")[:60])
    t("user", "2959.9 1648.3", 1)
    t("pick", "2962.7 1648")
    print(t("seat", "in 1 0", 6))
    a = shot("mine-layer", "6.2 3.2 -5.6 0 1.5 1.6 40"); guide("mine-layer", a); shop("11_mine_layer", a)
    guide("mine-layer-seat", shot("mine-layer-seat", "-1.4 3.1 -2.6 0.7 1.5 0.2 48"))


def previews():
    """Pictures for the Game Master. Run tools/build_addon.py afterwards, then tools/workbench.py import .edds"""
    out = wb.ROOT / "UI/Textures/EditorPreviews/KAT1"
    out.mkdir(parents=True, exist_ok=True)
    for file in sorted((wb.ROOT / PREFABS).glob("KAT1_*.et")):
        if file.stem.endswith("_Base"):
            continue
        truck(file.stem)
        long = 1.17 if "10t" in file.stem else 1
        # the trailer from behind, where its ploughs are; the mines through the open canvas
        if "MiV" in file.stem:
            a = shot(file.stem, "4.6 2.7 -6.4 0 1.15 0.35 31")
        elif file.stem.endswith("mines"):
            a = shot(file.stem, "5.2 3.6 -9.8 0 1.5 -0.9 25")
        else:
            a = shot(file.stem, f"{6.6 * long} {2.9 * long} {9.6 * long} 0 1.45 -0.3 23")
        k = min(a.width / 16, a.height / 9)
        x, y = int((a.width - 16 * k) / 2), int((a.height - 9 * k) / 2)
        a.crop((x, y, x + int(16 * k), y + int(9 * k))).resize((1024, 576), Image.LANCZOS).save(out / f"{file.stem}.tif", compression="tiff_lzw")


for scene in (types, bed, details, cab, night, specials, previews):
    if not ONLY or scene.__name__ in ONLY:
        scene()
