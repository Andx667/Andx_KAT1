# For mission makers

This page is for people who build missions in the **Arma Reforger Workbench**. Players and Game Masters need nothing from here.

## Place a truck

The prefabs are in `Prefabs/Vehicles/Wheeled/KAT1`. Drag one into the world. What each version offers is on the page [Vehicles](vehicles.md).

??? info "Names of all 20 prefabs"

    | Vehicle | Prefab |
    | --- | --- |
    | 5 t (troops) | `KAT1_5t_canvas.et` |
    | 5 t (troops, MG3) | `KAT1_5t_canvas_MG3.et` |
    | 5 t (flatbed) | `KAT1_5t_flatbed.et` |
    | 5 t (flatbed, MG3) | `KAT1_5t_flatbed_MG3.et` |
    | 7 t (troops) | `KAT1_7t_canvas.et` |
    | 7 t (troops, MG3) | `KAT1_7t_canvas_MG3.et` |
    | 7 t (flatbed) | `KAT1_7t_flatbed.et` |
    | 7 t (flatbed, MG3) | `KAT1_7t_flatbed_MG3.et` |
    | 7 t (mines) | `KAT1_7t_canvas_mines.et` |
    | 7 t (tanker) | `KAT1_7t_tanker.et` |
    | 7 t (tanker, MG3) | `KAT1_7t_tanker_MG3.et` |
    | 7 t (repair) | `KAT1_7t_repair.et` |
    | 7 t (command post) | `KAT1_7t_command.et` |
    | 10 t | `KAT1_10t.et` |
    | 10 t (MG3) | `KAT1_10t_MG3.et` |
    | 10 t (troops) | `KAT1_10t_troops.et` |
    | 10 t (troops, MG3) | `KAT1_10t_troops_MG3.et` |
    | 10 t (tanker) | `KAT1_10t_tanker.et` |
    | 10 t (tanker, MG3) | `KAT1_10t_tanker_MG3.et` |
    | MiV 85 mine laying trailer | `KAT1_MiV_85.et` |

    `KAT1_Base`, `KAT1_7t_Base` and `KAT1_10t_Base` are only the foundation of the others. Do not place them.

    `KAT1_5t.et`, `KAT1_5t_MG3.et`, `KAT1_7t.et` and `KAT1_7t_MG3.et` are the troop trucks starting with the canvas down. They were versions of their own up to 1.3.0 and are still there, so that older missions and saved games keep working. For new missions take the troop trucks and switch **Fitted** off.

## How a truck starts

Select the truck in the **World Editor** and open the component in its object properties.

| Component | Setting | Effect at the start |
| --- | --- | --- |
| **Andx_KAT1CanvasComponent** | **Fitted** | Canvas up or down |
| | **Removable** | Off: nobody can put it up or take it down |
| | **Camouflage** | Flecktarn canvas instead of olive |
| | **Flap Closed** | Rear flap closed |
| **Andx_KAT1CommandPostComponent** | **Set Up** | Command post or workshop set up |
| | **Door Open** | Cabin door open, only while set up |
| **Andx_CoreFlagComponent** | **Flag** | Blue or green convoy flag |
| **Andx_CoreWindowCoversComponent** | **Fitted** | Covers on windows and headlamps |
| **Andx_KAT1MarkingsComponent** | see below | Number plate and signs |

## Number plate and signs

![Tactical sign on the front of the cab](images/sign.jpg)

All of it is in **Andx_KAT1MarkingsComponent**. The truck updates front and rear together.

| Setting | Effect | Example |
| --- | --- | --- |
| **Plate Number** | Six digits after `Y-` | `201955` |
| **Plate Taped** | Both plates are covered with olive tape at the start | off |
| **Symbol** | Sign in the frame | `Transport`, on the repair truck `Maintenance` |
| **Echelon** | Unit size above the frame | `Company` |
| **Left** | Up to 2 characters left of the frame | `2` |
| **Right** | Up to 3 characters right of the frame | `7` |
| **Load Class** | Number in the ring on front and doors: 15 (5 t), 20 (7 t), 25 (10 t), or none | `15` |
| **Dark Sign** | Black instead of white, for light paint | off |

Letters A-Z and digits work. Any other character leaves an empty space.

**Symbols:** air defence, armour, artillery, engineers, headquarters, infantry, maintenance, mechanised infantry, medical, reconnaissance, signals, supply, transport, FDGO Ultras, an empty frame, or none.

`FDGOUltras` is the sign of the FDGO Ultras. The mark on top of it is the unit size `Company`. With both texts empty it looks like the original.

!!! tip "One prefab per unit"

    To use the same settings in several missions, create your own prefab that inherits from a KAT1 version and set the values there.

## Conflict

Neither this mod nor the Bundeswehr Mod brings a Conflict scenario with the Bundeswehr as a side. In your own scenario the trucks appear by themselves at **light vehicle depots** if your faction

1. is a `SCR_CampaignFaction`, and
2. uses the vehicle catalogue of the Bundeswehr Mod, `Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf`.

[Vehicles](vehicles.md) lists prices and ranks. Fourteen trucks and the trailer are offered, because a depot of the game has only 20 places for the vehicles of all mods.
