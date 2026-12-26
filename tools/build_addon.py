"""Write materials, import settings, animations and prefabs of the KAT1.

Usage: python tools/build_addon.py      after model/export_kat1.py, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see docs/PLAN.md.
"""
import re
import sys

from enf import A, CARGO_IDS, CORE, I, MAN, MATERIAL, P, PILOT_IDS, ROOT, animation, context, door_actions, emat, game_action, guid, indent, meta, model, nl, prefab, proc, ref, seat_actions, write, written

FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod
CREW = '"{F75723B07DC7667B}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"'
BODY = MAN["KAT1_Body"]
RADIUS, AXLES = MAN["wheel"]["radius"], MAN["wheel"]["axles"]


# ---------------------------------------------------------------- textures of model/make_textures.py
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").glob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind == "BCR" else ({}, "")
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()})


# ---------------------------------------------------------------- materials. Every part has its own place on one of two sheets, the second UV set (model/bake_surface.py): Truck = body, Gear = wheels, canvas, benches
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


for s in ("Truck", "Gear"):
    MATERIAL["Paint_" + s] = emat("Paint_" + s, "MatPBRMulti", **surface(s, "paint", ("KAT1_Paint_Flecktarn_BCR", "KAT1_Paint_NMO"), 0.05, 0.12, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True))
    MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"KAT1_{s}_BCR", f"KAT1_{s}_Metal_NMO"), 0.2, 0.25, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False))
CABIN = dict(DisableInteriorProbes=0, DisablePriorityProbes=0)      # lit by the probe of the cabin, needs BOXVOL_Cabin in the model
MATERIAL["Paint_Cab"] = emat("Paint_Cab", "MatPBRMulti", **surface("Cab", "paint", ("KAT1_Paint_Flecktarn_BCR", "KAT1_Paint_NMO"), 0.04, 0.02, 1.2, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True, **CABIN))
MATERIAL["Parts_Cab"] = emat("Parts_Cab", "MatPBRMulti", **surface("Cab", "parts", ("KAT1_Cab_BCR", "KAT1_Cab_Metal_NMO"), 0.06, 0.03, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"]["Cab"], 1.2, 0, 0.25), False, **CABIN))
MATERIAL["Dials"] = emat("Dials", **CABIN, BCRMap=tex("KAT1_Dials_BCR"))
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
LAMP = {n: emat(n, folder="Lights/Data", Color=c + " 1", Emissive=c + " 0", EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2) for n, c in (("Lamp_White", "1 0.95 0.86"), ("Lamp_Red", "1 0.05 0.04"), ("Lamp_Amber", "1 0.35 0.04"))}
XOB = {n: model("KAT1_" + n) for n in ("Body", "Wheel", "Canvas", "Benches")}
MATERIAL.update(Lamp=LAMP["Lamp_White"], Light_Orange=LAMP["Lamp_Amber"], Light_Red=LAMP["Lamp_Red"])      # the glowing shells
LIGHTS = {n[len("KAT1_Light_"):]: model(n, "Lights") for n in MAN if n.startswith("KAT1_Light_")}

# ---------------------------------------------------------------- moving parts driven by a signal: bone, kind, axis (0 right, 1 up, 2 forward), range, seconds
MOVES = {"Door_L": ("v_door_l01", "Rotation", 1, 75, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -75, 0.7),
         "Tailgate": ("v_tailgate", "Rotation", 0, 180, 1.6), "Step_L": ("v_step_l", "Rotation", 0, 90, 2.2), "Step_R": ("v_step_r", "Rotation", 0, 90, 2.2)}      # the steps follow the signal of the tailgate
TANK = 270      # litres
# needles: signals of the game, degrees per unit. Speed in km/h, fuel in litres; the oil warms up after the start, in about 15 s in spite of the 60
MOVES.update({"Needle_Speed": ("v_needle_speed", "Rotation", 1, 2.25, 0.1), "Needle_Tank": ("v_needle_tank", "Rotation", 1, round(120 / TANK, 5), 1.5), "Needle_Oil": ("v_needle_oil", "Rotation", 1, 50, 60)})
SIGNAL = {"Needle_Speed": "speed", "Needle_Tank": "fuel1", "Needle_Oil": "engineOn"}
PAP = {n: animation(n, *v, XOB["Body"], "Tailgate" if n.startswith("Step") else None, SIGNAL.get(n)) for n, v in MOVES.items()}
STEERING = '"{84561BB9FB6B180F}anims/proc/steering_wheel_placeholder.pap"'      # turns the wheel six times as far as the tyres
SUSPENSION, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
PROCS = [proc(s + "01", SUSPENSION, [f"v_wheel_{s}01", f"v_suspension_{s}01", f"v_rotator_{s}01"]) for s in "lr"]
PROCS += [proc(f"{s}0{i}", ROLL, [f"v_wheel_{s}0{i}"]) for i in range(2, len(AXLES) + 1) for s in "lr"] + [proc(n, ref(PAP[n]), [v[0]]) for n, v in MOVES.items()]
PROCS.append(proc("steering", STEERING, ["v_steering_wheel"]))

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
CANVAS = prefab("KAT1_canvas", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("canvasmesh")} {{
   Object {ref(XOB["Canvas"])}
  }}
  Hierarchy {I("canvashierarchy")} {{
  }}
 }}
}}''')

SURFACE = {n: prefab(f"KAT1_ES_{n}", "Lights", f'''GameEntity : "{{A50B7F75B249F351}}{CORE}Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(x)}
  }}
 }}
}}''') for n, x in LIGHTS.items()}

# ---------------------------------------------------------------- lights
def light(key, conf, lamp, angles, sound=False):
    x, y, z = MAN["KAT1_Light_" + lamp]["centre"]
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
light_slots, surfaces = [], []
for s, yaw in (("L", -3), ("R", 3)):
    light_slots += [light("low" + s, HEAD, "Head_" + s, f"-22 {yaw} 0"), light("high" + s, HIGH, "Head_" + s, f"-10 {yaw / 2} 0"), light("rear" + s, REAR, "Rear_" + s, "0 180 0"), light("brake" + s, BRAKE, "Rear_" + s, "0 180 0"),
                    light("indF" + s, HAZARD[s], "Indicator_F" + s, "0 0 0", s == "L"), light("indR" + s, HAZARD[s], "Indicator_R" + s, "0 180 0")]
for n in SURFACE:      # light types: 2 low, 16 rear, 64 brake, 256 hazard and indicator, 512 high
    kind, on = {"Head": (514, 120), "Rear": (82, 30), "Indicator": (256, 15)}[n.split("_")[0]]
    side = f"\n LightSide {int(n.endswith('R'))}" if n.startswith("Indicator") else ""
    surfaces.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[n])}\n RegisterDamage 1\n LightType {kind}{side}\n EmissiveOnMultiplier {on}\n}}")
LIGHT_ACTIONS = [      # own classes: the game offers them to the whole crew
    game_action("Andx_KAT1LightsAction", "lights", f'"{{543FB4FCD60B1B36}}{CORE}Lights/UA_Lights.conf"', ["light_switch"]), game_action("Andx_KAT1HighBeamAction", "highbeam", f'"{{0B4038621E89171C}}{CORE}Lights/UA_HiBeam.conf"', ["light_switch"]),
    game_action("Andx_KAT1HazardAction", "hazard", f'"{{89078886B54A5AED}}{CORE}Lights/UA_Hazard.conf"', ["light_hazard"], "\n m_eLightType Hazard"),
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


CONTEXTS = [context("door_l01", "v_door_l01", "-0.1 0 -0.55", 0.7, "0 -90 0"), context("door_r01", "v_door_r01", "0.1 0 -0.55", 0.7, "0 90 0"),
            context("door_l01_int", "v_door_l01", "0.1 0.1 -0.5", 0.35, "0 90 0"), context("door_r01_int", "v_door_r01", "-0.1 0.1 -0.5", 0.35, "0 -90 0"),
            *(context(p, p, "0 0.15 0.1", 0.3) for p in ("driver_idle", "passenger_m_idle", "passenger_r_idle")),
            context("light_switch", "v_body", "-0.3 0.9 3.33", 0.12), context("light_hazard", "v_body", "-0.1 0.9 3.33", 0.12),
            *(context("tailgate_" + s, "v_body", f"{x} 0.62 {BODY['bones']['v_tailgate'][1]}", 0.35) for s, x in (("l", -1.1), ("r", 1.1)))]
ACTIONS = [game_action("SCR_EngineAction", "engineon", f'"{{FEEF05EC7DFE19F2}}{CORE}Configs/Actions/EngineOnAction.conf"'), game_action("SCR_EngineAction", "engineoff", f'"{{B67160046438840C}}{CORE}Configs/Actions/EngineOffAction.conf"'),
           f'''Andx_KAT1SignalAction {I("acttailgate")} {{
 ParentContextList {{
  "tailgate_l" "tailgate_r"
 }}
 m_sSignalName "KAT1_Tailgate"
 m_sTextOn "Open tailgate"
 m_sTextOff "Close tailgate"
}}''']

# ---------------------------------------------------------------- benches in the bed: seats as in the game's Ural 4320, people climb in and out at the tailgate
TROOPS = sorted(p[len("passenger_"):-len("_idle")] for p in MAN["KAT1_Benches"]["points"] if p.endswith("_idle"))
POSES = {"l": (2, 6, 7, 8, 9, 6, 7), "r": (7, 9, 3, 9, 3, 8, 9)}      # sitting poses of the Ural's seats


def troop(seat):
    ctx, side = "passenger_" + seat, seat[0]
    return f'''CargoCompartmentSlot Passenger_{seat} : "{{37948103A66BDE7B}}Prefabs/Vehicles/Wheeled/Ural4320/CargoCompartment_Ural4320.conf" {{
{indent(seat_actions(CARGO_IDS, "door_rear", "door_rear_int", ctx), 1)}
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


def rear_door(side, index):
    return f'''CompartmentDoorInfo {I("doorrear" + side)} {{
 AnimDoorIndex {index}
 ContextName "Passenger{side.upper()}"
 EntryPositionInfo PointInfo {I("entryrear" + side)} {{
  PivotID "passenger_getin"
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


BENCHES = prefab("KAT1_benches", "VehParts", f'''GenericEntity : "{{278E487E19D82680}}{CORE}Vehicle_Cargo_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Benches"])}
  }}
  SCR_BaseCompartmentManagerComponent "{{2CD4A765A7D52986}}" {{
   DoorInfoList {{
{indent(rear_door("r", 2), 4)}
{indent(rear_door("l", 3), 4)}
   }}
   CompartmentSlots {{
{indent(nl.join(troop(s) for s in TROOPS), 4)}
   }}
  }}
  ActionsManagerComponent "{{2CD4A765B4482F53}}" {{
   ActionContexts {{
{indent(nl.join([context("door_rear", "door_rear", "0 0 0", 1.1, "0 180 0"), context("door_rear_int", "door_rear", "0 0.4 0.2", 0.6), *(context("passenger_" + s, f"passenger_{s}_idle", "0 0.05 0", 0.3) for s in TROOPS)]), 4)}
   }}
   additionalActions {{
{indent(game_action("SCR_OpenVehicleStorageAction", "storage", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_rear"], chr(10) + ' "Sort Priority" 16'), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B812962B17E60B}}" {{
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

# ---------------------------------------------------------------- wheels and axles. Axles must use the engine's own IDs for the first two, or the empty default ones stop the simulation
AXLE_IDS = "4D8B26DF957A8E1C", "4D8B26DF8CF2F3D8"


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
    front = i == 0
    steering = f'''Steering Steering {I("steering0")} : "{{68D2AC912EAFE640}}{CORE}Configs/Steering/Steering_Hydraulic_Truck.conf" {{
  SteeringRatio 32
 }}''' if front else f'''Steering Steering {I(f"steering{i}")} : "{{2D65BD5AB26950B0}}{CORE}Configs/Steering/Steering_NonSteeringAxle.conf" {{
 }}'''
    kingpin = f'''
 KingpinAxes {{
  AxisPosition {I("kingpin")} {{
   PivotID "v_rotator_l01"
  }}
 }}''' if front else ""
    # chosen so that the empty truck stands as in the model: spring = load of the wheel without its own mass / travel down. Dampers about a quarter of critical
    return f'''Axle "{{{AXLE_IDS[i]}}}" {{
 TorqueShare 0.5
 HasHandbrake {int(not front)}
 Differential Differential Diff_0{n} {{
  Parent "Diff_Centre"
  Type LSD
  Ratio {FINAL_DRIVE}
  Strength 0.6
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
 {steering}
 Suspension Suspension {I(f"susp{i}")} {{
  MaxSteeringAngle {33 if front else 0}
  SpringRate {(210, 151)[i]}
  CompressionDamper {(9500, 7500)[i]}
  RelaxationDamper {(14000, 11000)[i]}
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
  Stiffness {(12000, 8000)[i]}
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


# 188 kW from the source; the speeds of the engine, torque and ratios are estimates: 90 km/h at 2650 rpm in the last gear
FINAL_DRIVE = 7.0
GEARS = "6.9 4.1 2.6 1.7 1.25 1"
MASS = 9600      # empty weight with crew and fuel, source 9.15 to 9.6 t
WHEEL_SOUNDS = (("L_01", "l01", "{58B4EAD8230C865B}", "l_1"), ("R_01", "r01", "{18D4C82EFFAAFD6D}", "r_1"), ("L_02", "l02", "{C1AA53413EEBB7CB}", "l_2"), ("R_02", "r02", "{81CA71B7E24DCCFD}", "r_2"))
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
slots = nl.join(wheel(s, i) for i in range(1, len(AXLES) + 1) for s in "LR")

BASE = prefab("KAT1_Base", "", f'''Vehicle : "{{E03D5609EEA6E03D}}{CORE}Wheeled_Truck_Base.et" {{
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
{indent(nl.join(light_slots), 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(nl.join(surfaces), 4)}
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
   Object {ref(XOB["Body"])}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {MASS}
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
{indent(cargo("Passenger_m01", "r01", "passenger_m_idle", 4, "Passenger, middle"), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "MAN KAT1 5 t"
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
     SizeZ 8.6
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
   m_fFuelConsumption 45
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
{indent(zones, 4)}
   }}
   m_vFrontalImpact 0 1.2 3.66
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Engine Engine Engine {{
     Inertia 1.9
     MaxPower 188
     MaxTorque 820
     RpmMaxPower 2500
     RpmMaxTorque 1600
     Steepness 20
     RpmRedline 2650
     RpmMax 2850
     Output "Clutch"
    }}
    Clutch Clutch Clutch {{
     MaxClutchTorque 1800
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
     Differential Diff_Centre {{
      Parent "Gearbox"
      Type LSD
      Ratio 1
      Strength 0.8
      Output0 "Diff_01"
      Output1 "Diff_02"
     }}
    }}
    Axles {{
{indent(nl.join(axle(i) for i in range(len(AXLES))), 5)}
    }}
    TyreModel Pacejka2002 {I("pacejka")} : "{{3A2522678B881097}}{CORE}Configs/Pacejka/Pacejka2002_Truck_80s.conf" {{
     NominalLoad {MASS * 9.81 / 4:.0f}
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
{indent(nl.join(PROCS), 4)}
   }}
  }}
  Andx_KAT1DoorComponent {I("doors")} {{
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
    RegisteringComponentSlotInfo Cargo {{
     PivotID "v_root"
     MergePhysics 1
     Prefab {ref(BENCHES)}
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
{indent(nl.join(CONTEXTS), 4)}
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
VARIANTS = [prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
   }}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
    EntitySlotInfo Canvas {{
     PivotID "v_root"
     Prefab {part}
    }}
   }}
  }}
 }}
}}''') for name, title, part in (("KAT1_5t", "MAN KAT1 5 t", '""'), ("KAT1_5t_canvas", "MAN KAT1 5 t (canvas)", ref(CANVAS)))]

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
