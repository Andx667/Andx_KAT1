# Andx' KAT1

Bundeswehr KAT1 trucks for Arma Reforger, by [Andx](https://github.com/Andx667).

![KAT1](workshop/preview.jpg)

| Type | Wheels | Versions |
| --- | --- | --- |
| 5 t | 4x4 | Benches or empty flatbed for supplies, both with a canvas that goes up and down, with or without MG3 |
| 7 t | 6x6 | Benches or empty flatbed for supplies, both with a canvas that goes up and down, with or without MG3, load of mines, command post, repair truck, fuel tanker |
| 10 t | 8x8 | Empty flatbed for supplies, troop benches or fuel tanker, with or without MG3 |

Every truck can tow the mine laying trailer MiV 85.

All have Flecktarn paint, a working cab with live mirrors, blackout lights, a winch, a tailgate with steps, and changeable plates and signs.

**Get it:** [Workshop page](https://modiscover.eu/mod/A006DFB3BF480ADF), or search for it in the Workshop of the game.

**Requires** the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C) (about 4 GB) and Andx Core, the shared base of our vehicle mods.

**Status:** works in Workbench and on a local dedicated server with one connected player. Not tested with several players. See the [known limits](docs/known-limits.md).

## Quick start

1. Install Arma Reforger and Arma Reforger Tools. Subscribe to the Bundeswehr Mod in the game's Workshop. Put the repository `Andx_Core` next to this one.
2. In the Workbench launcher, add the existing projects `Andx_Core/addon/addon.gproj` and `addon/addon.gproj`, then open the second.
3. Run `python tools/workbench.py import` to build the resources.
4. Place a prefab from `Prefabs/Vehicles/Wheeled/KAT1` in the World Editor.

## More

- [User guide](https://andx667.github.io/Andx_KAT1/): all vehicles, and separate parts for players, Game Masters and mission makers
- [Contributing](CONTRIBUTING.md): tools, folders and rules
- [Origin](ORIGIN.md): how the model was made by an AI, and its sources
- [Technical notes](docs/technical.md): prefabs, components, mirrors
- [Plan and data](model/PLAN.md): sizes, sources, test results

## License

[Arma Public License](LICENSE): non-commercial use in Arma games only, with attribution.

Exception: the MG3 is based on [Mg3 Machine Gun](https://sketchfab.com/3d-models/mg3-machine-gun-50075494a92b4400a18a5217dae822d2) by kingstonlee96 and stays under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see [its license note](model/third_party/mg3_kingstonlee96/LICENSE.md).

A fan project, not affiliated with or endorsed by Bohemia Interactive, MAN, Rheinmetall or the Bundeswehr.
