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


# ---------------------------------------------------------------- materials: plain colours until step 5 of the plan
for name, colour, rough, metal in (("Paint_Green", "0.075 0.105 0.05", 0.75, 0), ("Rubber", "0.02 0.02 0.021", 0.9, 0), ("Dark_Steel", "0.035 0.037 0.035", 0.6, 0.3), ("Canvas", "0.085 0.095 0.06", 0.95, 0),
                                   ("Lamp", "0.7 0.7 0.66", 0.15, 0), ("Light_Orange", "0.7 0.15 0.01", 0.3, 0), ("Light_Red", "0.5 0.01 0.01", 0.3, 0), ("Plate_White", "0.6 0.6 0.6", 0.6, 0)):
    MATERIAL[name] = emat(name, Color=colour + " 1", RoughnessScale=rough, MetalnessScale=metal)
MATERIAL["Glass"] = emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, Cull="none", AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
XOB = {n: model("KAT1_" + n) for n in ("Body", "Wheel", "Canvas")}

# ---------------------------------------------------------------- moving parts driven by a signal: bone, kind, axis (0 right, 1 up, 2 forward), range, seconds
MOVES = {"Door_L": ("v_door_l01", "Rotation", 1, 75, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -75, 0.7)}
PAP = {n: animation(n, *v, XOB["Body"]) for n, v in MOVES.items()}
SUSPENSION, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
PROCS = [proc(s + "01", SUSPENSION, [f"v_wheel_{s}01", f"v_suspension_{s}01", f"v_rotator_{s}01"]) for s in "lr"]
PROCS += [proc(f"{s}0{i}", ROLL, [f"v_wheel_{s}0{i}"]) for i in range(2, len(AXLES) + 1) for s in "lr"] + [proc(n, ref(PAP[n]), [v[0]]) for n, v in MOVES.items()]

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
            *(context(p, p, "0 0.15 0.1", 0.3) for p in ("driver_idle", "passenger_m_idle", "passenger_r_idle"))]
ACTIONS = [game_action("SCR_EngineAction", "engineon", f'"{{FEEF05EC7DFE19F2}}{CORE}Configs/Actions/EngineOnAction.conf"'), game_action("SCR_EngineAction", "engineoff", f'"{{B67160046438840C}}{CORE}Configs/Actions/EngineOffAction.conf"')]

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
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     FuelType Diesel
     MaxFuel 270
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
bones = {*BODY["bones"], *BODY["points"]}
for path in sorted(written):
    text = (ROOT / path).read_text(encoding="utf-8")
    if text.count("{") != text.count("}"):
        bad.append(f"unbalanced braces: {path}")
    bad += [f"{path}: broken link to {t}" for g, t in re.findall(r'"\{([0-9A-F]{16})\}([^"]*KAT1[^"]*)"', text) if names.get(g) != t]
    bad += [f"{path}: unknown pivot {b}" for b in re.findall(r'PivotID "([^"]+)"', text) if b not in bones]
print(f"{len(written)} files, {len(names)} registered resources")
sys.exit("\n".join(bad) if bad else 0)
