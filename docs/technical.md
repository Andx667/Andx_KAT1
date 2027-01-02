# Technical notes

!!! info "You do not need this page to play, to run a game or to build a mission"

    It is for people who want to change the mod or build on it, and for those who want to know how close it is to the real truck.

Sizes, sources and test results are in the [plan](https://github.com/Andx667/Andx_KAT1/blob/main/model/PLAN.md).

## Files

- **Prefabs:** `KAT1_Base` holds everything the trucks share. `KAT1_7t_Base` and `KAT1_10t_Base` replace what differs. The nineteen versions add canvas, benches, supplies, tank unit, radio cabin, mines and gun. `KAT1_MiV_85` is the trailer. `RETIRED` in `build_addon.py` names four former versions with an open bed that only older missions and saved games still use.
- **Generated:** `tools/build_addon.py` writes materials, prefabs, animations and import settings. `TRUCKS` in it holds axles, mass, engine, springs and dampers of each type. Resource IDs come from the file path and never change.
- **Models:** the 7 t and 10 t have their own body, canvas, benches, rear lamps and wreck. Cab, wheels, gun, ring and hatch come from the 5 t.

## Components

Whatever is called `Andx_Core...` comes from **Andx Core**, the shared base of our vehicle mods.

| Component | Task |
| --- | --- |
| `Andx_CoreDoorComponent` | Cab doors |
| `Andx_KAT1HatchComponent` | Roof hatch |
| `Andx_CoreWarningLampsComponent` | Warning lamps on the dashboard |
| `Andx_CoreMirrorsComponent` | Live pictures in the mirrors |
| `Andx_KAT1MarkingsComponent` | Number plate, tape, load class and tactical sign. Plate, tape and sign come from `Andx_CoreMarkingsComponent`, symbols and load class are its own |
| `Andx_CoreWinchComponent` | Winch: which end is out, pull, brakes while winding. Server and driver apply the force |
| `Andx_CoreHookComponent` | Hook that is carried and attached, draws the cable |
| `Andx_CoreHitchComponent` | Coupling at the rear of every truck: where it is, which trailers fit and how heavy they may be |
| `Andx_CoreTrailerComponent` | Trailer: couple, brakes, lamps, support wheel |
| `Andx_KAT1MineLayerComponent` | Takes mines from the truck, lays and arms them |
| `Andx_KAT1CanvasComponent` | Canvas up or down, its colour, rear flap |
| `Andx_CoreFlagComponent` | Convoy flag |
| `Andx_CoreWindowCoversComponent` | Covers on windows and headlamps, keeps the headlamps off |
| `Andx_KAT1CommandPostComponent` | Command post and workshop: tailgate, ladder, door, light; only on the command post antennas and spawn point |
| `Andx_KAT1CabinLockComponent` | Locks the seats in the cabin while its door is closed |
| `Andx_KAT1CabinGetOutAction`, `Andx_KAT1CabinJumpOutAction` | Getting up in the cabin: puts the player behind the chair |
| `Andx_CoreMG3Component` | Moving parts, belt and reload of the MG3 with the gunner's hands |
| `Andx_CorePartComponent` | Parts that disappear or burn out on a wreck |

## Movement on every machine

Clients do not run `EOnFrame` for vehicles that they do not simulate themselves. Doors, hatch, command post and carried items therefore move by a timer (`CallLater` with delay 0). The server decides on the states, each machine shows the movement.

## LOST in the command post

`BWAR_BMSComponent` of the Bundeswehr Mod sits on the truck, seats `Passenger_l1` and `Passenger_r1`. Its screen component on `VehParts/KAT1_Shelter_Screen.et` finds it by itself, the four actions use the contexts `bms` and `bms_power`. The glass is a model of its own (`model/desk_screen.py`), because the component hides the whole entity while LOST is off; the standby picture behind it belongs to the room. All of it is in `LOST...` in `tools/build_addon.py`. An update of the Bundeswehr Mod that renames these classes breaks the prefab.

## Conflict

`Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf` adds the trucks to the vehicle catalogue of the Bundeswehr Mod. `DEPOT` in `build_addon.py` lists the versions that depots offer, `price()` sets supplies and rank. Prices follow the game's own trucks. `Andx_CoreDepotSlot.c` keeps parts without physics out of the game's check for a free parking slot.

A scenario needs a `SCR_CampaignFaction` that uses this catalogue. The factions of the Bundeswehr Mod itself are not made for Conflict.

## Mirrors

Each mirror has a pane in front of its glass and a camera at it. It runs only for a local player seated in the cab, near the glass and looking its way. `MIRRORS` in `build_addon.py` sets direction, field of view, size, range and pictures per second. The cameras have the numbers 11 to 13. In our test both side mirrors together cost the driver about 5 to 8 % of the frame rate.

The player's view exposes the picture once more. `Mirror_View.emat` therefore leaves the light as it is, and `Mirror.emat` has `DisablePrexposure 0`.

## Trailer

The game has no trailers. The server stores which truck the trailer hangs on and gives the trailer to the driver of this truck. The server repeats the drive with the driver's inputs and corrects what differs, so both of them need the coupling. On each a ball joint (`PhysicsJoint`) holds the eye of the drawbar on the coupling. Its points count from the centre of mass, not from the origin.

Coupling and trailer belong to Andx Core, so trucks and trailers of different mods fit together without needing each other. A truck needs `Andx_CoreHitchComponent`, a trailer `Andx_CoreTrailerComponent` and the action `Andx_CoreCoupleAction` at its drawbar.

| Type | For | Joint |
| --- | --- | --- |
| `JAW` | Drawbar eye in a jaw with a pin. All KAT1 and the MiV 85 | Turns in every direction |
| `PINTLE` | Ring on a hook (NATO) | Turns in every direction |
| `BALL` | Light trailers | Turns in every direction |
| `FIFTH_WHEEL` | Semitrailers | Turns to the sides, nods up to 15 degrees, leans up to 4 degrees |

`m_eTypes` of the truck may hold several types, `m_eType` of the trailer is one. `m_fMaxMass` is the heaviest trailer in kilograms, 0 means any. The KAT1 pulls up to 20,000 kg. `m_fMaxAngle` of the trailer says how far it may fold in reverse. If something does not fit, the action tells the player why.

The support wheel is a pair of small invisible rollers without grip. The game crashes when a car has no driver's seat, so the trailer has one that is locked.

## Crew

The driver uses the pose and movements of the game's Ural 4320. The steering wheel stands where the hands of that pose are, with the column at 25 degrees.

## Differences from the real truck

- The benches of the 10 t are an addition for the game, and so is the third tank on its tanker. No photo shows the tank unit on the 7 t either, but a model maker sells it like that.
- The right mirror stands further ahead than on the photos. Otherwise the pillar would hide it from the game's driver. The mirrors show a little more than flat glass would.
- The brake lights come on during blackout too.
- The convoy flag always blows towards the rear of the truck, whatever the wind. Through an open door the cloth may show.
- The command post has no awning, and its two units at the front end of the cabin are only for show.
- The mine that comes with the truck is a simple stand-in.
- There is no orange beacon and no reversing lamp, because no photo shows them on a KAT1.
- The winch pulls with 49 kN when the cable is wound up and with up to 61 kN when it is pulled out, as on the real one.

## Estimates

No reliable public figures were available for these, so they may change:

- Engine torque, gear ratios, springs, dampers and centre of mass
- Steering angle of the second axle of the 10 t
- Position of the right mirror, direction and field of view of all mirrors
- Winding speed of the winch, place and size of the convoy flag
- Cut, colour and straps of the window covers
- Antennas and equipment of the command post, the whole inside of the workshop
- Weight of the tank unit, centre of mass of the trailer, distance between the mines
- Prices in Conflict: steps between 5 t, 7 t and 10 t, 100 more for the MG3, 100 for the trailer
