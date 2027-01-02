"""Take the pictures for the guide and the Workshop page in the running game.
Before: tools/workbench.py start, tool open worlds/GameMaster/GM_Arland.ent, tool play. Make the World Editor window large: a picture has the size of its view. Its shape does not matter.
Run: python model/game_pictures.py [name ...]      without names: all; a truck like KAT1_7t: its preview. Needs Pillow"""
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
NAMES = [a for a in sys.argv[1:] if a.startswith("KAT1_")]      # previews of these trucks only
ONLY = [a for a in sys.argv[1:] if a not in NAMES] or ["previews"] * bool(NAMES)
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
    t("clear", "", 0.5)      # also what an earlier run has left standing here
    for _ in range(30):      # right after "tool play" the world is still loading
        r = t("spawn", f"{guid}{PREFABS}{name}.et {place}", 0.5)
        if "spawned" in r:
            break
        time.sleep(1)
    else:
        sys.exit(f"{name}: {r}")
    print(name, r)
    t("user", "-12 0 -25"); t("gm", "KAT1", 0 if OPEN else 8); OPEN.append(name)      # the first time its camera flies in and ignores ours
    t("drive", "1 0 0 1", 3)      # wakes the truck, so that it stands on its wheels
    for seat in crew:
        t("crew", str(seat), 1.5)


def act(name):
    line = next(x for x in t("actions").splitlines() if f"'{name}" in x and "shown true allowed true" in x)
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


def shot(name, cam=None, shape=16 / 9):
    """cam: x y z  tx ty tz  height of the picture in degrees. That is meant for a wide view: a narrow one, or a narrow shape to cut out, gets a larger angle, so that the same section fits its width"""
    if cam:
        if not VIEW:
            VIEW.extend(grab("size").size)
        *place, angle = cam.split()
        more = 16 / 9 / min(shape, VIEW[0] / VIEW[1])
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


def gun():
    """The gunner while he reloads. That takes its time only with the key of a player"""
    truck("KAT1_5t_MG3"); first_person(2)
    t("input", "TurretReload 1 0.3"); t("gm", "KAT1")      # its camera is free, that of the gunner is not
    t("cam", "-1.75 3.75 3.75 -0.05 3.28 3.1 32", 3.6)
    guide("mg3-reload", grab("mg3-reload"))


def flags():
    """Blue on every vehicle of a convoy, green on the last"""
    for name, colour, action in (("KAT1_5t_canvas", "blue", "Put up blue flag"), ("KAT1_7t_canvas", "green", "Put up green flag")):
        truck(name)
        act(action)      # on foot
        t("crew", "0", 5)      # time for the fine textures
        guide(f"flag-{colour}", shot(f"flag-{colour}", "-5.2 2.3 7.6 -0.5 1.65 2.4 30"))


def covers():
    truck("KAT1_5t_canvas"); t("covers", "1", 6)      # time for the fine textures
    guide("window-covers", shot("window-covers", "-5.4 2.3 8.4 -0.5 1.6 2.0 28"))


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
    shop("10_tanker", shot("tanker-front", "-7.6 4.4 8.6 0 1.7 -1.1 31"))
    guide("tanker", shot("tanker", "-7.4 4.6 -9.6 -0.3 1.6 -1.2 40"))      # tanks and pump
    truck("KAT1_7t_tanker", crew=(0,))
    guide("tanker-7t", shot("tanker-7t", "-7.2 4.4 -8.4 -0.2 1.6 -0.9 36"))
    truck("KAT1_7t")
    guide("winch", shot("winch", "2.0 1.35 5.7 0.45 0.92 3.6 34"))


def mines():
    """Mine layer at work, its operator on the trailer"""
    truck("KAT1_MiV_85", place="2967.8 1661.6 200")
    guid = re.search(r"\{[0-9A-F]{16}\}", (wb.ROOT / f"{PREFABS}KAT1_7t_canvas_mines.et.meta").read_text()).group(0)
    print(t("spawn", f"{guid}{PREFABS}KAT1_7t_canvas_mines.et 2965.1 1654.1 200 keep", 2))
    t("user", "2966.5 1659.5", 1.5)
    act("Couple trailer")
    t("user", "2965 1662.4", 1)
    t("pick", "2967.8 1662")
    print(t("seat", "in 1 0", 6))
    act("Lay on the surface")
    act("Start laying")
    # drive with an empty seat: a seated driver shifts to neutral against "drive", and the truck rolls back into the trailer
    t("pick", "2965.1 1654.1")
    trailer = lambda: [float(v) for v in re.search(r"at <([-\d.]+), [-\d.]+, ([-\d.]+)>", t("trailer")).groups()]
    start, end = trailer(), time.time() + 20
    t("drive", "2 .5 0 0")
    while math.dist(start, trailer()) < 9 and time.time() < end:      # m: some more and it stands in the bushes or at the stone wall
        time.sleep(.2)
    t("drive", "2 0 0 1", 3)
    t("rest", "park", 1)
    t("crew", "0", 1.5)
    angles = [float(re.search(r"angles <([-\d.]+)", t(what)).group(1)) for what in ("report", "trailer")]
    bend = abs((angles[0] - angles[1] + 180) % 360 - 180)
    if bend > 2:
        sys.exit(f"mine layer: the trailer stands {bend:.1f} degrees off the line of the truck")
    x, z = trailer()
    t("pick", f"{x} {z}")
    a = shot("mine-layer", "13 3.6 0.5 0 1.9 4.7 36"); guide("mine-layer", a); shop("11_mine_layer", a)
    guide("mine-layer-seat", shot("mine-layer-seat", "-1.4 3.1 -2.6 0.7 1.5 0.2 48"))


def supplies():
    truck("KAT1_7t_flatbed")
    t("supplies", "99999", 1); act("Open side board"); act("Open tailgate")
    a = shot("supplies", "6.4 4.0 -9.2 0 1.6 -1.5 33"); guide("supplies", a); shop("13_supplies", a)


def command():
    """Command post from behind, set up, and the cabin inside"""
    truck("KAT1_7t_command", place="2960 1640 20")
    t("user", "2958.5 1631.5", 1)
    act("Set up command post")
    time.sleep(4)
    act("Open cabin door")
    a = shot("command-post", "-6.4 3.4 -10.4 0 2 -2.6 42"); guide("command-post", a); shop("12_command_post", a)
    guide("command-post-inside", shot("command-post-inside", "-0.05 3.1 -4.3 0.1 2.5 -1 78"))
    t("act", [x for x in t("actions").splitlines() if "SCR_GetInUserAction" in x and "VehiclePosition_Passenger" in x][-1].split()[0], 4); t("me", "", 3)      # the operator at the monitor: LOST shows only to a player in the seat
    act("#BWAR-BMS-PowerOn"); time.sleep(6)
    guide("command-post-lost", shot("command-post-lost", "0.05 2.95 -0.85 0.84 2.55 -1.33 42"))


def repair():
    """Repair truck from behind, set up, and the workshop inside"""
    truck("KAT1_7t_repair", place="2960 1640 20")
    t("user", "2958.5 1631.5", 1)
    act("Set up workshop")
    time.sleep(4)
    act("Open cabin door")
    a = shot("repair-truck", "-6.4 3.4 -10.4 0 2 -2.6 42"); guide("repair-truck", a); shop("14_repair_truck", a)
    guide("repair-truck-inside", shot("repair-truck-inside", "-0.05 3.1 -4.3 0.1 2.5 -1 78"))


def previews():
    """Pictures for the Game Master. Run tools/build_addon.py afterwards, then tools/workbench.py import .edds"""
    out = wb.ROOT / "UI/Textures/EditorPreviews/KAT1"
    out.mkdir(parents=True, exist_ok=True)
    for file in sorted((wb.ROOT / PREFABS).glob("KAT1_*.et")):
        if file.stem.endswith("_Base") or NAMES and file.stem not in NAMES:
            continue
        truck(file.stem)
        long = 1.17 if "10t" in file.stem else 1
        loaded = "flatbed" in file.stem or file.stem in ("KAT1_10t", "KAT1_10t_MG3")
        if loaded:
            t("supplies", "99999", 1)
        # the trailer from behind, where its ploughs are; the mines through the open canvas
        if "MiV" in file.stem:
            a = shot(file.stem, "4.6 2.7 -6.4 0 1.15 0.35 31", 4 / 3)
        elif file.stem.endswith("mines"):
            a = shot(file.stem, "5.2 3.6 -9.8 0 1.5 -0.9 28", 4 / 3)
        elif file.stem.endswith("repair"):      # set up, from behind: from the front it looks like the command post
            t("post", "1", 7); act("Open cabin door")
            a = shot(file.stem, "-6.6 3.6 -10.6 0 1.75 -1.2 27", 4 / 3)
        elif loaded or "tanker" in file.stem:      # over the side boards on the load or the tanks, or it looks like the version with benches
            a = shot(file.stem, f"{6.6 * long} {5.2 * long} {8.6 * long} 0 1.45 -0.3 23", 4 / 3)
        else:
            a = shot(file.stem, f"{6.6 * long} {2.9 * long} {9.6 * long} 0 1.45 -0.3 23", 4 / 3)
        k = min(a.width / 4, a.height / 3)      # the menu draws them 4:3
        x, y = int((a.width - 4 * k) / 2), int((a.height - 3 * k) / 2)
        a.crop((x, y, x + int(4 * k), y + int(3 * k))).resize((800, 600), Image.LANCZOS).save(out / f"{file.stem}.tif", compression="tiff_lzw")


def thumbnail():
    """Square picture for the project list of the Workbench launcher"""
    truck("KAT1_5t_canvas", crew=(0, 1))
    a = shot("thumbnail", "6.5 2.6 9.5 0 1.6 -0.2 28", 1)
    k = min(a.size)
    x, y = (a.width - k) // 2, (a.height - k) // 2
    a.crop((x, y, x + k, y + k)).resize((512, 512), Image.LANCZOS).save(wb.ROOT / "thumbnail.png", optimize=True)


for scene in (types, bed, details, gun, flags, covers, cab, night, specials, mines, supplies, command, repair, previews, thumbnail):
    if not ONLY or scene.__name__ in ONLY:
        scene()
