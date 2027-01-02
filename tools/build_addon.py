"""Write materials, import settings, animations and prefabs of the KAT1.

Usage: python tools/build_addon.py      after model/export_kat1.py, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
"""
import ast
import re
import sys

from enf import A, CARGO_IDS, CORE, I, MAN, MATERIAL, P, PILOT_IDS, REPO, ROOT, animation, context, door_actions, emat, game_action, guid, indent, meta, model, nl, prefab, proc, ref, seat_actions, write, written

FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod
CREW = '"{F75723B07DC7667B}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"'
RADIUS = MAN["wheel"]["radius"]


class Truck:
    """what differs between the types. key: start of the names of its models; load: kg on one wheel of each axle, without the wheel; spring = load / travel down, dampers about a quarter of critical"""
    def __init__(self, key, name, axles, **data):
        self.__dict__.update(data, key=key, name=name, axles=axles, body=MAN[key + "_Body"])

    def part(self, name):
        """name of a model: its own, or the one of the 5 t"""
        return f"{self.key}_{name}" if f"{self.key}_{name}" in MAN else "KAT1_" + name


# 5 t: 188 kW from the source; 7 t: 320 PS from the source, whose 253 kW do not fit to it (taken as 235). Speeds of the engine, torque and ratios are estimates: 90 km/h at 2650 rpm in the last gear. Mass with crew and fuel, sources 9.15 to 9.6 t and 11.3 to 11.7 t
TRUCKS = [Truck("KAT1", "KAT1 5 t", MAN["wheel"]["axles"], base="KAT1_Base", file="KAT1_5t", mass=9600, kw=188, torque=820, inertia=1.9, clutch=1800, spring=(210, 151), damper=((9500, 14000), (7500, 11000)), sway=(12000, 8000), share=(0.5, 0.5), plate=-3.53, length=8.6, fuel=45),
          Truck("KAT1_7t", "KAT1 7 t", MAN["7t"]["axles"], base="KAT1_7t_Base", file="KAT1_7t", mass=11750, kw=235, torque=1080, inertia=2.2, clutch=2400, spring=(209, 113, 113), damper=((9500, 14000), (5600, 8200), (5600, 8200)), sway=(12000, 6000, 6000), share=(0.4, 0.3, 0.3), plate=-3.77, length=9.2, fuel=55),
          Truck("KAT1_10t", "KAT1 10 t", MAN["10t"]["axles"], base="KAT1_10t_Base", file="KAT1_10t", mass=14200, kw=235, torque=1080, inertia=2.2, clutch=2400, spring=(144, 144, 115, 115), damper=((7150, 10500), (7150, 10500), (5700, 8400), (5700, 8400)), sway=(7000, 7000, 6000, 6000), share=(0.25,) * 4, plate=-5.718, length=10.7, fuel=72)]
CLASS = {"KAT1": 15, "KAT1_7t": 20, "KAT1_10t": 25}      # load class for bridges, read from the photos
HITCH = {"KAT1": -4.28, "KAT1_7t": -4.88, "KAT1_10t": -6.38}      # behind the pin of the coupling (Tow_Hook_Rear), where the eye of a trailer lies
MAX_TRAILER = 20000      # kg with brakes, source for the 5 t in model/PLAN.md; 7 t and 10 t taken as the same
STEER = {"KAT1_10t": (33, 24)}      # degrees of the steered axles. 10 t: the second one turns less, so that both roll around the same point: its distance to the middle of the rear axles is 4.37 m against 6.30 m


# ---------------------------------------------------------------- pictures for the Game Master, taken by model/game_pictures.py
PREVIEWS = "UI/Textures/EditorPreviews/KAT1"
PREVIEW = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435", "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}      # the game's settings for these pictures: sRGB, otherwise the menu shows them too bright. It draws them 4:3
for tif in sorted((ROOT / PREVIEWS).glob("*.tif")):
    meta(f"{PREVIEWS}/{tif.stem}.edds", "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf"' for p, g in PREVIEW.items()})

# ---------------------------------------------------------------- textures of model/make_textures.py
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").rglob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind == "BCR" else ({}, "")
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()})


# ---------------------------------------------------------------- materials. Every part has its own place on a sheet, the second UV set (model/bake_surface.py): Truck = frame and drive, Bed = bed and tank, Gear = wheels, canvas, benches; Gun = MG3 and its ring
def tex(name):
    return ref(f"{A}/Data/{name}.edds")


SHARED = {"steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
          "rubber": ("{B141E00CC94C086A}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_BCR.edds", "{89995B9E103B5AF4}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_NMO.edds")}      # textures of the game


def surface(sheet, seed, base, dirt, mud, rough, over, tint, **more):
    """Material with baked edges, recesses, wear and dirt, as on the Fennek. base = colour and normal/metal texture of layer 1, over = (layer, kind, colour, tiles over the sheet, roughness, metalness, strength of its grain)"""
    size = MAN["sheets"][sheet]
    uv = lambda key, scale: f'MatUVTransform "{{{guid(seed + sheet + key)}}}" {{\n  TilingU {scale:g}\n  TilingV {scale:g}\n }}'
    out = dict(DisablePriorityProbes=1, Color_1="1 1 1 1", BCR_1=tex(base[0]), NMO_1=tex(base[1]), Roughness_1=rough, UVSrcGlobalMaps='"UV set 2"', UVSrcGlobNormal='"UV set 2"', GlobalNMOMap=tex(f"KAT1_{sheet}_NMO"), VFXMap=tex(f"KAT1_{sheet}_VFX"), MaskMap=tex(f"KAT1_{sheet}_MASK"))
    out.update(more)
    if tint:
        out["GlobalMCRMap"] = tex(f"KAT1_{sheet}_MCR")
    i, kind, colour, scale, ro, metal, grain = over
    out.update({f"Enabled_{i}": 1, f"Color_{i}": colour + " 1", f"BCR_{i}": f'"{SHARED[kind][0]}"', f"NMO_{i}": f'"{SHARED[kind][1]}"', f"UVTransform_{i}": uv(f"layer{i}", scale), f"Roughness_{i}": ro, f"Metalness_{i}": metal, f"DetNormal_{i}": grain})
    out.update(UVSrcDirt='"UV set 2"', DirtOpacity=dirt, DirtLayerSharpness=0.8, DirtColor="0.16 0.135 0.1 1", DirtRoughness=1.6,
               DirtBCRMap='"{366028E90066FC57}Assets/_SharedData/Dirt/ST_Dirt_Sand_BCR.edds"', DirtMaskMap='"{B62129F4BA24B2EA}Assets/_SharedData/DetailMask/ST_Concrete_04_Mask1.edds"', DirtUVTransform=uv("dirt", round(0.7 * size, 2)),
               UVSrcMud='"UV set 2"', MudOpacity=mud, MudColor="0.11 0.098 0.08 1", MudRoughness=2, MudMetalness=0,
               MudBCRMap='"{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"', MudNMOMap='"{96EF3CD8C8E643BA}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"', MudMaskMap='"{816ABEBED1A52FF3}Assets/_SharedData/DetailMask/ST_Mud_01_Mask.edds"', MudUVTransform=uv("mud", round(0.8 * size, 2)))
    return out


for s in ("Truck", "Bed", "Front", "Truck7", "Bed7", "Truck10", "Bed10", "Trailer", "Shelter", "Post", "Workshop", "Gear", "Gun"):
    wet, dry = ((0.04, 0.04), (0.05, 0.05)) if s == "Gun" else ((0.05, 0.12), (0.2, 0.25))      # dirt and mud, the same on plain colours: the crew keeps its gun clean
    MATERIAL["Paint_" + s] = emat("Paint_" + s, "MatPBRMulti", **surface(s, "paint", ("KAT1_Shelter_Camo_BCR" if s == "Shelter" else "KAT1_Paint_Flecktarn_BCR", "KAT1_Paint_NMO"), *wet, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True))
    MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"KAT1_{s}_BCR", f"KAT1_{s}_Metal_NMO"), *dry, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False))
CABIN = dict(DisableInteriorProbes=0, DisablePriorityProbes=0)      # lit by the probe of the cabin, needs BOXVOL_Cabin in the model
MATERIAL["Paint_Cab"] = emat("Paint_Cab", "MatPBRMulti", **surface("Cab", "paint", ("KAT1_Paint_Flecktarn_BCR", "KAT1_Paint_NMO"), 0.04, 0.02, 1.2, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True, **CABIN))
MATERIAL["Parts_Cab"] = emat("Parts_Cab", "MatPBRMulti", **surface("Cab", "parts", ("KAT1_Cab_BCR", "KAT1_Cab_Metal_NMO"), 0.06, 0.03, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"]["Cab"], 1.2, 0, 0.25), False, **CABIN))
MATERIAL["Dials"] = emat("Dials", **CABIN, BCRMap=tex("KAT1_Dials_BCR"))
MATERIAL["Dials_Glow"] = emat("Dials_Glow", **CABIN, BCRMap=tex("KAT1_Dials_BCR"), EmissiveMap=tex("KAT1_Dials_EM"), Emissive="1 1 1 0", EmissiveLV=0.5, EmissiveAbsoluteLV=0)
MATERIAL["Radio"] = emat("Radio", BCRMap=tex("KAT1_Radio_BCR"), EmissiveMap=tex("KAT1_Radio_EM"), Emissive="1 1 1 0", EmissiveLV=2, EmissiveAbsoluteLV=0)      # fronts of the sets in the cabin: displays, screen and lamps glow
MATERIAL["Screen_LOST"] = emat("Screen_Off", Color="0.004 0.004 0.004 1", RoughnessScale=0.2, MetalnessScale=0)      # the prefab puts the live picture of the Bundeswehr Mod on it
MATERIAL["Mirror"] = emat("Mirror", "MatCommon", Color="0.9 0.9 0.9 1", CastShadow=0, ReceiveShadow=0, NoDecals=1, CrossFade=0, AlbedoMap='"$rendertarget"', DisablePrexposure=0, DisableEmptyRTRender=1)      # live picture, see Andx_CoreMirrorsComponent
MIRROR_VIEW = emat("Mirror_View", "HDREffect", TargetBrightness=0.18, SpeedDarkToBright=20, SpeedBrightToDark=20, ToneMapping="Linear", HDR=0, BloomIntensity=0, Vignette=0)      # leaves the picture unexposed: the eye behind the wheel exposes it together with everything else
MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("KAT1_Wreck_BCR"), NMOMap=tex("KAT1_Paint_NMO"))
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
MATERIAL["Number_Plate"] = emat("Number_Plate", BCRMap=tex("KAT1_Plate_BCR"))      # everything but the digits
TAPED = emat("Number_Plate_Taped", BCRMap=tex("KAT1_Plate_Tape_BCR"), NMOMap=tex("KAT1_Plate_Tape_NMO"))
# characters and symbols: one mask each, coloured by the material. White and dark for the sign, black digits for the plates; the vehicle's marking component assigns them
SIGN = {}
for t in sorted((ROOT / A / "Data/Signs").glob("*_A.tif")):
    key = t.stem[:-2]
    for suffix, colour in (("", "0.31 0.34 0.35"), ("_Dark", "0.006 0.006 0.006")):
        if not suffix or not key.endswith(("Blank", "None")):
            SIGN[key + suffix] = emat(key + suffix, folder="Data/Signs", Color=colour + " 1", OpacityMap=tex("Signs/" + t.stem), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
if len(SIGN) < 60:
    sys.exit("Sign textures missing: run model/make_sign_textures.py first")
SIGN.update({f"Plate_{i}": SIGN[f"Sign_{i}_Dark"] for i in range(10)}, Plate_Blank=SIGN["Sign_Blank"])
MATERIAL.update({f"Plate_Digit{i + 1}": SIGN["Plate_" + c] for i, c in enumerate("201955")}, Sign_Symbol=SIGN["Symbol_Transport"], Sign_Echelon=SIGN["Echelon_Company"], Sign_Left1=SIGN["Sign_Blank"], Sign_Left2=SIGN["Sign_2"], Sign_Right1=SIGN["Sign_7"], Sign_Right2=SIGN["Sign_Blank"], Sign_Right3=SIGN["Sign_Blank"])
RULE = "\t//" + "-" * 96
write("Scripts/Game/Andx_KAT1/Andx_KAT1SignTable.c", f"""// Written by tools/build_addon.py
//! Material of every character and symbol on the plates and signs
class Andx_KAT1SignTable
{{
	protected static ref map<string, ResourceName> s_mMaterials;

{RULE}
	static ResourceName Get(string key)
	{{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}}

{RULE}
	protected static void Fill()
	{{
		s_mMaterials = new map<string, ResourceName>();
""" + "".join(f"\t\ts_mMaterials.Insert(\"{k}\", {ref(p)});\n" for k, p in SIGN.items()) + "\t}\n}")
MATERIAL.update({f"Load_Class_{c}": SIGN[f"Class_{c}"] for c in CLASS.values()})
MATERIAL.update({f"Text_Tank{i}": SIGN[f"Text_Tank{i}"] for i in (1, 2, 3)}, Placards=emat("Placards", BCRMap=tex("KAT1_Placards_BCR")))      # tanker
LAMP = {n: emat(n, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2, **(dict(Sort="translucent", BlendMode="AlphaBlend", AlphaMul=0.12, CastShadow=0) if n == "Lamp_White" else {})) for n, c in (("Lamp_White", "1 0.95 0.86"), ("Lamp_Red", "1 0.05 0.04"), ("Lamp_Amber", "1 0.35 0.04"))}
CLOTHS = {n: emat(n, BCRMap=tex(f"KAT1_{n}_BCR"), MetalnessScale=0, DetailNormalPower=0.5, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f'MatUVTransform {I("weave" + n)} {{\n  TilingU 7\n  TilingV 7\n }}') for n in ("Canvas", "Canvas_Camo")}      # sheet of 6.6 m, see model/canvas.py
MATERIAL.update(Canvas=CLOTHS["Canvas"], Canvas_Inside=CLOTHS["Canvas"], Canvas_Metal=emat("Canvas_Metal", Color="0.024 0.025 0.024 1", RoughnessScale=0.65, MetalnessScale=0.2))
for n, c in (("Window_Cover", {}), ("Window_Cover_Inside", dict(Color="0.6 0.6 0.6 1", DielectricReflectance=0.01, **CABIN))):      # sheet of 2.5 m, see model/window_covers.py. The inside lies on the panes and is lit by the cab
    MATERIAL[n] = emat(n, **c, BCRMap=tex("KAT1_Window_Cover_BCR"), NMOMap=tex("KAT1_Window_Cover_NMO"), DetailNormalPower=0.3, DetailNormalMap='"{61DE3875B9DBD343}Assets/_SharedData/Fabric/ST_FabricWrinkles_1m_01_NMO.edds"', DetailNormalMapUVTransform=f'MatUVTransform {I("weave" + n)} {{\n  TilingU 3\n  TilingV 3\n }}')
MATERIAL["Flag_Pole"] = emat("Flag_Pole", Color="0.035 0.045 0.03 1", RoughnessScale=0.7, MetalnessScale=0)
XOB = {n[len("KAT1_"):]: model(n) for n in MAN if re.fullmatch(r"KAT1_(\d+t_|MiV_|Shelter_|Workshop_)?(Body|Wheel|Canvas|Benches|Mount|MG3|Hatch|Wreck|Mount_Wreck|Hook|Cable|Tank|Tank_Wreck|Mine|Load|Antennas|Ladder|Ladder_Rail|Door|Room|Flag_Pole|Flap|Flap_Up|Window_Cover_Front|Window_Cover_L|Window_Cover_R)", n)}
MATERIAL.update({n: emat(n, folder="Lights/Data", Color=c, Emissive=e + " 0", EmissiveLV=lv, EmissiveAbsoluteLV=0, RoughnessScale=0.6) for n, c, e, lv in (("Glow_Cross", "0.58 0.58 0.56 1", "1 1 1", 0.5), ("Glow_Convoy", "0.42 0.012 0.01 1", "1 0.05 0.04", 2.5))})      # blackout lights
MATERIAL.update(Lamp=LAMP["Lamp_White"], Light_Orange=LAMP["Lamp_Amber"], Light_Red=LAMP["Lamp_Red"])      # the glowing shells
LIGHTS = {n: model(n, "Lights") for n in MAN if "_Light_" in n}

# ---------------------------------------------------------------- moving parts driven by a signal: bone, kind, axis (0 right, 1 up, 2 forward), range, seconds
MOVES = {"Door_L": ("v_door_l01", "Rotation", 1, 75, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -75, 0.7),
         "Tailgate": ("v_tailgate", "Rotation", 0, 180, 1.6), "Step_L": ("v_step_l", "Rotation", 0, 90, 2.2), "Step_R": ("v_step_r", "Rotation", 0, 90, 2.2)}      # the steps follow the signal of the tailgate
TANK = 270      # litres
# needles: signals of the game, degrees per unit. Speed in km/h, fuel in litres; the oil warms up after the start, in about 15 s in spite of the 60
MOVES.update({"HatchLift": ("v_hatch_lift", "Translate", 1, 0.085, 0), "HatchTurn": ("v_hatch", "Rotation", 1, 90, 0)})      # no smoothing: Andx_KAT1HatchComponent moves the signals. The open lid comes to rest on the roof
MOVES.update({"Needle_Speed": ("v_needle_speed", "Rotation", 1, 2.25, 0), "Needle_Tank": ("v_needle_tank", "Rotation", 1, round(120 / TANK, 5), 0), "Needle_Oil": ("v_needle_oil", "Rotation", 1, 50, 60)})
SIGNAL = {"Needle_Speed": "speed", "Needle_Tank": "fuel1", "Needle_Oil": "engineOn"}
BOARDS = {b[2:].replace("board", "Board"): (b, "Rotation", 2, -180 if b[8] == "l" else 180, 1.2) for k in TRUCKS for b in k.body["bones"] if b.startswith("v_board_")}      # side boards, each with a signal of its own: KAT1_Board_l0, ...
BOARD_PROC = {v[0]: proc(n, ref(animation(n, *v, XOB["10t_Body"])), [v[0]]) for n, v in BOARDS.items()}
# trailer: support wheel down to the ground, plough and shares into it
MIV_MOVES = {"Support": ("v_support", "Translate", 1, -0.28, 2.5), "Opener": ("v_opener", "Rotation", 0, -12, 1.5), "Plough": ("v_plough", "Rotation", 0, -22, 1.5)}
MIV_PROCS = [proc(n, ref(animation(n, *v, XOB["MiV_Body"])), [v[0]]) for n, v in MIV_MOVES.items()]
PAP = {n: animation(n, *v, XOB["Body"], "Tailgate" if n.startswith("Step") else None, SIGNAL.get(n)) for n, v in MOVES.items()}
STEERING = '"{84561BB9FB6B180F}anims/proc/steering_wheel_placeholder.pap"'      # turns the wheel six times as far as the tyres
SUSPENSION, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
PROCS = [proc(s + "01", SUSPENSION, [f"v_wheel_{s}01", f"v_suspension_{s}01", f"v_rotator_{s}01"]) for s in "lr"]
roll = lambda i: [proc(f"{s}0{i}", ROLL, [f"v_wheel_{s}0{i}"]) for s in "lr"]
PROCS += roll(2) + [proc(n, ref(PAP[n]), [v[0]]) for n, v in MOVES.items()]
PROCS.append(proc("steering", STEERING, ["v_steering_wheel"]))


def procs(axles, boards):
    """10 t: the second axle steers as well"""
    second = [proc(s + "02", SUSPENSION, [f"v_wheel_{s}02", f"v_suspension_{s}02", f"v_rotator_{s}02"]) for s in "lr"]
    return (PROCS[:2] + second + PROCS[4:] if axles == 4 else PROCS) + [p for i in range(3, axles + 1) for p in roll(i)] + [BOARD_PROC[b] for b in boards]


# ---------------------------------------------------------------- parts
WHEEL = prefab("KAT1_wheel", "VehParts", f'''GenericEntity : "{{8DB4EEC64B2C8A08}}Prefabs/Vehicles/Core/VehicleWheel_base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Wheel"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_WheelHitZone Wheel : "{{47C1960CC52E85C0}}Prefabs/Vehicles/Core/Configs/HitZones/Wheel_Offroad.conf" {{
     HZDefault 1
     m_pDestructionHandler SCR_DestructionBaseHandler {I("wheel_destruction")} {{
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
 }}
}}''')
def part(burnt=""):
    """gone on the wreck, or replaced by a burnt model"""
    return f"  Andx_CorePartComponent {I('part')} {{\n" + (f"   m_sWreckModel {ref(burnt)}\n" if burnt else "") + "  }\n"


FLAP7, FLAP, CANVAS7, CANVAS, HATCH = (prefab("KAT1_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(n + "mesh")} {{
   Object {ref(XOB[n.replace("canvas", "Canvas").replace("hatch", "Hatch").replace("flap", "Flap_Up")])}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
{part()} }}
}}''') for n in ("7t_flap", "flap", "7t_canvas", "canvas", "hatch"))

# mirrors: aim (yaw, pitch, roll), vertical field of view in degrees, height of the picture in pixels, distance in metres up to which it is live, pictures per second, range of view in metres.
# Estimates, set by eye from the driver's seat. The driver cannot see into the kerb mirror: only the seat below it is near enough
MIRRORS = {"L": ("184 -8 0", 40, 640, 3, 30, 600), "R": ("176 -8 0", 40, 640, 3, 30, 600), "Kerb": ("90 -52 0", 60, 256, 1.5, 15, 60)}


def mirror(n):
    m = MAN["KAT1_Mirror_" + n]; aim, fov, high, near, fps, view = MIRRORS[n]; xyz = lambda v: f"{v[0]:g} {v[2]:g} {v[1]:g}"
    pane = prefab("KAT1_mirror_" + n, "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("mirrormesh")} {{
   Object {ref(model("KAT1_Mirror_" + n, "Mirrors"))}
  }}
  Hierarchy {I("mirrorhierarchy")} {{
  }}
 }}
}}''')
    return f'''Andx_CoreMirror {I("mirror" + n)} {{
 m_sPane {ref(pane)}
 m_vPosition {xyz(m["centre"])}
 m_vFace {xyz(m["face"])}
 m_vAim {aim}
 m_fFov {fov}
 m_vPixels {round(high * m["size"][0] / m["size"][1])} {high} 0
 m_fDistance {near}
 m_iFps {fps}
 m_fView {view}
}}'''


MIRROR_SLOTS = nl.join(mirror(n) for n in MIRRORS)
GLOW = re.compile(r"_Light_(Convoy|Dials|Warn_\w+)$")      # these only glow: no lamp to shoot out or repair
SURFACE = {n: prefab(n.replace("Light", "ES"), "Lights", f'''GenericEntity {{
 ID "@ID@"
 components {{
  ParametricMaterialInstanceComponent {I(n + "glow")} {{
   EmissiveMultiplier 0
   UseUserParamAlpha 0
   ApplyPropertiesWhenMeshChanged 1
  }}
  MeshObject {I(n + "mesh")} {{
   Object {ref(x)}
  }}
  Hierarchy {I(n + "hierarchy")} {{
  }}
{part()} }}
}}''') for n, x in LIGHTS.items() if GLOW.search(n)}
SURFACE.update({n: prefab(n.replace("Light", "ES"), "Lights", f'''GameEntity : "{{A50B7F75B249F351}}{CORE}Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(x)}
  }}
 }}
}}''') for n, x in LIGHTS.items() if not GLOW.search(n)})

# ---------------------------------------------------------------- lights
def light(key, conf, lamp, angles, sound=False):
    x, y, z = MAN[TRUCK.part("Light_" + lamp)]["centre"]
    clicks = '\n m_sLightOnEventName "SOUND_TURNSIGNAL_ON"\n m_sLightOffEventName "SOUND_TURNSIGNAL_OFF"' if sound else ""
    return f'''SCR_LightSlot {I("light" + key)} : "{conf}" {{
 LightPositionInfo EntitySlotInfo {I("lightpos" + key)} {{
  Offset {x} {z} {y}
  Angles {angles}
 }}
 ParentSurface "Light_{lamp}"{clicks}
}}'''


HEAD, HIGH, REAR, BRAKE = (f"{{{g}}}{CORE}Lights/Light_{n}.conf" for g, n in (("89853FD0B72E39A1", "Head"), ("FCCBB28A48232EE4", "HiBeam"), ("88DADCB91DCE5E4A", "Rear"), ("3F796555FD10152A", "Brake")))
HAZARD = {"L": f"{{2F2322478D3C2660}}{CORE}Lights/Light_HazardLeft.conf", "R": f"{{40762EC709F75183}}{CORE}Lights/Light_HazardRight.conf"}


DIALS, WARNING = 1, 1      # brightness on the instrument panel


def lamps():
    light_slots, surfaces = [], []
    for s, yaw in (("L", -3), ("R", 3)):
        light_slots += [light("low" + s, HEAD, "Head_" + s, f"-22 {yaw} 0"), light("high" + s, HIGH, "Head_" + s, f"-10 {yaw / 2} 0"), light("rear" + s, REAR, "Rear_" + s, "0 180 0"), light("brake" + s, BRAKE, "Rear_" + s, "0 180 0"),
                        light("indF" + s, HAZARD[s], "Indicator_F" + s, "0 0 0", s == "L"), light("indR" + s, HAZARD[s], "Indicator_R" + s, "0 180 0")]
    for n in ("Head_L", "Head_R", "Indicator_FL", "Indicator_FR", "Indicator_RL", "Indicator_RR", "Rear_L", "Rear_R"):      # light types: 2 low, 16 rear, 64 brake, 256 hazard and indicator, 512 high
        kind, on = {"Head": (514, 120), "Rear": (82, 30), "Indicator": (256, 15)}[n.split("_")[0]]
        side = f"\n LightSide {int(n.endswith('R'))}" if n.startswith("Indicator") else ""
        surfaces.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[TRUCK.part("Light_" + n)])}\n RegisterDamage 1\n LightType {kind}{side}\n EmissiveOnMultiplier {on}\n}}")
    x, y, z = MAN[TRUCK.part("Light_Convoy")]["centre"]      # a light type only counts as switched on if a light has it. This one reaches 10 cm
    light_slots.append(f'''SCR_LightSlot {I("lightconvoy")} : "{{50D459CD2CEC9DAD}}{CORE}Lights/Light_Dashboard.conf" {{
 LightType SearchLight
 LightPositionInfo EntitySlotInfo {I("lightposconvoy")} {{
  Offset {x} {z} {round(y - 0.06, 3)}
 }}
 LightPrefab "{{47E7444C0693878E}}{CORE}Lights/VehicleLight_Dashboard_small.et"
 LightRadiusOverride 0.1
 ParentSurface "Light_Convoy"
}}''')
    for n, kind, on in (("Convoy", 1024, 1), ("Dials", 1026, DIALS), ("Warn_High", 512, WARNING), ("Warn_Blink", 256, WARNING)):      # 1024 search light = blackout lights; the dials are lit with them and with the normal lights
        surfaces.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[TRUCK.part("Light_" + n)])}\n LightType {kind}\n EmissiveOnMultiplier {on}\n}}")
    return nl.join(light_slots), nl.join(surfaces)


LIGHT_ACTIONS = [      # own classes: the game offers them to the whole crew
    game_action("Andx_CoreLightsAction", "lights", f'"{{543FB4FCD60B1B36}}{CORE}Lights/UA_Lights.conf"', ["light_switch"]), game_action("Andx_CoreHighBeamAction", "highbeam", f'"{{0B4038621E89171C}}{CORE}Lights/UA_HiBeam.conf"', ["light_switch"]),
    game_action("Andx_CoreHazardAction", "hazard", f'"{{89078886B54A5AED}}{CORE}Lights/UA_Hazard.conf"', ["light_hazard"], "\n m_eLightType Hazard"),
    game_action("SCR_LightsTurnLeftUserAction", "turnleft", f'"{{C451F5D275621FB9}}{CORE}Lights/UA_TurnLeft.conf"'), game_action("SCR_LightsTurnRightUserAction", "turnright", f'"{{875343A307E854B4}}{CORE}Lights/UA_TurnRight.conf"')]

# ---------------------------------------------------------------- doors, seats, action points
SIDES = {"l01": (0, "driver_getin", -1), "r01": (1, "passenger_getin", 1)}


def door(bone):
    index, getin, side = SIDES[bone]
    return f'''CompartmentDoorInfo {I("door" + bone)} {{
 AnimDoorIndex {index}
 ContextName "door_{bone}"
{indent(door_actions(bone, [f"door_{bone}", f"door_{bone}_int"]), 1)}
 EntryPositionInfo PointInfo {I("entry" + bone)} {{
  PivotID "{getin}"
 }}
 ExitPositionInfo PointInfo {I("exit" + bone)} {{
  PivotID "{getin}"
 }}
 ExitTeleportPositionInfo PointInfo {I("exittele" + bone)} {{
  PivotID "{getin}"
 }}
 AccessibilitySettings CompartmentAccessibilityContext {I("access" + bone)} {{
  BBHalfExtents 0.4 0.5 0.005
  TraceOffset {-0.3 * side:g} 1 1
 }}
}}'''


def occupant(key):
    return f'''m_DefaultOccupantData SCR_DefaultOccupantData {I("occupant" + key)} {{
 m_sDefaultOccupantPrefab {CREW}
}}'''


def cargo(key, bone, idle, seat, label):
    return f'''CargoCompartmentSlot {key} : "{{9BD4548866DA1807}}{CORE}Configs/CargoCompartment_Base.conf" {{
{indent(seat_actions(CARGO_IDS, "door_" + bone, f"door_{bone}_int", idle), 1)}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "{idle}"
 }}
 SeatType {seat}
 DoorInfoList {{
  {SIDES[bone][0]}
 }}
 UIInfo SCR_ActionUIInfo "{{50870A10CE897250}}" {{
  Name "{label}"
 }}
 BaseCoverage 0.3
 ContextName "{idle}"
{indent(occupant(key), 1)}
}}'''


HATCH_AT = MAN["KAT1_Body"]["points"]["mount_slot"]


# ---------------------------------------------------------------- winch: Rotzler 7000H/2-58, one cable end at the front, one at the rear. The hook is an entity of its own, the cable one stretched metre
def winch_end(end, up=0):
    x, y, z = TRUCK.body["points"]["winch_" + end]
    return f"{x:.3f} {z + up:.3f} {y:.3f}"


CABLE = prefab("KAT1_cable", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("cablemesh")} {{
   Object {ref(XOB["Cable"])}
  }}
  Hierarchy {I("cablehierarchy")} {{
  }}
 }}
}}''')
HOOK = prefab("KAT1_hook", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("hookmesh")} {{
   Object {ref(XOB["Hook"])}
  }}
  Hierarchy {I("hookhierarchy")} {{
  }}
  RplComponent {I("hookrpl")} {{
  }}
  ActionsManagerComponent {I("hookactions")} {{
   ActionContexts {{
    UserActionContext {I("ctxhook")} {{
     ContextName "hook"
     Position PointInfo {I("ctxposhook")} {{
      Offset 0 0 0.2
     }}
     Radius 0.5
     Omnidirectional 1
    }}
   }}
   additionalActions {{
    Andx_CoreHookAction {I("hookaction")} {{
     ParentContextList {{
      "hook"
     }}
    }}
   }}
  }}
  Andx_CoreHookComponent {I("hookscript")} {{
   m_sCablePrefab {ref(CABLE)}
  }}
 }}
}}''')


# ---------------------------------------------------------------- convoy flag: pole of our own, cloth of the game with its wind. The sound of a flagpole is left out
FLAG = MAN["KAT1_Flag_Pole"]; FLAG_AT = FLAG["place"]; FLAG_SIZE = 0.28      # 0.56 x 0.28 m, estimate; the cloth of the game is 2 m long
POLE = prefab("KAT1_Flag_Pole", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("polemesh")} {{
   Object {ref(XOB["Flag_Pole"])}
  }}
  Hierarchy {I("polehierarchy")} {{
  }}
 }}
}}''')
CLOTH = {c: prefab(f"KAT1_Flag_{c}", "VehParts", f'''GenericEntity : "{{{g}}}Prefabs/Props/Fabric/Flags/Flag_1_2_{c}_01.et" {{
 ID "@ID@"
 components {{
  StaticSoundComponent "{{56FAB4D3F4B7889A}}" {{
   Enabled 0
  }}
 }}
}}''') for c, g in (("Blue", "9A8AE4E1D90840AC"), ("Green", "0CA57DAC081DF11A"))}

# ---------------------------------------------------------------- covers on windows and headlamps of a parked truck (model/window_covers.py). They exist only while they are fitted
COVERS = {c: prefab(f"KAT1_Window_Cover_{c}", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("covermesh")} {{
   Object {ref(XOB["Window_Cover_" + c])}
  }}
  Hierarchy {I("coverhierarchy")} {{
  }}
 }}
}}''') for c in ("Front", "L", "R")}
COVER_ACTIONS = [f'''Andx_CoreWindowCoversAction {I(f"actcovers{fit}")} {{
 ParentContextList {{
  "covers_l" "covers_r"{'' if fit else ' "covers_cab"'}
 }}
 Duration {6 if fit else 4}
 m_bFit {fit}
}}''' for fit in (1, 0)]


WINCH_AT = {"KAT1": -1.24, "KAT1_7t": -0.93, "KAT1_10t": -2.35}      # middle of the winch beside the frame, WY in model/winch.py; its lever is on the outside


def contexts():
    return [context("door_l01", "v_door_l01", "-0.1 0 -0.85", 0.7, "0 -90 0"), context("door_r01", "v_door_r01", "0.1 0 -0.85", 0.7, "0 90 0"),
                context("door_l01_int", "v_door_l01", "0.1 0.1 -0.5", 0.35, "0 90 0"), context("door_r01_int", "v_door_r01", "-0.1 0.1 -0.5", 0.35, "0 -90 0"),
                *(context(p, p, "0 0.15 0.1", 0.3) for p in ("driver_idle", "passenger_m_idle", "passenger_r_idle")),
                context("light_switch", "v_body", "-0.54 0.91 3.44", 0.05), context("light_hazard", "v_body", "-0.515 0.94 3.5", 0.05),      # In_Knob_Light and In_Knob_Hazard of the model, 7 cm apart
                context("hatch", "v_body", f"0 1.8 {HATCH_AT[1]}", 0.4), context("hatch_out", "v_body", f"0 1.95 {HATCH_AT[1]}", 0.4),
                *(context("winch_" + e, "v_body", winch_end(e, -1), 0.35) for e in ("front", "rear")), context("winch_cab", "v_body", "0.1 0.9 3.33", 0.1), context("winch_side", "v_body", f"0.9 0.02 {WINCH_AT[TRUCK.key]}", 0.5),
                context("covers_l", "v_root", "-0.95 1.8 3.75", 0.35), context("covers_r", "v_root", "0.95 1.8 3.75", 0.35), context("covers_cab", "v_root", "0 2.25 3.6", 0.35),
                context("flag", "v_root", f"{FLAG_AT[0]} 1.45 {FLAG_AT[1]}", 0.4), context("plate_front", "v_body", "0 0.22 3.68", 0.35, "0 0 0"), context("plate_rear", "v_body", f"-0.98 -0.175 {TRUCK.plate}", 0.35, "0 180 0"),
                *(context("tailgate_" + s, "v_body", f"{x} 0.62 {TRUCK.body['bones']['v_tailgate'][1]}", 0.35) for s, x in (("l", -1.1), ("r", 1.1)))]


ACTIONS = [game_action("SCR_EngineAction", "engineon", f'"{{FEEF05EC7DFE19F2}}{CORE}Configs/Actions/EngineOnAction.conf"'), game_action("SCR_EngineAction", "engineoff", f'"{{B67160046438840C}}{CORE}Configs/Actions/EngineOffAction.conf"'),
           f'''Andx_KAT1SignalAction {I("acttailgate")} {{
 ParentContextList {{
  "tailgate_l" "tailgate_r"
 }}
 m_sSignalName "KAT1_Tailgate"
 m_sTextOn "Open tailgate"
 m_sTextOff "Close tailgate"
}}''', f'''Andx_KAT1HatchAction {I("acthatch")} {{
 ParentContextList {{
  "hatch" "hatch_out"
 }}
 m_sSignalName "KAT1_Hatch"
 m_sTextOn "Open roof hatch"
 m_sTextOff "Close roof hatch"
}}''', f'''Andx_CoreBlackoutAction {I("actblackout")} {{
 ParentContextList {{
  "light_switch"
 }}
}}''', *(f'''Andx_CorePlateTapeAction {I("acttape" + str(on))} {{
 ParentContextList {{
  "plate_front" "plate_rear"
 }}
 Duration 5
 m_bTape {on}
}}''' for on in (1, 0)), *(f'''Andx_CoreFlagAction {I(f"actflag{i}")} {{
 ParentContextList {{
  "flag"
 }}
 Duration 2
 m_eFlag {f}
}}''' for i, f in enumerate(("Blue", "Green", "None"))), *COVER_ACTIONS, *(f'''Andx_KAT1WinchHookAction {I("actwinch" + e)} {{
 ParentContextList {{
  "winch_{e}"
 }}
 m_bRear {int(e == "rear")}
}}''' for e in ("front", "rear")), f'''Andx_KAT1WinchPullAction {I("actpull")} {{
 ParentContextList {{
  "winch_front" "winch_rear" "winch_side"
 }}
}}''', f'''Andx_KAT1WinchCabAction {I("actpullcab")} {{
 ParentContextList {{
  "winch_cab"
 }}
}}''']

# ---------------------------------------------------------------- benches in the bed: seats as in the game's Ural 4320, people climb in and out at the tailgate
def troops(key, model="_Benches"): return sorted((p[len("passenger_"):-len("_idle")] for p in MAN[key + model]["points"] if p.endswith("_idle")), key=lambda s: (s[0], int(s[1:])))


POSES = {"l": (2, 6, 7, 8, 9, 6, 7, 8, 9, 6), "r": (7, 9, 3, 9, 3, 8, 9, 3, 7, 9)}      # sitting poses of the Ural's seats


STAND = {"l1": "-0.5 1.68 -1.9", "r1": "0 1.68 -2.25"}      # cabin: where players stand after getting up, behind the chairs. In front of them are the desks


def get_up(text, seat):
    """Get in, get out and jump out of a seat of the cabin: our own actions"""
    head = f'CompartmentAction SCR_GetInUserAction "{{{CARGO_IDS[0]}}}" {{'
    assert head in text
    text = text.replace(head, f'''CompartmentAction Andx_KAT1CabinGetInAction {I("cabinGetIn" + seat)} {{
 UIInfo SCR_ActionUIInfo {I("cabinGetIninfo" + seat)} : "{{DE16A921564FEEE1}}Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_GetInPassenger.conf" {{
  Name "#AR-UserAction_GetIn"
  Icon "{{04EF6B438A9F69A1}}UI/Textures/UserActions/getinaction.edds"
  m_sIconName "passenger"
 }}
 Duration 0
 CanAggregate 1
 "Sort Priority" 3''')
    for kind, old in (("GetOut", CARGO_IDS[1]), ("JumpOut", CARGO_IDS[2])):
        head = f'{kind}Action SCR_{kind}Action "{{{old}}}" {{'
        assert head in text
        text = text.replace(head, f'''{kind}Action Andx_KAT1Cabin{kind}Action {I("cabin" + kind + seat)} {{
 UIInfo SCR_ActionUIInfo {I("cabin" + kind + "info" + seat)} {{
  Name "#AR-UserAction_GetOut"
  m_sIconName "getOutCommand"
 }}
 m_vStand {STAND[seat]}''')
    return text


def troop(seat, cabin=False):
    ctx, side = "passenger_" + seat, seat[0]; actions = seat_actions(CARGO_IDS, "door_rear", "door_rear_int", ctx)
    return f'''CargoCompartmentSlot Passenger_{seat} : "{{37948103A66BDE7B}}Prefabs/Vehicles/Wheeled/Ural4320/CargoCompartment_Ural4320.conf" {{
{indent(get_up(actions, seat) if cabin else actions, 1)}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "{ctx}_idle"
 }}
 SeatType {POSES[side][int(seat[1:]) - 1]}
 DoorInfoList {{
  {int(side == "l")}
 }}
 OverrideExitPositionInfo PointInfo {I("exit" + seat)} {{
  PivotID "{ctx}_idle"
  Offset 0 0 0.25
 }}
 ContextName "{ctx}"
{indent(occupant(seat), 1)}
}}'''


def rear_door(side, index, at="passenger_getin", off=""):
    return f'''CompartmentDoorInfo {I("doorrear" + side)} {{
 AnimDoorIndex {index}
 ContextName "Passenger{side.upper()}"
 EntryPositionInfo PointInfo {I("entryrear" + side)} {{
  PivotID "{at}"{off}
 }}
 ExitPositionInfo PointInfo {I("exitrear" + side)} {{
  PivotID "passenger_getout_{side}"
 }}
 ExitTeleportPositionInfo PointInfo {I("exittelerear" + side)} {{
  PivotID "passenger_getout_{side}"
 }}
 GetInAligningTeleport 1
 FakeDoor 1
 AccessibilitySettings CompartmentAccessibilityContext {I("accessrear" + side)} : "{{FB02B55D34E3C2F2}}Prefabs/Vehicles/Wheeled/Ural4320/CompartmentAccess_Ural4320_cargo.conf" {{
 }}
}}'''


def storage(where): return game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', [where], chr(10) + ' "Sort Priority" 16')


def benches(key, model="_Benches", name="_benches", door="0 0 0", store=True, more=""):
    seats = troops(key, model); inside = model == "_Room"; beside = lambda s: (f"passenger_{s}1_idle", nl + "  Offset 0 0 0.25") if inside else ()      # where they start to sit down
    return prefab(key + name, "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB[(key + model)[5:]])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   DoorInfoList {{
{indent(rear_door("r", 2, *beside("r")), 4)}
{indent(rear_door("l", 3, *beside("l")), 4)}
   }}
   CompartmentSlots {{
{indent(nl.join(troop(s, inside) for s in seats), 4)}
   }}
  }}
  ActionsManagerComponent "{{2CD4A765B4482F53}}" {{
   ActionContexts {{
{indent(nl.join([context("door_rear", "door_rear", door, 0.8 if inside else 0.6, "0 180 0"), context("door_rear_int", "door_rear", "0 0.4 0.2", 0.6), *(context("passenger_" + s, f"passenger_{s}_idle", *(("0 0.15 0", 0.5) if inside else ("0 0.05 0", 0.3))) for s in seats)]), 4)}
   }}
   additionalActions {{
{indent(storage("door_rear"), 4) if store else ""}
   }}
  }}
{part()}{more}  VehicleAnimationComponent "{{50B812962B17E60B}}" {{
   AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
   AnimInstance "{{20E1A6B9A07E4CFD}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_vehicle.asi"
   StartNode "VehicleMasterControl"
   AnimInjection AnimationAttachmentInfo "{{50B812961A339FD2}}" {{
    AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
    AnimInstance "{{D8F84469B3F2854B}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_player.asi"
   }}
  }}
 }}
}}''')

BENCHES = {k.key: benches(k.key) for k in TRUCKS}

# ---------------------------------------------------------------- wheels and axles. Axles must use the engine's own IDs for the first two, or the empty default ones stop the simulation
AXLE_IDS = "4D8B26DF957A8E1C", "4D8B26DF8CF2F3D8", guid("axle3"), guid("axle4")


def wheel(side, i):
    n = f"{side}0{i}"
    return f'''SCR_WheelSlotInfo Wheel_{n} {{
 PivotID "v_wheel_{n.lower()}"{nl + " Angles 0 180 0" if side == "L" else ""}
 MergePhysics 1
 Prefab {ref(WHEEL)}
 DisablePhysicsInteraction 1
 RegisterDamage 1
 m_iWheelIndex {2 * (i - 1) + (side == "R")}
}}'''


def axle(i):
    n = i + 1
    angles = STEER.get(TRUCK.key, (33,)); front, axles = i < len(angles), len(TRUCK.axles); parent = "Diff_Centre" if axles == 2 or axles == 3 and not i else "Diff_Front" if i < 2 and axles == 4 else "Diff_Rear"
    steering = f'''Steering Steering {I(f"steering{i}")} : "{{68D2AC912EAFE640}}{CORE}Configs/Steering/Steering_Hydraulic_Truck.conf" {{
  SteeringRatio 32
 }}''' if front else f'''Steering Steering {I(f"steering{i}")} : "{{2D65BD5AB26950B0}}{CORE}Configs/Steering/Steering_NonSteeringAxle.conf" {{
 }}'''
    kingpin = f'''
 KingpinAxes {{
  AxisPosition {I("kingpin" + str(n) * (i > 0))} {{
   PivotID "v_rotator_l0{n}"
  }}
 }}''' if front else ""
    # springs chosen so that the empty truck stands as in the model
    return f'''Axle "{{{AXLE_IDS[i]}}}" {{
 TorqueShare {TRUCK.share[i]}
 HasHandbrake {int(not front)}
 Differential Differential Diff_0{n} {{
  Parent "{parent}"
  Type LSD
  Ratio {FINAL_DRIVE}
  Strength 0.6
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 {steering}
 Suspension Suspension {I(f"susp{i}")} {{
  MaxSteeringAngle {angles[i] if front else 0}
  SpringRate {TRUCK.spring[i]}
  CompressionDamper {TRUCK.damper[i][0]}
  RelaxationDamper {TRUCK.damper[i][1]}
  MaxTravelUp 0.18
  MaxTravelDown 0.12
 }}
 Wheel Wheel {I(f"whl{i}")} {{
  Parent "Diff_0{n}"
  Radius {RADIUS}
  Mass 190
  BrakeTorque 11000
 }}
 Tyre Tyre {I(f"tyre{i}")} : "{{753E4702500A4043}}{CORE}Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
 }}
 Swaybar Swaybar {I(f"swaybar{i}")} {{
  Stiffness {TRUCK.sway[i]}
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}{kingpin}
}}'''


FINAL_DRIVE = 7.0
GEARS = "6.9 4.1 2.6 1.7 1.25 1"
WHEEL_SOUNDS = (("L_01", "l01", "{58B4EAD8230C865B}", "l_1"), ("R_01", "r01", "{18D4C82EFFAAFD6D}", "r_1"), ("L_02", "l02", "{C1AA53413EEBB7CB}", "l_2"), ("R_02", "r02", "{81CA71B7E24DCCFD}", "r_2"))      # only four, also on three axles, as on the game's Ural


sounds = nl.join(f'''VehicleWheelSound {n} {{
 Filename "{g}Sounds/Vehicles/_SharedData/Wheels/Vehicles_Truck_Wheel_{f}.acp"
 SoundPoint PointInfo {I("wheelsound" + n)} {{
  PivotID "v_wheel_{b}"
 }}
}}''' for n, b, g, f in WHEEL_SOUNDS)
HIT = [("SCR_EngineHitZone Engine_01", "{ECA22E4426890E42}", "Engine_Truck", "Engine"), ("SCR_GearboxHitZone Gearbox_01", "{CFC88D5376F56AF7}", "Gearbox_Truck", "Gearbox"),
       ("SCR_FuelHitZone FuelTank_01", "{D19325BDFDD31404}", "FuelTank_Truck", "FuelTank"), ("SCR_BatteryHitZone Battery_01", "{53C3DC00CBDABF76}", "Battery_Truck", "Battery")]
zones = nl.join(f'''{k} : "{g}{CORE}Configs/HitZones/{c}.conf" {{
 ColliderNames {{
  "UCX_FG_{b}"
 }}
}}''' for k, g, c, b in HIT)

def base():
    slots, (light_slots, surfaces), axles = nl.join(wheel(s, i) for i in range(1, len(TRUCK.axles) + 1) for s in "LR"), lamps(), len(TRUCK.axles)
    split = lambda name, parent, a, b: f'''Differential {name} {{
 Parent "{parent}"
 Type LSD
 Ratio 1
 Strength 0.8
 Output0 "{a}"
 Output1 "{b}"
}}'''
    centre = nl.join({2: [split("Diff_Centre", "Gearbox", "Diff_01", "Diff_02")],
                      3: [split("Diff_Centre", "Gearbox", "Diff_01", "Diff_Rear"), split("Diff_Rear", "Diff_Centre", "Diff_02", "Diff_03")],
                      4: [split("Diff_Centre", "Gearbox", "Diff_Front", "Diff_Rear"), split("Diff_Front", "Diff_Centre", "Diff_01", "Diff_02"), split("Diff_Rear", "Diff_Centre", "Diff_03", "Diff_04")]}[axles])
    return prefab(TRUCK.base, "", f'''Vehicle : "{{E03D5609EEA6E03D}}{CORE}Wheeled_Truck_Base.et" {{
 ID "@ID@"
 components {{
  SCR_VehicleSoundComponent "{{55C2E66AD4EF2CA6}}" {{
   Filenames + {{
    "{{B336B7891256DA17}}Sounds/Vehicles/Wheeled/Ural4320/Vehicles_Ural4320_Engine.acp" "{{5767E5671BFDBF00}}Sounds/Vehicles/_SharedData/Crashes/Truck/Vehicles_Crashes_Truck.acp" "{{C5C2F46ECAB7B1DB}}Sounds/Vehicles/Wheeled/M923A1/Vehicles_M923A1_Horn.acp"
   }}
   SoundPoints {{
    SoundPointInfo Engine {{
     Offset 0 1.2 1.6
    }}
    SoundPointInfo Horn {{
     Offset 0 1.2 3.5
    }}
    SoundPointInfo FuelTank {{
     Offset 1 1.2 1.4
    }}
    SoundPointInfo Supplies {{
     Offset 0 1.7 -1.8
    }}
   }}
   Wheels {{
{indent(sounds, 4)}
   }}
  }}
  BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
   LightSlots {{
{indent(light_slots, 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(surfaces, 4)}
   }}
   LightAction {{
{indent(nl.join(LIGHT_ACTIONS), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
    AnimInstance "{{D8F84469B3F2854B}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_player.asi"
   }}
  }}
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {ref(XOB[(TRUCK.key + "_Body")[5:]])}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {TRUCK.mass}
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
{indent(door("l01"), 4)}
{indent(door("r01"), 4)}
   }}
   CompartmentSlots {{
    PilotCompartmentSlot PilotCompartment {{
{indent(seat_actions(PILOT_IDS, "door_l01", "door_l01_int", "driver_idle"), 5)}
     PassengerPositionInfo EntitySlotInfo "{{A1CB25848A3D93A8}}" {{
      PivotID "driver_idle"
     }}
     DoorInfoList {{
      0
     }}
     BaseCoverage 0.3
{indent(occupant("pilot"), 5)}
    }}
{indent(cargo("Passenger_r01", "r01", "passenger_r_idle", 1, "Passenger"), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{TRUCK.name}"
    Icon "{{9EBE212C91B36BBE}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck.edds"
    m_sFaction "{FACTION}"
    m_aAuthoredLabels + {{
     VEHICLE_TRUCK CONTENT_MODDED
    }}
    m_aAutoLabels {{
     FACTION_BWAR SIZE_M
    }}
    m_aOccupantFillCompartmentTypes {{
     PILOT CARGO
    }}
   }}
  }}
  SCR_VehicleFactionAffiliationComponent "{{5882CBD9AC741CEC}}" {{
   "faction affiliation" "{FACTION}"
  }}
  SCR_MotorExhaustEffectGeneralComponent {I("exhaust")} {{
   ParticleEffect "{{E60F6CCD3E871566}}Particles/Vehicle/Vehicle_smoke_car_exhaust_normal.ptc"
   RPMSignal "engineRPM"
   ThrustSignal "engineThrust"
   MaxRPM 2650
   EffectPosition EntitySlotInfo {I("exhaustpos")} {{
    PivotID "v_fx_exhaust"
    Angles 0 180 0
   }}
  }}
  BaseFlattenGrassComponent "{{55FCDD8048D3AE17}}" {{
   ParametersCollection {{
    FlattenGrassParametersObject "{{55FCDD804A371EA5}}" {{
     SizeX 3.6
     SizeZ {TRUCK.length}
    }}
   }}
  }}
  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   Attributes SCR_ItemAttributeCollection "{{5916C58172622508}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5916C5816FDAFC22}}" {{
     Name "#AR-Inventory_Trunk"
    }}
    CustomAttributes {{
     PreviewRenderAttributes "{{5916C5816492028E}}" {{
      CameraOrbitAngles -15 -35 0
      CameraDistanceToItem 12
      CameraOffset -0.75 0 0
      FOV 40
     }}
    }}
    m_Size SLOT_3x3
    m_bStackable 0
    m_bRefundable 0
   }}
   UseCapacityCoefficient 0
   MaxCumulativeVolume 1000000
   MaxItemSize 200 200 200
   m_fMaxWeight 5000
  }}
  SCR_FuelConsumptionComponent "{{512CC5B0F07DA8F9}}" {{
   m_fFuelConsumption {TRUCK.fuel}
   m_fFuelConsumptionIdle 1.8
  }}
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     FuelType Diesel
     MaxFuel {TANK}
     m_fInitialFuelTankState {TANK * .75}
     FuelCapPosition EntitySlotInfo Fuel {{
      PivotID "v_fuel_cap"
     }}
     m_MaxFlowCapacityIn VEHICLE_MEDIUM
    }}
   }}
  }}
  SCR_WheeledDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     m_pDestructionHandler SCR_DestructionBaseHandler {I("hulldestruction")} {{
      m_sWreckModel {ref(XOB[(TRUCK.key + "_Wreck")[5:]])}
      m_iWreckDelay 1
     }}
     m_vParticleOffset 0 1.4 1.6
    }}
{indent(zones, 4)}
   }}
   m_vFrontalImpact 0 1.2 3.66
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Engine Engine Engine {{
     Inertia {TRUCK.inertia}
     MaxPower {TRUCK.kw}
     MaxTorque {TRUCK.torque}
     RpmMaxPower 2500
     RpmMaxTorque 1600
     Steepness 20
     RpmRedline 2650
     RpmMax 2850
     Output "Clutch"
    }}
    Clutch Clutch Clutch {{
     MaxClutchTorque {TRUCK.clutch}
     Output "Gearbox"
    }}
    Gearbox Gearbox Gearbox {{
     Forward {{
      {GEARS}
     }}
     Reverse 6.3
     Output "Diff_Centre"
    }}
    Differentials {{
{indent(centre, 5)}
    }}
    Axles {{
{indent(nl.join(axle(i) for i in range(axles)), 5)}
    }}
    TyreModel Pacejka2002 {I("pacejka")} : "{{3A2522678B881097}}{CORE}Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad {TRUCK.mass * 9.81 / axles / 2:.0f}
     NominalRadius {RADIUS}
    }}
   }}
  }}
  BaseVehicleNodeComponent "{{20FB66C5B2237133}}" {{
   components {{
    SCR_CarControllerComponent "{{20FB66C5BC92275B}}" {{
     AirIntakes {{
      PointInfo {I("intake")} {{
       Offset 0 2.6 1
      }}
     }}
     ThrottleCurve {{
      1800 1 2600 0.7 2850 0
     }}
     ClutchUncoupleTime 0.3
     ClutchCoupleTime 0.3
     Latency 0.6
     UpShiftRpm 2350
     DownShiftRpm 1250
    }}
   }}
  }}
  CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
   Parameters {{
{indent(nl.join(procs(axles, [b for b in TRUCK.body["bones"] if b in BOARD_PROC])), 4)}
   }}
  }}
  Andx_KAT1MarkingsComponent {I("markings")} {{
   m_sPlateNumber "201955"
   m_sTape {ref(TAPED)}
   m_sLeft "2"
   m_sRight "7"
   m_eLoadClass {CLASS[TRUCK.key]}
   m_sLoadClassSlot "Load_Class_{CLASS[TRUCK.key]}"
  }}
  Andx_CoreFlagComponent {I("flag")} {{
   m_sPole {ref(POLE)}
   m_sBlue {ref(CLOTH["Blue"])}
   m_sGreen {ref(CLOTH["Green"])}
   m_vPole {FLAG_AT[0]} 0 {FLAG_AT[1]}
   m_vCloth {FLAG_AT[0]} {FLAG["top"] - 0.14:.3f} {FLAG_AT[1]}
   m_fScale {FLAG_SIZE}
  }}
  Andx_CoreWindowCoversComponent {I("covers")} {{
   m_sFront {ref(COVERS["Front"])}
   m_sLeft {ref(COVERS["L"])}
   m_sRight {ref(COVERS["R"])}
  }}
  Andx_KAT1HatchComponent {I("hatchmoves")} {{
  }}
  Andx_CoreWinchComponent {I("winch")} {{
   m_sHookPrefab {ref(HOOK)}
   m_vFrontEnd {winch_end("front")}
   m_vRearEnd {winch_end("rear")}
   m_fCableLength 40
   m_fForceWound 49000
   m_fForceUnwound 61000
   m_fSpeed 0.4
  }}
  Andx_CoreHitchComponent {I("hitch")} {{
   m_vPosition 0 1.08 {HITCH[TRUCK.key]}
   m_fMaxMass {MAX_TRAILER}
  }}
  Andx_CoreWarningLampsComponent {I("warninglamps")} {{
   m_iBrightness {WARNING}
  }}
  Andx_CoreMirrorsComponent {I("mirrors")} {{
   m_sExposure {ref(MIRROR_VIEW)}
   m_aMirrors {{
{indent(MIRROR_SLOTS, 4)}
   }}
  }}
  Andx_CoreSignalsComponent {I("signalvalues")} {{
  }}
  Andx_CoreDoorComponent {I("doors")} {{
   m_aSignals {{
    "KAT1_Door_L" "KAT1_Door_R"
   }}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(slots, 4)}
    EntitySlotInfo Canvas {{
     PivotID "v_root"
     Prefab ""
    }}
    EntitySlotInfo Flap {{
     PivotID "v_root"
     Prefab ""
    }}
{indent(nl.join(f'''EntitySlotInfo Warn_{n} {{
 PivotID "v_root"
 Prefab {ref(SURFACE["KAT1_Light_Warn_" + n])}
}}''' for n in ("Handbrake", "Battery", "Oil", "Heat")), 4)}
    EntitySlotInfo Hatch {{
     PivotID "v_hatch"
     Prefab {ref(HATCH)}
    }}
    RegisteringComponentSlotInfo Turret {{
     PivotID "mount_slot"
     Prefab ""
     DisablePhysicsInteraction 1
     RegisterActions 1
     RegisterDamage 1
     RegisterControllers 1
     RegisterWeapons 1
     RegisterCompartments 1
    }}
    RegisteringComponentSlotInfo Cargo {{
     PivotID "v_root"
     MergePhysics 1
     Prefab {ref(BENCHES[TRUCK.key]) if axles < 4 else chr(34) * 2}
     DisablePhysicsInteraction 1
     RegisterActions 1
     RegisterDamage 1
     RegisterControllers 1
     RegisterCompartments 1
    }}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(contexts()), 4)}
   }}
   additionalActions {{
    SCR_ToggleHandbrakeAction "{{60DE778F7045386D}}" : "{{42CDFCACBE35291A}}{CORE}Configs/ToggleHandBrakeFromInsideAction.conf" {{
     m_eShownInVehicleState IN_VEHICLE_PILOT
    }}
{indent(nl.join(ACTIONS), 4)}
   }}
  }}
 }}
}}''')


BASE = {}
for TRUCK in TRUCKS:
    BASE[TRUCK.key] = base()

# ---------------------------------------------------------------- MG3 on the ring over the hatch. The ring turns with the gunner like the one of the game's HMMWV, the gunner's pose is that of the PKM on the UAZ-469: both only referenced
GROUND = -2.9      # below the ring


GUNNER_OUT = "0 0.3 0.5"      # the game offers a seated player only what they look at: below the gun, in sight while aiming level or down. At the ring alone nobody found the way out


def gunner_door(side, index, sign):
    """the gunner gets in and out beside the cab. The UAZ-469 poses know only doors 2 and 3; these have no leaf, the cab doors stay the crew's"""
    place = lambda key, y, x: f'''PointInfo {I("gunner" + key + side)} {{
  PivotID "hatch_top"
  Offset {sign * x} {y} 0
 }}'''
    return f'''CompartmentDoorInfo {I("gunnerdoor" + side)} {{
 AnimDoorIndex {index}
 EntryPositionInfo {place("entry", GROUND, 1.9)}
 ExitPositionInfo {place("exit", GROUND, 1.9)}
 ExitTeleportPositionInfo {place("tele", GROUND, 1.9)}
 FakeDoor 1
 AccessibilitySettings CompartmentAccessibilityContext {I("gunneraccess" + side)} {{
 }}
}}'''


BELT = '"{96DD0591AFDCC579}Prefabs/Weapons/Magazines/Magazine_M240_Coax/Box_762x51_M240_coax_200rnd_4Ball_1Tracer.et"'


# the belt's path as the model has it, seen from the post of the gun
_gun = (REPO / "model" / "roof_gun.py").read_text(encoding="utf-8"); _bones = MAN["KAT1_MG3"]["bones"]; _belt = _bones["w_belt_00"]
_path = ast.literal_eval(re.search(r"BELT_PATH = (\[.*?\])", _gun)[1]); ROUND_PITCH = float(re.search(r"PITCH_ROUND, ROUNDS = ([.\d]+)", _gun)[1]); AHEAD = float(re.search(r"AHEAD = ([.\d]+)", _gun)[1])      # by so much gun and gunner stand further forward than on the Unimog
BELT_PATH = " ".join(f"{round(x + _bones['w_cover'][0], 4)} {round(z + _bones['w_barrel'][2], 4)} {_belt[1]}" for x, z in _path)
TILT = " ".join(str(_bones["w_turret_vertical"][i]) for i in (0, 2, 1))


# degrees by which one shot can turn the gun: left and right, up and down. The game's mounted M60 has 0.032 0.07, its M2 0.103 0.18; the coaxial gun this one is made from has none.
# Same cartridge as the M60, but 1200 rounds a minute on a light arm. The bias lets the muzzle climb
KICK, KICK_BIAS = "0.1 0.22 0", "0 0.17 0"


def hand(side, angles):
    """the hands follow bones of the gun (HINGES in model/roof_gun.py): at grip and stock while aiming, Andx_CoreMG3Component moves them for the reload. Angles measured on the UAZ-469"""
    return f'''AnimationIKTargetInfo {I("ik" + side)} {{
 BindingName "{side}HandIKTarget"
 PositionInfo PointInfo {I("ikpos" + side)} {{
  PivotID "w_hand_{side.lower()}"
  Angles {angles}
 }}
}}'''


MG3 = prefab("KAT1_MG3", "Weapons", f'''GenericEntity : "{{D557477145C304EC}}Prefabs/Weapons/MachineGuns/M240/MG_M240_coax_base.et" {{
 ID "@ID@"
 components {{
{part()}  Andx_CoreMG3Component {I("gunparts")} {{
   m_sBeltPath "{BELT_PATH}"
   m_fRoundPitch {ROUND_PITCH}
   m_vTiltAxis {TILT}
  }}
  MeshObject "{{CFBAA4B701F95D69}}" {{
   Object {ref(XOB["MG3"])}
  }}
  ControllersManagerComponent {I("guncontrollers")} {{
  }}
  ProcAnimComponent {I("gunproc")} {{
   Parameters {{
    ProcAnimParams {I("gunaim")} {{
     ResourceName "{{F41BA441BB78161D}}anims/proc/turret.pap"
     BoneNames {{
      "w_root" "w_turret_vertical"
     }}
     SimulationDistance 1000
     AlwaysSimulateOwner 1
    }}
   }}
  }}
  TurretComponent {I("gunaimcomp")} {{
   components {{
    SightsComponent {I("gunsights")} {{
     SightsPosition PointInfo {I("gunsightspos")} {{
      PivotID "w_gun"
      Offset 0 0.1537 -0.0985
     }}
    }}
   }}
   SignalsSourceAccess SignalsSourceAccessClass {I("gunsignals")} {{
    signalsSuffix "Turret"
   }}
   AimingSpeedControls 0.1 0.1
   ikTargets {{
{indent(hand("L", "18.49 -94.04 11.36"), 4)}
{indent(hand("R", "-6.11 -90.64 -91.65"), 4)}
   }}
   TurretSpeed 100 120
   TurretAcceleration 343.77 343.77
   TurretDeceleration 687.54 687.54
  }}
  SCR_WeaponAttachmentsStorageComponent "{{51F080D5CE45A1A2}}" {{
   Attributes SCR_ItemAttributeCollection "{{51F080D5C64F12C5}}" {{
    ItemDisplayName WeaponUIInfo "{{5222CB07E1D123E9}}" {{
     Name "MG3"
     Description "7.62 mm machine gun"
    }}
   }}
  }}
  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
     components {{
      CaseEjectingEffectComponent "{{5122AAD190FCA21D}}" {{
       EffectPosition EntitySlotInfo "{{513A938439231378}}" {{
        PivotID "mount_bore"
       }}
      }}
      SCR_MuzzleEffectComponent "{{C9B3271BB22CDB68}}" {{
       EffectPosition EntitySlotInfo "{{C9B3271BB85B5D32}}" {{
        PivotID "mount_muzzle"
       }}
      }}
     }}
     MuzzleEndPositions {{
      PointInfo "{{B80A64F4B6CFB9BF}}" {{
       PivotID "mount_muzzle"
      }}
     }}
     ProjectileSpawnPositions {{
      PointInfo "{{50F64C476EC435CA}}" {{
       PivotID "mount_muzzle"
      }}
     }}
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" {{
       RoundsPerMinute 1200
      }}
     }}
     WeaponAimModifiers {{
      SCR_RecoilForceAimModifier {I("gunkick")} : "{{B6B1CBED54821D6D}}Prefabs/Weapons/Core/Configs/AimModifiers/RecoilForceAimModifier_MountedM60.conf" {{
       m_vRotationOffset {KICK}
       m_vDirectionBias {KICK_BIAS}
      }}
     }}
     MagazinePosition InventoryStorageSlot "{{B80A64F4C834E9CB}}" {{
      PivotID ""
      Enabled 1
     }}
     MagazineTemplate {BELT}
    }}
   }}
   UIInfo WeaponUIInfo "{{CC3BA6A2C42F09F4}}" {{
    Name "MG3"
    Description "7.62 mm machine gun"
    m_bShowWeaponName 1
   }}
  }}
 }}
}}''')
PKM = "Assets/Weapons/MachineGuns/workspaces/pkm_"


MOUNT = prefab("KAT1_MG3_mount", "Weapons", f'''Turret : "{{4AD877DEA242E512}}Prefabs/Weapons/Core/Turret_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51ACD09C4E0B7D16}}" {{
   Object {ref(XOB["Mount"])}
   PixelSizeScale 1
  }}
{part(XOB["Mount_Wreck"])}  SCR_DamageManagerComponent "{{51ACD09C524A7924}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Turret {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5584FE5A9F48BA15}}" {{
      m_bDeleteAfterParentDestroyed 0
     }}
    }}
   }}
  }}
  RigidBody "{{51ACD09C423F175F}}" {{
   Static 0
   Kinematic 1
  }}
  ProcAnimComponent "{{51ACD09DB14C45C0}}" {{
   Parameters {{
    ProcAnimParams {I("ringturn")} {{
     ResourceName "{{6D4CF2EAD22A4D26}}Prefabs/Vehicles/Wheeled/M998/ProcAnims/TurretHUMVEE.pap"
     BoneNames {{
      "v_turret_01" "gunner_idle"
     }}
     SimulationDistance 1000
     AlwaysSimulateOwner 1
    }}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{51ACFBB07A14CFA6}}" {{
   DoorInfoList {{
{indent(nl.join(gunner_door(*d) for d in (("l", 2, -1), ("r", 3, 1))), 4)}
   }}
   CompartmentSlots {{
    TurretCompartmentSlot TurretCompartment {{
     CompartmentAction SCR_GetInUserAction "{{5086CC2CFDD3A05A}}" {{
      ParentContextList {{
       "door_l01" "door_r01" "gunner"
      }}
      "Sort Priority" 5
     }}
     GetOutAction SCR_GetOutAction "{{509D56664FF79DDB}}" {{
      ParentContextList {{
       "gunner" "gunner_out"
      }}
      "Sort Priority" 12
     }}
     JumpOutAction SCR_JumpOutAction "{{5D0B1D47DC1C5730}}" {{
      ParentContextList {{
       "gunner"
      }}
      "Sort Priority" 12
     }}
     SwitchSeatAction SCR_SwitchSeatAction "{{509D566648F37562}}" {{
      ParentContextList {{
       "gunner" "passenger_m_idle"
      }}
      "Sort Priority" 5
     }}
     AdditionalActions {{
      SCR_RemoveCasualtyUserAction "{{5D56867A46DBE769}}" {{
       ParentContextList {{
        "gunner"
       }}
      }}
      SCR_RemoveCasualtyUserAction "{{61089D59F48D7BD2}}" {{
       ParentContextList {{
        "door_l01" "door_r01"
       }}
      }}
     }}
     PassengerPositionInfo EntitySlotInfo "{{B1CB25848A3D93A8}}" {{
      PivotID "gunner_idle"
      Offset 0.05 0 {0.01 + AHEAD:.3f}
     }}
     ForcedFreeLook 0
     SkipCharacterDoorAnimationsFromSeat 1
     DoorInfoList {{
      0 1
     }}
     UIInfo SCR_ActionUIInfo "{{50870A10DCCDED83}}" {{
      Name "Gunner (MG3)"
      m_sIconName "veh_gunner"
     }}
     BaseCoverage 0.1
     AllowAiming 1
{indent(occupant("gunner"), 5)}
    }}
   }}
  }}
  SCR_BaseHUDComponent "{{51ACD09C5E194510}}" {{
   InfoDisplays {{
    SCR_WeaponInfoVehicle "{{5194B831C2F89FB5}}" {{
    }}
   }}
  }}
  SCR_VehicleCameraDataComponent "{{51AE850D79DDB1F5}}" {{
   m_fHeight 1.6
   m_fDist_Max 5.4
   m_fDist_Min 1.5
   m_fDist_Desired 4.5
  }}
  SCR_TurretControllerComponent "{{51ACD09C61C183E4}}" {{
   HasMoveableBase 1
   LimitsHoriz -20 5
   LimitsVert -12 45
   TurretReloadPosition 500 5
   TurretUnconsciousPosition 500 40
  }}
  WeaponSlotComponent "{{51ACD09C6BFEEE6A}}" {{
   AttachType InventoryStorageSlot "{{0AACE7470E421D82}}" {{
    PivotID "gun_slot"
    Offset 0 0 0
   }}
   WeaponTemplate {ref(MG3)}
  }}
  ActionsManagerComponent "{{51ACD09C7181BA0B}}" {{
   ActionContexts {{
{indent(nl.join([context("gunner", "v_turret_01", "0 0.1 -0.1", 0.6), context("gunner_out", "v_turret_01", GUNNER_OUT, 0.33)]), 4)}
   }}
   AllowCrossHierarchy 1
  }}
  CompartmentAnimationComponent "{{5242E42C7B4B2CEE}}" {{
   AnimGraph "{{8EC9E92474351691}}{PKM}UAZ469.agr"
   AnimInstance "{{63A3BCFF683C447F}}{PKM}UAZ469.asi"
   AnimInjection AnimationAttachmentInfo "{{5242E42C74AC2BF7}}" {{
    AnimGraph "{{8EC9E92474351691}}{PKM}UAZ469.agr"
    AnimInstance "{{EFFB75D7141DBBEF}}{PKM}Player_UAZ469.asi"
   }}
   AutoCommandBind 1
   AutoVariablesBind 1
  }}
 }}
}}''')


# ---------------------------------------------------------------- mine laying trailer MiV 85 (model/miv.py). The game's truck base crashes without a driver's seat, so it is there but has no way in, and Andx_CoreTrailerComponent locks it
MIV = Truck("KAT1_MiV", "MiV 85", [0]); TRUCK = MIV; MIV_LAMPS = ("Indicator_RL", "Indicator_RR", "Rear_L", "Rear_R")
MINE = prefab("KAT1_mine_AT", "Weapons", f'''GenericEntity : "{{3BF82FD68BBC845C}}Prefabs/Weapons/Explosives/Mine_M15AT/Mine_M15AT_base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{5968D9C73C08706E}}" {{
   Object {ref(XOB["MiV_Mine"])}
  }}
  SCR_MineInventoryItemComponent "{{59E4E694B93DC656}}" {{
   Attributes SCR_ItemAttributeCollection "{{5A10B8E3F1D55606}}" {{
    ItemDisplayName WeaponUIInfo "{{5A10B8E3F31D239B}}" {{
     Name "Anti-tank mine"
     Description "Simple stand-in for the DM31. Armed ten seconds after the MiV 85 has laid it"
    }}
    ItemPhysAttributes ItemPhysicalAttributes "{{5A10B8E3E50A16D2}}" {{
     Weight 7.5
    }}
   }}
  }}
  SCR_MineWeaponComponent "{{59F2DC2C202D1AFB}}" {{
   UIInfo GrenadeUIInfo "{{5CDCD73FE938D67D}}" {{
    Name "Anti-tank mine"
    Description "Simple stand-in for the DM31"
   }}
  }}
 }}
}}''')      # an own model in the game's mine; weight estimated. No ArmingTime: with one the game never sets it off, so the mine layer waits before it arms
MINE_LOAD = prefab("KAT1_MiV_load", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("minesmesh")} {{
   Object {ref(XOB["MiV_Load"])}
  }}
  RigidBody {I("minesbody")} {{
   ModelGeometry 1
   Static 0
  }}
  Hierarchy {I("mineshierarchy")} {{
  }}
{part()} }}
}}''')
MINES = f'''  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   MultiSlots {{
    MultiSlotConfiguration {I("mines")} {{
     SlotTemplate InventoryStorageSlot AT_Mine {{
      Prefab {ref(MINE)}
     }}
     NumSlots 72
    }}
   }}
  }}
'''      # as many as the four cages show


def miv_axle(i, radius, mass, spring, damper, travel, brake):
    n = i + 1
    return f'''Axle "{{{AXLE_IDS[i]}}}" {{
 TorqueShare 0.5
 HasHandbrake {int(not i)}
 Differential Differential Diff_0{n} {{
  Parent "Diff_Centre"
  Type LSD
  Ratio 1
  Strength 0
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 Steering Steering {I(f"mivsteering{i}")} : "{("{2D65BD5AB26950B0}", "{68D2AC912EAFE640}")[i]}{CORE}Configs/Steering/{("Steering_NonSteeringAxle", "Steering_Hydraulic_Truck")[i]}.conf" {{
 }}
 Suspension Suspension {I(f"mivsusp{i}")} {{
  MaxSteeringAngle 0
  SpringRate {spring}
  CompressionDamper {damper[0]}
  RelaxationDamper {damper[1]}
  MaxTravelUp {travel[0]}
  MaxTravelDown {travel[1]}
 }}
 Wheel Wheel {I(f"mivwhl{i}")} {{
  Parent "Diff_0{n}"
  Radius {radius}
  Mass {mass}
  BrakeTorque {brake}
 }}
 Tyre Tyre {I(f"mivtyre{i}")} : "{{753E4702500A4043}}{CORE}Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
 }}
 Swaybar Swaybar {I(f"mivsway{i}")} {{
  Stiffness {(12000, 0)[i]}
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}
}}'''


def desk_action(cls, order):
    return f'''{cls} {I("act" + cls)} {{
 ParentContextList {{
  "desk"
 }}
 "Sort Priority" {order}
}}'''




def price(supplies, rank=""):
    """what the vehicle costs at a depot in Conflict and who may order it. The first ID is the game's own entry for that (Vehicle_Base.et): a new one without a type would count as props in the Game Master.
    After the game's trucks: transport 200, tanker 160, repair 125, command 420 from sergeant, ammunition 380 from corporal. The steps between our sizes and 100 for the MG3 are own estimates"""
    return f'''
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {supplies}
     }}''' + (f'''
     SCR_EntityBudgetValue {I("rank" + rank)} {{
      m_BudgetType RANK_{rank}
      m_Value {dict(CORPORAL=2, SERGEANT=3)[rank]}
     }}''' if rank else "") + """
    }"""


miv_lights = [light("miv" + k + s, (REAR, BRAKE, HAZARD[s])[i], ("Rear_", "Rear_", "Indicator_R")[i] + s, "0 180 0") for s in "LR" for i, k in enumerate(("rear", "brake", "ind"))]
miv_surfaces = [f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[MIV.part('Light_' + n)])}\n RegisterDamage 1\n LightType {82 if n[0] == 'R' else 256}" + (f"\n LightSide {int(n[-1] == 'R')}" if n[0] == "I" else "") + f"\n EmissiveOnMultiplier {30 if n[0] == 'R' else 15}\n}}" for n in MIV_LAMPS]
eye, drop = MAN["miv"]["eye"], MAN["miv"]["drop"]
# 2.9 t from the source. The share of the drawbar and with it the load of the support wheel follow from the centre of mass (estimate)
TRAILER = prefab("KAT1_MiV_85", "", f'''Vehicle : "{{E03D5609EEA6E03D}}{CORE}Wheeled_Truck_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {ref(XOB["MiV_Body"])}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass 2900
  }}
  BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
   LightSlots {{
{indent(nl.join(miv_lights), 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(nl.join(miv_surfaces), 4)}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
    CompartmentDoorInfo {I("mivdoor")} {{
     AnimDoorIndex 2
     ContextName "PassengerR"
     EntryPositionInfo PointInfo {I("miventry")} {{
      PivotID "operator_getin"
     }}
     ExitPositionInfo PointInfo {I("mivexit")} {{
      PivotID "operator_getin"
     }}
     ExitTeleportPositionInfo PointInfo {I("mivexittele")} {{
      PivotID "operator_getin"
     }}
     GetInAligningTeleport 1
     FakeDoor 1
     AccessibilitySettings CompartmentAccessibilityContext {I("mivaccess")} {{
      BBHalfExtents 0.3 0.5 0.005
      TraceOffset 0 1 0
     }}
    }}
   }}
   CompartmentSlots {{
    CargoCompartmentSlot Operator : "{{37948103A66BDE7B}}Prefabs/Vehicles/Wheeled/Ural4320/CargoCompartment_Ural4320.conf" {{
{indent(seat_actions(CARGO_IDS, "operator", "operator_out", "operator"), 5)}
     PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
      PivotID "operator_idle"
     }}
     SeatType {POSES["r"][0]}
     DoorInfoList {{
      0
     }}
     UIInfo SCR_ActionUIInfo "{{50870A10CE897250}}" {{
      Name "Mine layer operator"
     }}
     ContextName "operator"
{indent(occupant("operator"), 5)}
    }}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "MiV 85 mine laying trailer"
    Icon "{{9EBE212C91B36BBE}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck.edds"
    m_Image {ref(f"{PREVIEWS}/KAT1_MiV_85.edds")}
    m_sFaction "{FACTION}"
    m_aAuthoredLabels + {{
     VEHICLE_TRUCK CONTENT_MODDED
    }}
    m_aAutoLabels {{
     FACTION_BWAR SIZE_S
    }}
    m_aOccupantFillCompartmentTypes {{
     CARGO
    }}{price(100)}
   }}
  }}
  SCR_VehicleFactionAffiliationComponent "{{5882CBD9AC741CEC}}" {{
   "faction affiliation" "{FACTION}"
  }}
  SCR_WheeledDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     MaxHealth 2000
     m_pDestructionHandler SCR_DestructionBaseHandler {I("mivdestruction")} {{
      m_sWreckModel {ref(XOB["MiV_Wreck"])}
      m_iWreckDelay 1
     }}
    }}
   }}
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Differentials {{
     Differential Diff_Centre {{
      Parent "Gearbox"
      Type LSD
      Ratio 1
      Strength 0
      Output0 "Diff_01"
      Output1 "Diff_02"
     }}
    }}
    Gearbox Gearbox Gearbox {{
     Output "Diff_Centre"
    }}
    Axles {{
{indent(miv_axle(0, RADIUS, 190, 100, (5000, 7500), (0.18, 0.12), 9000), 5)}
{indent(miv_axle(1, MAN["miv"]["skid"], 10, 18, (1200, 1500), (0.12, 0.05), 0), 5)}
    }}
    TyreModel Pacejka2002 {I("mivpacejka")} : "{{3A2522678B881097}}{CORE}Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad 12500
     NominalRadius {RADIUS}
    }}
   }}
  }}
  BaseVehicleNodeComponent "{{20FB66C5B2237133}}" {{
   components {{
    SCR_CarControllerComponent "{{20FB66C5BC92275B}}" {{
    }}
   }}
  }}
  CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
   Parameters {{
{indent(nl.join(roll(1) + MIV_PROCS), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph "{{509522ED511E9EFE}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL.agr"
    AnimInstance "{{D8F84469B3F2854B}}Assets/Vehicles/Wheeled/Ural4320/workspaces/URAL_player.asi"
   }}
  }}
  Andx_KAT1MarkingsComponent {I("markings")} {{
   m_sPlateNumber "201955"
   m_sTape {ref(TAPED)}
   m_sLeft "2"
   m_sRight "7"
  }}
  Andx_CoreTrailerComponent {I("trailer")} {{
   m_vEye {eye[0]} {eye[2]} {eye[1]}
   m_sSupportSignal "KAT1_Support"
  }}
  Andx_KAT1MineLayerComponent {I("minelayer")} {{
   m_vDrop {drop[0]} {drop[2]} {drop[1]}
   m_aSpacings {{
    4 6 8
   }}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join(wheel(s, 1) for s in "LR"), 4)}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join([context("drawbar", "eye", "0 0.1 -0.7", 0.9), context("operator", "operator_idle", "0 0.05 0", 0.5), context("operator_out", "operator_idle", "0 0 0.3", 0.3), context("desk", "desk", "0 0 0", 0.35)]), 4)}
   }}
   additionalActions {{
    Andx_CoreCoupleAction {I("actcouple")} {{
     ParentContextList {{
      "drawbar"
     }}
     Duration 2
    }}
{indent(nl.join(desk_action(c, i) for i, c in enumerate(("Andx_KAT1LayMinesAction", "Andx_KAT1BuryMinesAction", "Andx_KAT1MineSpacingAction"))), 4)}
   }}
   AllowCrossHierarchy 1
  }}
 }}
}}''')


# ---------------------------------------------------------------- versions
def tank_unit(key, litres):
    """tank and pump of a tanker: tanks of 2300 l, two on the 7 t, three on the 10 t. Refuelling, gauge and hit zone are those of the game's tankers"""
    points = MAN[f"KAT1_{key}_Tank"]["points"]; at = lambda n, y=0: f"{points[n][0]} {points[n][2]:.3f} {points[n][1] + y:.3f}"; info = lambda k: f'''UIInfo SCR_ActionContextUIInfo {I("ctxinfo" + k)} : "{{7CD00B230573CAC6}}{CORE}Configs/Actions/ActionUIInfo/SCR_ActionContextUIInfo.conf" {{
     }}'''
    middle = round(points["pump"][1] + 1, 2)
    return prefab(f"KAT1_{key}_tank", "VehParts", f'''GenericEntity : "{{6B0F3D4B5193FD07}}{CORE}Vehicle_Fuel_Tank_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB[key + "_Tank"])}
  }}
{part(XOB[key + "_Tank_Wreck"])}  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_FuelHitZone FuelCargo {{
     AreaOverride 5
     m_SecondaryExplosionPoint PointInfo {I("tankblast")} {{
      PivotID "COM_FuelTank"
     }}
    }}
   }}
  }}
  SCR_FuelManagerComponent "{{5624AEE53C44BEBA}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5624AEE534FA6946}}" {{
     MaxFuel {litres}
     FuelCapPosition EntitySlotInfo {I("tankcap")} {{
      PivotID "fuel_cap"
     }}
     m_fInitialFuelTankState {litres // 5}
    }}
   }}
  }}
  SCR_FuelSupportStationComponent "{{5E1CF6319D27700F}}" {{
   m_fRange 9
   m_vOffset 0 0 {middle}
  }}
  ActionsManagerComponent "{{5104C985875F00FA}}" {{
   ActionContexts {{
    UserActionContext {I("ctxpump")} {{
     {info("pump")}
     ContextName "supportStation_fuel"
     Position PointInfo {I("ctxpospump")} {{
      Offset {at("pump", -0.15)}
      Angles 0 -180 0
     }}
     Radius 0.6
    }}
   }}
   additionalActions {{
    SCR_CheckFuelAction "{{5B2CA5DC42BE3EB2}}" {{
     ParentContextList {{
      "supportStation_fuel"
     }}
     m_sActionSoundEffectEventName "SOUND_VEHICLE_CHECK_FUEL"
     m_sActionSoundEffectFile "{{9DD9C6279F4489B4}}Sounds/SupportStations/SupportStations_Vehicles.acp"
    }}
   }}
  }}
 }}
 {{
  GenericEntity {{
   ID "{guid("tankrange")}"
   components {{
    SCR_EditableEntityVehicleCompartmentVisibilityChildComponent {I("tankrange1")} {{
     m_State 96
    }}
    SCR_EditableEntityVisibilityChildComponent {I("tankrange2")} {{
     Enabled 0
     m_State 96
    }}
    SCR_SupportStationAreaMeshComponent {I("tankrange3")} {{
     m_vResolution 48
     m_bStretchMaterial 1
     m_Material "{{0A8FAD171DB3DC49}}Assets/Editor/VirtualArea/VirtualArea_01_Focused.emat"
     m_bHideInWorkbench 1
     m_fRadius 9
    }}
    RplComponent {I("tankrange4")} {{
    }}
    Hierarchy {I("tankrange5")} {{
    }}
   }}
   coords 0 0 {middle}
  }}
 }}
}}''')


TANK_UNIT = {"KAT1_7t": tank_unit("7t", 4600), "KAT1_10t": tank_unit("10t", 6900)}


def shelter_unit():
    """cabin FM2 as command post on the 7 t: hit zone and spawn point as on the game's command truck.
    The game would hide it once its hit zone is gone, at times after our part has put in the burnt model: both get the same one.
    Height 0: otherwise the Game Master draws the area for spawning as a white wall around the truck"""
    rear = MAN["shelter"]["rear"]
    return prefab("KAT1_7t_command_post", "VehParts", f'''GenericEntity : "{{059484D1484C4F3F}}{CORE}Vehicle_Command_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Shelter_Body"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone Cargo {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Shelter_Wreck"])}
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
{part(XOB["Shelter_Wreck"])} }}
 {{
  SCR_RadioVehicleSpawnPoint : "{{07CBFE3AFABFB760}}Prefabs/MP/Spawning/RadioVehicleSpawnPoint.et" {{
   ID "{guid("shelterspawn")}"
   components {{
    SCR_SpawnPointAreaMeshComponent "{{56C25DC99E04349A}}" {{
     m_fHeight 0
    }}
   }}
   coords 0 0 {rear - 3:.2f}
   m_Info SCR_UIInfo "{{5E3EA4953A7E903F}}" {{
    Name "{next(k.name for k in TRUCKS if k.key == "KAT1_7t")} (command post)"
   }}
  }}
 }}
}}''')


def workshop_unit():
    """the same cabin as workshop: repairing, taking wrecks apart and the store are those of the game's repair trucks"""
    edge = next(k for k in TRUCKS if k.key == "KAT1_7t").body["bones"]["v_tailgate"][1]
    return prefab("KAT1_7t_workshop", "VehParts", f'''GenericEntity : "{{B7DE6834C8563C93}}{CORE}Vehicle_RepairBox_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Shelter_Body"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_DestructibleHitzone RepairBox {{
     m_pDestructionHandler SCR_DestructionBaseHandler "{{5C77025948537C40}}" {{
      m_sWreckModel {ref(XOB["Shelter_Wreck"])}
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
  ActionsManagerComponent "{{5DE2DEF6ECABCF45}}" {{
   ActionContexts {{
    UserActionContext "{{5DE2DEF6D279E725}}" {{
     Position PointInfo "{{5DE2DEF6DC4530F5}}" {{
      Offset -0.75 2.05 {edge - 0.05:.2f}
      Angles 0 180 0
     }}
     Radius 0.35
    }}
   }}
   additionalActions {{
    SCR_OpenVehicleStorageAction "{{5DE2DEF7E309D125}}" {{
     ParentContextList {{
      "cargo"
     }}
     m_bForceInventoryFromSelf 0
    }}
   }}
  }}
{part(XOB["Shelter_Wreck"])} }}
 {{
  GenericEntity {{
   ID "{guid("workshoprange")}"
   components {{
    SCR_EditableEntityVehicleCompartmentVisibilityChildComponent {I("workshoprange1")} {{
     m_State 96
    }}
    SCR_EditableEntityVisibilityChildComponent {I("workshoprange2")} {{
     Enabled 0
     m_State 96
    }}
    SCR_SupportStationAreaMeshComponent {I("workshoprange3")} {{
     m_vResolution 48
     m_bStretchMaterial 1
     m_Material "{{0A8FAD171DB3DC49}}Assets/Editor/VirtualArea/VirtualArea_01_Focused.emat"
     m_bHideInWorkbench 1
     m_fRadius 9
    }}
    RplComponent {I("workshoprange4")} {{
    }}
    Hierarchy {I("workshoprange5")} {{
    }}
   }}
   coords 0 0 -2.5
  }}
 }}
}}''')


COMMAND_POST, WORKSHOP = shelter_unit(), workshop_unit(); SH = MAN["shelter"]; game = lambda p: f"{p[0]:.3f} {p[2]:.3f} {p[1]:.3f}"      # from the model's axes to the game's
COMMAND_ROOM, WORKSHOP_ROOM = (benches(room, "_Room", "_room", "0 -0.45 -0.3", False, f'  Andx_KAT1CabinLockComponent {I("cabinlock")} {{\n  }}\n  ParametricMaterialInstanceComponent "{{6A22B3EDE93B2240}}" {{\n   EmissiveMultiplier 0\n  }}\n') for room in ("KAT1_Shelter", "KAT1_Workshop"))      # inside of the cabin with two seats
CABIN_DOOR, ANTENNAS, LADDER = (prefab("KAT1_Shelter_" + n.lower(), "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("shelter" + n + "mesh")} {{
   Object {ref(XOB["Shelter_" + n])}
  }}
  Hierarchy {I("shelter" + n + "hierarchy")} {{
  }}
{solid}{part()} }}{child}
}}''') for n, solid, child in (("Door", f'''  RigidBody {I("shelterDoorbody")} {{
   SimState Collision
   ModelGeometry 1
   Kinematic 1
  }}
''', ""), ("Antennas", "", ""), ("Ladder", "", f'''
 {{
  GenericEntity {{
   ID "{guid("shelterrail")}"
   components {{
    MeshObject {I("shelterrail1")} {{
     Object {ref(XOB["Shelter_Ladder_Rail"])}
    }}
    Hierarchy {I("shelterrail2")} {{
    }}
{indent(part().rstrip(nl), 2)}
   }}
   coords {game(SH["rail"])}
  }}
 }}''')))


# ---------------------------------------------------------------- supplies: the game's own stacks and its own store, on the truck itself as on the UAZ-452. Only beds without benches carry them
STACK = '"{0527710F8BE6CB02}Prefabs/Props/Military/SupplyBox/SupplyStack/SupplyStack_Small_01/SupplyStack_Small_01_Vehicle_CanvasTruck.et"'      # 250 each, 1.07 m wide, 1.23 m long, 1.11 m high: two side by side fit between the boards and below the canvas, the large ones do not
STACK_BOARDS = {"KAT1": (2, 2.52, 1), "KAT1_7t": (2, 2.82, 1), "KAT1_10t": (3, 2.38, 0.96)}      # side boards on each side, length of one (L in build_kat1.py), scale of the stacks: two in a row behind each board, on the 10 t that is 8 cm too long
SMALL_STACK = prefab("KAT1_10t_SupplyStack", "VehParts", f'''GenericEntity : {STACK} {{
 ID "@ID@"
 scale 0.96
}}''')
SUPPLIES = "Configs/Resources/Supplies"


def stacks(truck):
    """from the front board to the rear: two side by side, two rows behind each side board, not quite straight"""
    out = []; boards, length, scale = STACK_BOARDS[truck.key]; pitch = 1.24 * scale
    for i in range(4 * boards):
        row, side = divmod(i, 2); board, half = divmod(row, 2)
        out.append(f'''EntitySlotInfo SupplyStorage_{i + 1:02} {{
 PivotID "v_root"
 Offset {(-0.55, 0.55)[side]} 1.58 {0.74 - length * (board + 0.5) + pitch * (0.5 - half):.3f}
 Angles 0 {180 * ((row + side) % 2) + (0.3, -0.2, -0.4, 0.2, 0.3)[i % 5]} 0
 MergePhysics 1
 Prefab {STACK if scale == 1 else ref(SMALL_STACK)}
}}''')
    return out


def supply_actions(where):
    return [f'''SCR_ResourceContainerVehicle{n}Action {I("supply" + n)} : "{{{g}}}{SUPPLIES}/Actions/Supplies_Vehicle_{n}.conf" {{
 ParentContextList {{
  "{where}"
 }}
 "Sort Priority" {order}
}}''' for n, g, order in (("Load", "A0E53319BFA4E848", 14), ("Unload", "F10C4B3E2E87F15B", 15))]


SUPPLY_STORE = f'''  SCR_ResourceComponent {I("supplystore")} {{
   m_aContainers {{
    SCR_ResourceContainer {I("supplycontainer")} {{
     m_eResourceRights FACTION
     m_eStorageType CARGO_VEHICLE
    }}
   }}
   m_aEncapsulators {{
    SCR_ResourceEncapsulator {I("supplyall")} {{
     m_sDebugName "Encapsulator - KAT1"
     m_eResourceRights ALL
     m_ContainerQueue SCR_ResourceEncapsulatorContainerQueue {I("supplyqueue")} : "{{F214C17E1F29E70A}}{SUPPLIES}/ContainerQueues/Encapsulator/Queue_Encapsulator_Vehicle.conf" {{
     }}
     m_aActions {{
      SCR_ResourceEncapsulatorActionChangeDecay {I("supplydecay")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeGain {I("supplygain")} {{
      }}
      SCR_ResourceEncapsulatorActionChangeOnEmptyBehavior {I("supplyempty")} {{
       m_eOnEmptyBehavior HIDE
      }}
      SCR_ResourceEncapsulatorActionChangeResourceValue {I("supplyvalue")} {{
       m_fResourceValueCurrent 0
      }}
     }}
    }}
   }}
   m_aConsumers {{
    SCR_ResourceConsumer {I("supplyload")} : "{{4126DC9D9F44E513}}{SUPPLIES}/Consumers/Consumer_VehicleLoad.conf" {{
    }}
    SCR_ResourceConsumer {I("supplyunload")} : "{{3FF0B8C036F14239}}{SUPPLIES}/Consumers/Consumer_VehicleUnload.conf" {{
    }}
   }}
   m_aGenerators {{
    SCR_ResourceGenerator {I("supplyloadto")} : "{{48782547A13061E2}}{SUPPLIES}/Generators/Generator_VehicleLoad.conf" {{
    }}
    SCR_ResourceGenerator {I("supplyunloadto")} : "{{F8496BD9E1CE43B3}}{SUPPLIES}/Generators/Generator_VehicleUnload.conf" {{
    }}
   }}
  }}
  Andx_KAT1SuppliesComponent {I("supplyscript")} {{
  }}
'''      # the M923A1's, starts empty


KIT_SLOT = "{FC2D5D9BB8DE3EA6}Prefabs/Vehicles/Core/VirtualSlots/Repair_VirtualArsenalSlot.et"      # repair kits for supplies, the game's
KITS = f'''  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   MultiSlots {{
    MultiSlotConfiguration {I("kits")} {{
     SlotTemplate InventoryStorageSlot RepairKit {{
      Prefab "{{33B2DFDCD0EBA3DB}}Prefabs/Items/Equipment/Kits/RepairKit_01/RepairKit_01_wrench.et"
     }}
     NumSlots 4
    }}
   }}
  }}
'''      # as many as in the game's repair trucks

# LOST, the battle management system of the Bundeswehr Mod (dependency), on the computer of the second operator. Only its components, layout and material are linked, no files copied. It runs from the battery, so also while driving.
# Its component hides the whole entity while LOST is off, so the glass is a model of its own (model/desk_screen.py)
LOST_USERS = '"Passenger_l1" "Passenger_r1"'
LOST_AT = MAN["KAT1_Shelter_Screen"]["place"]
LOST_SCREEN = prefab("KAT1_Shelter_Screen", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  BWAR_BMSScreenComponent {I("lostscreen")} {{
   m_sLayout "{{7E2A5C93D14B6F08}}UI/layouts/BMS/BWAR_BMS_Screen_RODA.layout"
   m_aViewerCompartments {{
    {LOST_USERS}
   }}
   m_fMapPhysicalWidth {MAN["KAT1_Shelter_Screen"]["live"] * 0.95:.2f}
   m_iDayEmissive 200
   m_iNightEmissive 8
  }}
  MeshObject {I("lostmesh")} {{
   Object {ref(model("KAT1_Shelter_Screen"))}
   Materials {{
    MaterialAssignClass {I("lostassign")} {{
     SourceMaterial "Screen_LOST"
     AssignedMaterial "{{3C7A9E15B2D84F60}}Assets/Vehicles/Wheeled/Boxer/Modules/ModuleParts/Data/BWAR_Boxer_BMS_Screen.emat"
    }}
   }}
  }}
  Hierarchy {I("losthierarchy")} {{
  }}
  ParametricMaterialInstanceComponent {I("lostmaterial")} {{
  }}
 }}
}}''')
LOST = f'''  BWAR_BMSComponent {I("lost")} {{
   m_aUserCompartments {{
    {LOST_USERS}
   }}
   m_OwnSymbol SCR_MilitarySymbol {I("lostsymbol")} {{
    m_Identity BLUFOR
    m_Dimension LAND
    m_Icons 65536
   }}
   m_aBootCredits {{
    "Loading map data" "Checking position" "Starting data link"
   }}
  }}
'''      # icon: 65536 mobile headquarters
LOST_PLACES = [context("bms", "v_root", game(LOST_AT), 0.13), context("bms_power", "v_root", game((LOST_AT[0] - 0.02, LOST_AT[1] - 0.14, LOST_AT[2] - 0.165)), 0.05)]      # picture; the keys below it
LOST_ACTIONS = [f'''BWAR_BMS{k}UserAction {I("actlost" + k)} {{
 ParentContextList {{
  "{c}"
 }}
 UIInfo SCR_ActionUIInfo {I("actlostinfo" + k)} {{
  Name "#BWAR-BMS-{name}"
 }}{more}
}}''' for k, c, name, more in (("Open", "bms", "Open", ""), ("Zoom", "bms", "Zoom", "\n Duration -1\n PerformPerFrame 1"), ("Follow", "bms", "FollowOn", ""), ("Power", "bms_power", "PowerOn", ""))]
LOST_SLOT = f'''EntitySlotInfo LOST_Screen {{
 PivotID "v_root"
 Offset {game(LOST_AT)}
 Prefab {ref(LOST_SCREEN)}
}}'''


def variant(truck, canvas=False, gun=False, troops=False, tanker=False, mines=False, command=False, flatbed=False, repair=False):
    """the gunner of the MG3 stands where the middle passenger sits, so only the versions without it have that seat"""
    more = ["canvas"] * canvas + ["troops"] * troops + ["tanker"] * tanker + ["mines"] * mines + ["command"] * command + ["flatbed"] * flatbed + ["repair"] * repair + ["MG3"] * gun; cabin = command or repair; bed = len(truck.axles) < 4 and not tanker and not cabin; shown = ["troops"] * (bed and not (flatbed or mines)) + [m for m in more if m != "canvas"]; supply = flatbed or len(truck.axles) == 4 and not (troops or tanker); empty = supply or mines or tanker; name, title = "_".join([truck.file] + more), truck.name + (f" ({', '.join(shown)})".replace("command", "command post") if shown else "")
    slot = lambda kind, n, p: f'''{kind} {n} {{
 Prefab {ref(p) if p else chr(34) * 2}
}}'''
    slots = [slot("EntitySlotInfo", "Canvas", CANVAS if truck.key == "KAT1" else CANVAS7), slot("EntitySlotInfo", "Flap", FLAP if truck.key == "KAT1" else FLAP7)] * canvas + [slot("EntitySlotInfo", "Hatch", None), slot("RegisteringComponentSlotInfo", "Turret", MOUNT)] * gun + [slot("RegisteringComponentSlotInfo", "Cargo", BENCHES[truck.key])] * troops + [slot("RegisteringComponentSlotInfo", "Cargo", TANK_UNIT.get(truck.key))] * tanker + [slot("RegisteringComponentSlotInfo", "Cargo", None)] * flatbed + [slot("RegisteringComponentSlotInfo", "Cargo", WORKSHOP if repair else COMMAND_POST), slot("RegisteringComponentSlotInfo", "Crew", WORKSHOP_ROOM if repair else COMMAND_ROOM), *(f'''EntitySlotInfo {n} {{
 PivotID "v_root"
 Offset {game(SH.get(p, (0, 0, 0)))}{nl + " MergePhysics 1" if n == "CabinDoor" else ""}
 Prefab {ref(f)}
}}''' for n, p, f in (("Ladder", "ladder", LADDER), ("CabinDoor", "hinge", CABIN_DOOR), ("Antennas", "", ANTENNAS))[:3 - repair])] * cabin + [LOST_SLOT] * command + [f'''RegisteringComponentSlotInfo Arsenal {{
 Prefab "{KIT_SLOT}"
 DisablePhysicsInteraction 1
}}'''] * repair
    if supply:
        slots += stacks(truck)
    if mines:
        slots += [slot("RegisteringComponentSlotInfo", "Cargo", None), f'''EntitySlotInfo Load {{
 PivotID "v_root"
 Offset 0 1.58 0.6
 MergePhysics 1
 DisablePhysicsInteraction 1
 Prefab {ref(MINE_LOAD)}
}}''']
    places, acts = [context("load", "v_body", f"0 0.62 {truck.body['bones']['v_tailgate'][1]}", 1.1, "0 180 0")] * empty, [storage("load")] * empty + supply_actions("load") * supply      # with benches that action is part of them
    for b in [] if mines else [b for b in truck.body["bones"] if b in BOARD_PROC]:      # only while the canvas is down, it is lashed to the boards
        places.append(context(b[2:], b, "0 0.25 0", 0.55)); acts.append(f'''Andx_KAT1BoardAction {I("act" + b)} {{
 ParentContextList {{
  "{b[2:]}"
 }}
 m_sSignalName "KAT1_{b[2:].replace("board", "Board")}"
 m_sTextOn "Open side board"
 m_sTextOff "Close side board"
}}''')
    if bed:
        places.append(context("canvas", "v_root", f"0.9 2.3 {truck.body['bones']['v_tailgate'][1] - 0.02:.2f}", 0.5)); acts.append(f'''Andx_KAT1CanvasFitAction {I("actcanvas")} {{
 ParentContextList {{
  "canvas"
 }}
 Duration 10
}}''')
    if bed:
        places.append(context("flap", "v_root", f"0 2.7 {truck.body['bones']['v_tailgate'][1] - 0.02:.2f}", 0.6)); acts.append(f'''Andx_KAT1CanvasFlapAction {I("actflap")} {{
 ParentContextList {{
  "flap"
 }}
 Duration 2
}}''')
    if cabin:
        edge = truck.body["bones"]["v_tailgate"][1]; places.append(context("cabindoor_int", "v_root", f"-0.15 2.75 {SH['rear'] + 0.16:.2f}", 0.6))      # from inside: nobody may be shut in, not even after the cabin was packed up
        places.append(context("cabindoor_open", "v_root", f"{SH['hinge'][0] + 0.05:.2f} 2.5 {SH['hinge'][1] - 0.9:.2f}", 0.35))      # handle of the open door, which stands out to the rear: closing it from the ground
        for cls, ctx, off, r, t in (("CommandPostAction", "post", f"{SH['ladder'][0] - 0.02:.2f} 2.05 {edge - 0.05:.2f}", 0.5, 3), ("CabinDoorAction", "cabindoor", f"-0.4 2.45 {edge - 0.05:.2f}", 1.2, 0.5)):
            places.append(context(ctx, "v_root", off, r)); acts.append(f'''Andx_KAT1{cls} {I("act" + ctx)} {{
 ParentContextList {{
  "{ctx}" "cabindoor_int"{' "cabindoor_open"' * (ctx == "cabindoor")}
 }}
 Duration {t}
}}''')
    if command:
        places += LOST_PLACES; acts += LOST_ACTIONS
    cloth = f'''  Andx_KAT1CanvasComponent {I("canvasscript")} {{
{"" if canvas else f"""   m_bFitted 0
   m_sClothPart {ref(CANVAS if truck.key == "KAT1" else CANVAS7)}
   m_sFlapPart {ref(FLAP if truck.key == "KAT1" else FLAP7)}
"""}   m_sCamouflage {ref(CLOTHS["Canvas_Camo"])}
   m_sCloth {ref(XOB[("" if truck.key == "KAT1" else "7t_") + "Canvas"])}
   m_sClosed {ref(XOB[("" if truck.key == "KAT1" else "7t_") + "Flap"])}
   m_sOpen {ref(XOB[("" if truck.key == "KAT1" else "7t_") + "Flap_Up"])}
  }}
''' if bed else ""
    load = f'''  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(places), 4)}
   }}
   additionalActions {{
{indent(nl.join(acts), 4)}
   }}
  }}
''' if acts else ""
    middle = "" if gun else f'''  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   CompartmentSlots {{
{indent(cargo("Passenger_m01", "r01", "passenger_m_idle", 4, "Passenger, middle"), 4)}
   }}
  }}
'''
    traits = ["TRAIT_REFUELING"] * tanker + ["TRAIT_SUPPLYSTORAGE_LARGE"] * supply + ["TRAIT_RADIO"] * command + ["TRAIT_REPAIRING", "TRAIT_ARSENAL", "TRAIT_SUPPLYSTORAGE_LARGE", "TRAIT_VEHICLE_REARMING"] * repair + ["TRAIT_ARMED"] * gun
    armed = (f'''
    m_aAuthoredLabels + {{
     {" ".join(traits)}
    }}''' if traits else "") + ('''
    m_aOccupantFillCompartmentTypes {
     PILOT TURRET CARGO
    }''' if gun else "") + price((420 if command else 125 if repair else 380 if mines else {6: 160, 8: 240}[2 * len(truck.axles)] if tanker else {4: 180, 6: 200, 8: 300}[2 * len(truck.axles)] if supply else {4: 200, 6: 220, 8: 260}[2 * len(truck.axles)]) + 100 * gun, "SERGEANT" if command else "CORPORAL" if mines else "")
    heavy = f'''  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {truck.mass + (4600 if tanker and len(truck.axles) == 4 else 3000)}
  }}
''' if tanker or cabin else ""      # tank unit 1.2 t (estimate) and half of its fuel, 2200 l, on the 10 t 1.7 t and 3450 l; the game does not change the mass with the contents. Cabin with equipment 2.5 t from an offer (refs/fm2), units in front of it 0.5 t (estimate)
    fuel_icon = f'''
    Description "#AR-EditableEntity_SupportStationSystem_Fuel_Description"
    Icon "{{23EE5CFFB9D43382}}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck_Fuel.edds"
    IconSetName ""''' if tanker else '''
    Icon "{69691B5E759C0362}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Vehicle_Truck_Command.edds"
    IconSetName ""''' if command else '''
    Description "#AR-EditableEntity_SupportStationSystem_Repair_Description"
    Icon "{B2F6F389EB78D030}UI/Textures/Editor/EditableEntities/Vehicles/EditableEntity_Repair_Truck.edds"
    IconSetName ""''' if repair else ""
    post = f'''  Andx_KAT1CommandPostComponent {I("postscript")} {{
{'   m_sName "workshop"' + nl if repair else ""}   m_vLadderStowed {game(SH["ladder"])}
   m_vLadderSet {MAN["KAT1_Shelter_Body"]["points"]["door"][0]:.3f} 1.605 {truck.body["bones"]["v_tailgate"][1] - 0.05:.3f}
   m_vRail {game(SH["rail"])}
   m_vHinge {game(SH["hinge"])}
   m_vLampFront {game([0, -1.45, 3.38])}
   m_vLampRear {game([0, -3.35, 3.38])}
  }}
''' if cabin else ""
    if repair:
        post += f'''  Andx_KAT1SuppliesComponent {I("supplyscript")} {{
  }}
  Andx_KAT1MarkingsComponent {I("markings")} {{
   m_eSymbol Maintenance
  }}
'''
    radio = '''  BaseRadioComponent "{51EAE034CD7B7A2C}" {
   "Turned on" 1
   Transceivers {
    RelayTransceiver "{5A9ABE5DB2EE7018}" {
     "Transmitting Range" 2000
    }
   }
  }
''' + LOST if command else ""      # reach of the game's command truck
    belts = f'''  SCR_UniversalInventoryStorageComponent "{{5916C58171230A92}}" {{
   MultiSlots {{
    MultiSlotConfiguration {I("belts")} {{
     SlotTemplate InventoryStorageSlot MG3_Belt {{
      Prefab {BELT}
     }}
     NumSlots 4
    }}
   }}
  }}
''' if gun else MINES if mines else KITS if repair else ""      # with the other load, as the ammunition of the game's armed cars
    slots_ = belts + f'''  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(nl.join(slots), 4)}
   }}
  }}
''' if slots else ""
    return prefab(name, "", f'''Vehicle : {ref(BASE[truck.key])} {{
 ID "@ID@"
 components {{
{heavy}{middle}  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"{fuel_icon}
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}{armed}
   }}
  }}
{load}{cloth}{post}{radio}{SUPPLY_STORE * supply}{slots_} }}{nl + ' m_eVehicleType FUEL_TRUCK' if tanker else nl + ' m_eVehicleType COMM_TRUCK' if command else nl + ' m_eVehicleType SUPPLY_TRUCK' if supply else ''}
}}''')


VARIANTS = [variant(k, *v) for k in TRUCKS for v in (((False, False), (True, False), (False, True), (True, True), (False,) * 6 + (True,), (False, True) + (False,) * 4 + (True,)) + ((True, False, False, False, True), (False,) * 5 + (True,), (False,) * 7 + (True,), (False, False, False, True), (False, True, False, True)) * (k.key == "KAT1_7t") if len(k.axles) < 4 else ((False, False), (False, True), (False, False, True), (False, True, True), (False, False, False, True), (False, True, False, True)))]      # 10 t: an open flatbed for loads, no canvas; benches in versions of their own

# ---------------------------------------------------------------- Game Master: it only offers what its edit mode lists, so our list is added to the game's prefab (same path and ID = change)
RETIRED = ["5t", "5t_MG3", "7t", "7t_MG3"]      # up to 1.3 versions of their own: the same trucks as ..._canvas, starting with the canvas down. They stay for missions and saved games, but no list offers them
REG = "Configs/Editor/PlaceableEntities/KAT1_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_KAT1"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VARIANTS + [TRAILER] if v.split("/")[-1][5:-3] not in RETIRED)}
 }}
}}''')
meta(REG, "CONFResourceClass")
MODE = "Prefabs/Editor/Modes/EditorModeEdit.et"
write(MODE, f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''')
meta(MODE, "EntityTemplateResourceClass")
(ROOT / (MODE + ".meta")).write_text((ROOT / (MODE + ".meta")).read_text(encoding="utf-8").replace(guid(MODE), "59EF8ECAE1DCD417"), encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- Conflict: vehicle depots offer what the catalogue of a faction lists. Ours are added to that of the Bundeswehr Mod (same path and ID = change).
# A depot of the game has 20 places for all mods together, so no twins: the canvas comes off in the game. The other versions are listed without a depot slot, or the game cannot salvage them. Never add editor data, or the Game Master lists the truck twice
DEPOT = ["5t_canvas", "5t_canvas_MG3", "5t_flatbed", "7t_canvas", "7t_canvas_MG3", "7t_flatbed", "10t", "10t_troops", "10t_troops_MG3", "7t_tanker", "10t_tanker", "7t_command", "7t_repair", "7t_canvas_mines", "MiV_85"]
RARE = ["7t_command", "7t_repair", "7t_canvas_mines", "MiV_85"]      # never placed by chance as an abandoned vehicle
CATALOGUE = "Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf"
_all = {v.split("/")[-1][5:-3]: v for v in VARIANTS + [TRAILER]}
def catalogue_entry(n):
    data = f"SCR_EntityCatalogSpawnerData {I('depotslot' + n)} {{\n m_eSlotTypes VEHICLE_MEDIUM\n}}" if n in DEPOT else ""
    if n in RARE + RETIRED:
        data += f"\nSCR_EntityCatalogAmbientVehicleData {I('ambient' + n)} {{\n m_fSpawnWeight 0\n}}"
    return f"  SCR_EntityCatalogEntry {I('depot' + n)} {{\n   m_sEntityPrefab {ref(_all[n])}\n" + (f"   m_aEntityDataList {{\n{indent(data, 4)}\n   }}\n" if data else "") + "  }"


write(CATALOGUE, "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(map(catalogue_entry, _all)) + "\n }\n}")
meta(CATALOGUE, "CONFResourceClass")
(ROOT / (CATALOGUE + ".meta")).write_text((ROOT / (CATALOGUE + ".meta")).read_text(encoding="utf-8").replace(guid(CATALOGUE), "4C76B16758D08561"), encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- saved games: one more line in the game's list for cars (same path and ID = change). Vehicles without this component skip it
SAVE = "Configs/Systems/Persistence/Configuration/Vehicle/Car.conf"
write(SAVE, f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_KAT1MarkingsComponentSerializer {I("savemarkings")} {{
  }}
  Andx_KAT1CanvasComponentSerializer {I("savecanvas")} {{
  }}
  Andx_KAT1CommandPostComponentSerializer {I("savepost")} {{
  }}
 }}
}}''')
meta(SAVE, "CONFResourceClass")
(ROOT / (SAVE + ".meta")).write_text((ROOT / (SAVE + ".meta")).read_text(encoding="utf-8").replace(guid(SAVE), "1F9D595A322F3843"), encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- Game Master: one more line in the window with the properties of a vehicle (same path and ID = change). Only trucks with canvas show it
LIST = "Configs/Editor/AttributeLists/Edit.conf"
write(LIST, f'''SCR_EditorAttributeList {{
 m_aAttributes {{
  Andx_KAT1CanvasEditorAttribute {I("gmcanvas")} {{
   m_UIInfo SCR_EditorAttributeUIInfo {I("gmcanvasinfo")} {{
    Name "Camouflaged canvas"
    Description "Flecktarn instead of plain olive on the canvas of this KAT1."
   }}
   m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
   m_Layout "{{D0F3CE0C63A5AEBB}}UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_Checkbox.layout"
  }}
  Andx_KAT1CanvasFittedEditorAttribute {I("gmfitted")} {{
   m_UIInfo SCR_EditorAttributeUIInfo {I("gmfittedinfo")} {{
    Name "Canvas up"
    Description "Puts the canvas up or takes it down. Open side boards close when it goes up."
   }}
   m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
   m_Layout "{{D0F3CE0C63A5AEBB}}UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_Checkbox.layout"
  }}
  Andx_KAT1CommandPostEditorAttribute {I("gmpost")} {{
   m_UIInfo SCR_EditorAttributeUIInfo {I("gmpostinfo")} {{
    Name "Cabin set up"
    Description "Tailgate and ladder down, the door can be opened. Players can only spawn at a command post while it is set up."
   }}
   m_CategoryConfig "{{7FA3F309CBFCDACF}}Configs/Editor/AttributeCategories/Vehicle.conf"
   m_Layout "{{D0F3CE0C63A5AEBB}}UI/layouts/Editor/Attributes/AttributePrefabs/AttributePrefab_Checkbox.layout"
  }}
 }}
}}''')
meta(LIST, "CONFResourceClass")
(ROOT / (LIST + ".meta")).write_text((ROOT / (LIST + ".meta")).read_text(encoding="utf-8").replace(guid(LIST), "F3D6C6D25642352C"), encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- checks: every own ID used must exist, braces must match, pivots must be in the model
names, bad = {}, []
for f in ROOT.rglob("*.meta"):
    m = re.search(r'Name "\{([0-9A-F]{16})\}([^"]+)"', f.read_text(encoding="utf-8"))
    if m.group(1) in names:
        bad.append(f"duplicate ID {m.group(1)}: {f}")
    names[m.group(1)] = m.group(2)
bones = {b for m in MAN.values() for k in ("bones", "points") for b in m.get(k, ())}
for path in sorted(written):
    text = (ROOT / path).read_text(encoding="utf-8")
    if text.count("{") != text.count("}"):
        bad.append(f"unbalanced braces: {path}")
    bad += [f"{path}: broken link to {t}" for g, t in re.findall(r'"\{([0-9A-F]{16})\}([^"]*KAT1[^"]*)"', text) if names.get(g) != t]
    bad += [f"{path}: unknown pivot {b}" for b in re.findall(r'PivotID "([^"]+)"', text) if b not in bones]
print(f"{len(written)} files, {len(names)} registered resources")
sys.exit("\n".join(bad) if bad else 0)
