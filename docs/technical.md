# Technical notes

For people who want to change the addon or build on it. Sizes, sources and test results are in the [plan](https://github.com/Andx667/Andx_KAT1/blob/main/model/PLAN.md).

## Files

- **Prefabs:** `KAT1_Base` holds everything the trucks share. `KAT1_7t_Base` and `KAT1_10t_Base` replace what differs. The twelve versions add canvas, benches and gun.
- **Generated:** `tools/build_addon.py` writes materials, prefabs, animations and import settings. `TRUCKS` in it holds axles, mass, engine, springs and dampers of each type. Resource IDs come from the file path and never change.
- **Models:** the 7 t and 10 t have their own body, canvas, benches, rear lamps and wreck. Cab, wheels, gun, ring and hatch come from the 5 t.

## Components

| Component | Task |
| --- | --- |
| `Andx_KAT1DoorComponent` | Cab doors |
| `Andx_KAT1HatchComponent` | Roof hatch |
| `Andx_KAT1WarningLampsComponent` | Warning lamps on the dashboard |
| `Andx_KAT1MirrorsComponent` | Live pictures in the mirrors |
| `Andx_KAT1MarkingsComponent` | Number plate, tape and tactical sign |
| `Andx_KAT1PartComponent` | Parts that disappear or burn out on a wreck |

## Mirrors

Each mirror has a pane in front of its glass and a camera at it. It runs only for a local player seated in the cab, near the glass and looking its way. `MIRRORS` in `build_addon.py` sets direction, field of view, size, range and pictures per second. The cameras have the numbers 11 to 13.

The player's view exposes the picture once more. `Mirror_View.emat` therefore leaves the light as it is, and `Mirror.emat` has `DisablePrexposure 0`.

## Crew

The driver uses the pose and movements of the game's Ural 4320. The steering wheel stands where the hands of that pose are, with the column at 25 degrees.

## Estimates

- Engine torque, gear ratios, springs, dampers and centre of mass
- Steering angle of the second axle of the 10 t
- Position of the right mirror, direction and field of view of all mirrors
