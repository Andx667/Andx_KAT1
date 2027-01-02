# Andx' KAT1 (Andx_KAT1)

Arma Reforger mod: the Bundeswehr's KAT1 trucks, made by scripts like the Fennek. Own project of Andx.

- **Prefix** `Andx_KAT1`, seed for resource IDs `Andx_KAT1:`. Never change either after the first release
- **Hard dependency**: Bundeswehr Mod (`59673B087BFF710C`). Refer to its files, never copy them
- **Andx Core** (`FF96AC6B3F21D326`, `../Andx_Core`): scripts shared with the other vehicle mods, called `Andx_Core...`. Change them there, and test the other mods as well. It has to be on the Workshop before a version of this mod that uses it is published
- **Read first**: `model/PLAN.md` (open points, decisions, sizes, estimates), `docs/technical.md` (how it works) and the lessons in `../Andx_Fennek/CLAUDE.md`
- **Two working copies**: `../Andx_KAT1` stays on `main`, releases are uploaded from there. Work happens in `../kat1_dev`, a git worktree of the same repository

## Goals (Andx, for all of their mods)
- Highest possible quality in textures, models and features, without forgetting user experience and actual playability.
- Where feasible, choose the server authoritative solution: the server decides and simulates, clients send inputs and show the result.

## Rules
1. `addon/` is the only part that gets published. Model scripts exist once, in `model/`.
2. Never edit generated files, change the script that writes them.
3. Reference photos are for measuring only: not in git, not published. Add every new one to `model/refs/SOURCES.md`.
4. Mark guesses in `model/PLAN.md` under Estimates. Say what was tested and how. The plan is no diary: when a step is done, remove it there, keep lessons here and leave the history to git.
5. Commit, push, merge or publish only when asked. Every release is a GitHub release first, then the same commit goes on the Workshop under the same version number (see Releases in `CONTRIBUTING.md`). Work on a branch, one topic per pull request. The guide goes online only through the workflow `docs.yml`, started by hand.
6. Changes that players notice also belong in `docs/` and `workshop/`, all in English only.

## Build
1. `blender -b --factory-startup -P model/build_kat1.py` writes `kat1_5t.blend` and pictures in `model/renders` (`-- fast` leaves the pictures out, `-- 7t`, `-- 10t` or `-- miv` builds the others)
2. `blender -b --factory-startup model/kat1_5t.blend -P model/export_kat1.py` writes the FBX files and `model/export/manifest.json`; the same with `kat1_7t.blend` and `kat1_10t.blend` writes `manifest_7t.json` and `manifest_10t.json`, with `kat1_miv.blend` `manifest_miv.json`
3. `blender -b --factory-startup model/export/kat1_export.blend -P model/bake_surface.py`, then the same with `kat1_export_7t.blend`, `kat1_export_10t.blend` and `kat1_export_miv.blend`, always after 2: second UV set, baked maps, FBX files again (1.5 minutes; close Workbench first: it takes the graphics memory, then it lasts 3 to 7). After a change to nothing but gun or ring: 2 with `-- gun`, 3 with `kat1_export_gun.blend`, 5 with `Gun`, about 2 minutes, all other models and sheets stay as they are
4. `blender -b --factory-startup model/kat1_5t.blend -P model/mirror_panes.py` writes the live glass of the mirrors and `manifest_mirrors.json`: only after a change to the mirrors
5. `python model/make_textures.py [Paint] [Truck] [Bed] [Front] [Truck7] [Bed7] [Truck10] [Bed10] [Trailer] [Gear] [Gun] [Cab] [Dials]` writes the textures; they can run side by side, three at a time; `python model/make_sign_textures.py` for plates and signs
6. `python tools/build_addon.py` writes materials, import settings, animations and prefabs. `tools/enf.py` holds the helpers from the Fennek
7. `python tools/workbench.py start`, then `import`, `tool <command>` (`Andx_KAT1NetApi.c`). It has its own profile folder and uses port 5790, so it can run next to another Workbench: one Workbench took both 5775 and 5776

- `python tools/workbench.py import .xob` builds only the models: use it after a change to a single type.
- If Workbench crashed, its CrashReporter keeps port 5790 and the next start hangs. End that process first.
- Scripts in `WorkbenchGame` load only when Workbench starts, those in `Game` also with `validate`.
- After `tool stop` wait 4 s before importing or playing, or the game does not start.

## Model: how the scripts fit together
- Metres, +Y forward, +X the truck's right, ground at Z 0, origin midway between first and last axle.
- `model/build_kat1.py` takes its sizes from `TYPES`: 5 t, 7 t, 10 t; `pick(a, b, c)` chooses a value per type, `SIX` and `EIGHT` mark parts only the 7 t or 10 t has. The front axle is at y = 2.25 in every type, so cab, gun, camouflage, seats and action points in front are the same numbers everywhere; only what lies behind differs.
- Close-up parts of the cab (issue 16), 5 t, 7 t and 10 t: `model/cab_closeup.py` makes parts marked `fine` for level 0 of the body; the parts they replace are marked `coarse` and stay in the levels behind, which are the former levels 0 to 3. The outside of the cab has a sheet of its own, `Front`, baked with the 5 t only: a part of the 7 t or 10 t goes on it only if it is identical to that of the 5 t (`front_parts.json`), and takes its places from there (`front_uv.npz`). So after a change to the front export and bake the 5 t first, then 7 t and 10 t. As long as the inside of the cab is unchanged, bake the 5 t with `bake_surface.py -- body`: the inside keeps its places from the last full bake (`cab_uv.npz`), wheels and gun stay. Afterwards restore the other `.fbx` files of the 5 t, which the export has written without their places on the sheets. The log must say `without a twin on the 5 t 0` for every shared sheet.
- Close-up parts of chassis and bed: `model/chassis_closeup.py`, run after `cab_closeup.py` with a copy of the variables and in the same way (`fine`, `coarse`). `model/wheel_closeup.py` does it for the wheel, which therefore has one level more too; the spare wheel is part of the body. A change to either needs the full bake of the 5 t, then 7 t and 10 t.
- Measured on a GTX 1650 (4 GB), ten trucks of 1.2.0 against ten new ones in turns, three rounds, flat test world: from 10 m 1.2 to 1.4 ms more per frame on all three types (about 92 to 83 fps; 5 t in the meadow of GM Arland 46.5 to 44 fps), at 25 and 70 m within 0.12 ms. Graphics memory was not compared.
- The same for wheels, chassis and bed, 1.3.0 against the new ones: 5 t and 7 t no difference (within 0.2 ms), 10 t from 10 m 1.6 to 2.3 ms more (about 82 to 71 fps), at 25 and 70 m nothing. Body at the closest level: 254,000 triangles (5 t), 267,000 (7 t), 296,000 (10 t), wheel 24,400. If the 10 t has to get cheaper: the import setting `LODFactors` of the `.xob.meta` should move the step between levels, not tried yet.
- Measure with one Workbench open only: a second one took the numbers from 120 to 30 fps.
- Seen, older than this: the edges of side boards and tailgate are baked black where they touch the bed, which shows once they are open. Bake them open some day.
- A full bake packs the sheet Cab anew every time, even with the same model. 7 t and 10 t then have to be exported and baked again.
- Chassis and bed (issue 32): `Truck` holds frame and drive, `Bed` the bed (`BED_PART` in `export_kat1.py`), on 7 t and 10 t also tank and benches. On these sheets parts that repeat share one place (`twins()` in `bake_surface.py`, about half of all parts): same shape, colour and height, moved, turned by 180 degrees or mirrored. Large ones share only across the truck. So never paint something on these sheets that may appear once only, such as lettering: it needs a material of its own.
- Without the NVIDIA card a bake falls back to the processor and takes far longer: the log has to say `baking on OPTIX`.
- 7 t and 10 t add only their own models: body, canvas (not the 10 t), benches, rear lamps, wreck (`KAT1_7t_...`, `KAT1_10t_...`), on two sheets each, `Truck7`/`Bed7` and `Truck10`/`Bed10`. Wheel, gun, ring, hatch, the sheets Cab, Gear and Gun come from the 5 t. The inside of the cab takes its places on the sheet Cab face by face from the 5 t (`model/export/cab_uv.npz`), so after a change to the cab all types have to be exported and baked, the 5 t first.
- `TRUCKS` in `tools/build_addon.py` holds what differs in the game: axles, mass, engine, springs, dampers, share of the torque.
- Helper scripts share their variables with `build_kat1.py`. Give new ones names of their own: `winch.py` once overwrote `RY`, the middle of the roof ring, and hatch, MG3 and gunner of every truck moved to the tail.
- Small parts carry the property `size` (metres): the export drops parts below 0.12, 0.5 and 1 m from detail levels 1, 2 and 3. Set it by hand for many bolts in one mesh, and for parts that must stay visible from afar.
- Everything on a door is called `Door_..._L` or `Door_..._R`, on the tailgate `Gate_...`: the name decides which bone moves it.
- The cab interior is `model/cab_interior.py`, run by `build_kat1.py` with its variables. Parts are called `In_...`, on a door `Door_In_...`, on the wheel `Steering_...`: the name puts them on the baked sheet Cab. Instruments and labels use the drawn atlas `Dials`: areas in `ATLAS` (`camo_pattern.py`), drawing in `dials()` (`make_textures.py`).
- Small outside parts are in `model/outside_details.py`, run the same way.
- MG3, ring and hatch lid: `model/roof_gun.py`. The gun is the model of kingstonlee96 (`model/third_party`, CC BY 4.0: name them wherever the mod is published), sorted into parts by `load_gun()`; the same as on the Unimog, so make changes in both: `load_gun()`, `Andx_CoreMG3Component`, `KICK` and `hand()`. Bones: `w_root` post with box and lid, `w_turret_vertical` cradle, `w_gun` slides in it with every shot and carries sights, hands and moving parts, `w_belt_00` to `19` the rounds. The component moves them by the timeline of the reload; the game reloads, the server passes on only that it has begun. More in the lessons of `../unimog_dev/CLAUDE.md`. Plates and signs: `model/markings.py`, pictures by `model/make_sign_textures.py`; the materials are slots that `Andx_KAT1MarkingsComponent` exchanges.
- Winch: `model/winch.py`. Tank unit: `model/tank.py`. Side boards have a bone each, parts are called `Bed_Board_...`.
- Convoy flag: pole by `model/flag_pole.py` (own manifest, no baking), cloth is the game's flag made smaller. Both are local entities that `Andx_CoreFlagComponent` spawns only while a flag is up.
- Window covers: covers of windscreen, door windows and headlamps, `blender -b --factory-startup model/kat1_5t.blend -P model/window_covers.py` (`-- pictures` for views) and `python model/make_window_cover_textures.py`, own manifest, no baking. Rays find what lies below and a taut skin is stretched over it. What the crew sees is a second surface on the panes, facing inwards: through the glass the reflection of the sky hides the cloth. `Andx_CoreWindowCoversComponent` spawns three local entities while they are fitted, the door covers on the bones of the doors, and keeps the headlamps off on the server. `tool covers 0|1`. After a change to the front of the cab run it again.
- Canvas: `model/canvas.py` exports cloth, bows and both states of the flap (own manifest); `build_kat1.py` only borrows the pieces for its pictures. `python model/make_canvas_textures.py` draws olive and camouflage. The sheet is the unrolled cloth, 6.6 m wide, no baking.
- Mine laying trailer with its stand-in mine: `model/miv.py`, run by `build_kat1.py -- miv`, exported by `export_miv.py`, which `export_kat1.py` runs. Sheet `Trailer`.
- Close-up parts of the cabin (issue 16): `model/cabin_closeup.py`, run by `shelter.py` for the command post only (`fine`, `coarse` as on the cab). Body, door, ladder and its rail have one level more, room, antennas and wreck do not: `CLOSE` in `export_kat1.py`, `levels()` in `export_shelter.py`. The repair truck uses the same models. The room of the command post has a sheet of its own, `Post`; the outside went from 220 to 320 pixels per metre, the room to 405. Ten command posts, old against new in turns, four rounds, GTX 1650: no difference at 10, 25 and 70 m (0.04 ms, scatter 0.2).
- Close-up parts of the trailer (issue 16): `model/miv_closeup.py`, run by `miv.py`. `noted()` there keeps every call of `lathe`, `studs` and `wires`, so that they can be made again with more sides; all other parts are copies with rounder edges. Only the body has one level more; mine and cages stay as they are. Ten trailers, old against new in turns, GTX 1650: at most 0.2 ms apart at 10, 25 and 70 m in the two quiet rounds of four, the others were disturbed by up to 16 ms, old and new.
- Close Workbench before a bake: it imports the half written `.fbx` files by itself, and the next import hangs.
- `tool spawn` removes the truck before it, unless a fifth word follows the direction (`keep`): needed to measure with ten.
- The workshop of the repair truck is the same cabin with another room: `model/workshop_room.py`, `build_kat1.py -- workshop`, sheet `Workshop`, its labels on the sheet `Radio` (`TAGS` in `radio_panels.py`), script `Andx_KAT1CommandPostComponent` without antennas.
- Look at the whole truck from above and behind after each change to the model, not only at the new part.

## Textures and pictures
- Camouflage: first UV set, traced shapes in `model/camo_pattern.py`. Painted parts that stay plain green are listed in `GREEN` in `export_kat1.py`. Plain colours are swatches: the order in `export_kat1.py` and `make_textures.py` must match.
- No noise and no weak gradients in the `_MCR` textures: the game multiplies strongly and the few steps show as pale blotches, contour lines or coloured bands. No folded or repeated UVs on large faces: they give stripes.
- A material that changes only on one side of a cloth means that the faces look the wrong way: the game draws only front faces, Blender's renders both.
- Previews for the Game Master are 4:3 and imported with the game's profile `TextureEntityPreview.conf` (sRGB), otherwise they are squashed and too bright. `python model/game_pictures.py KAT1_7t` takes a single one, `thumbnail` the picture for the Workbench launcher.
- `model/game_pictures.py` takes names of scenes (`details`, `types`) or trucks. Without a valid argument, also when another script loads it, it takes all pictures again.
- Game Master pictures: `python model/game_pictures.py previews`, then `build_addon.py` and import `.edds`.

## Vehicle in the engine
- Signals the game sets on a vehicle, for `animation(..., game=...)`: `speed` in km/h, `fuel1` in litres, `engineOn` 0 or 1, `engineRPM`. There is none for temperatures or air pressure. `tool signal <name>` reads one. A tank without `m_fInitialFuelTankState` starts with 30 litres.
- The game has examples for more axles: M923A1 and Ural 4320 (three), LAV-25 (four). The first two axles use the engine's fixed IDs `4D8B26DF957A8E1C` and `4D8B26DF8CF2F3D8`, further ones have IDs of their own. The base for trucks is `Prefabs/Vehicles/Core/Wheeled_Truck_Base.et`.
- The truck hovering or thrown up after spawning means a collider is in the wrong place. `matrix_world` ignores `o.location` until the object is in the scene: set the matrix itself.
- Spring rate = load of the wheel without its own mass / `MaxTravelDown` gives the stance of the model.
- `GetBoneIndex` returns numbers that can be negative. Only -1 means that there is no such bone.
- Turning parts: game angle = minus the Blender angle about the same axis. Look at them half way: a tailgate that turned 180 degrees the wrong way looks right when open. `tool trace` names the collider at a point.
- An animation graph knows only certain door numbers: the UAZ-469 gunner 2 and 3. With others the soldier never gets in, without an error message.
- Hands do not fit the wheel: move the wheel (`GRIP` in `cab_interior.py`), not the pose. The pose belongs to the Ural's wheel.
- Crew pose of the Ural, measured from the seat point: hands 0.42 m ahead and 0.47 m up, toes up to 0.9 m ahead and 0.25 m down.
- Gunner on a ring: turret component and moving bones belong to the weapon entity, only the ring to the mount, as on the HMMWV. Otherwise the ring never turns.
- Mirrors: `MIRRORS` in `build_addon.py` holds direction, field of view, size, distance, pictures per second and range. A render target fills every surface on its entity, so each mirror has a pane of its own. The player's view exposes the picture once more: `Mirror_View` leaves the light as it is and `Mirror` has `DisablePrexposure 0`, otherwise it is white by day.
- Lamps that only glow (`_Light_Convoy`, `_Light_Dials`, `_Light_Warn_...`) are thin copies in front of the unlit parts, without hit box. Blackout uses the light type SearchLight.
- When the truck is destroyed the game swaps only the body for `KAT1_..._Wreck`. Attached parts need `Andx_CorePartComponent` (hides or swaps them). The wreck has no bones or points, so whatever stays attached sits at the origin of the truck: `KAT1_Mount_Wreck` is modelled in the truck's coordinates.
- An attached part has a destruction handler of its own that may hide it (`m_bAllowHideWreck`), now before, now after our burnt model comes. Give both the same model.
- Colliders of two attached units push each other away and the truck jumps: those of the room belong to the body of the cabin, the room keeps only FireGeo (without any geometry the game logs an error).
- A door of a cabin that people must not walk through: collider with usage `Vehicle`, 2.5 cm clear of floor and frame, `RigidBody` with `SimState Collision`, `ModelGeometry 1`, `Kinematic 1` in its prefab and `MergePhysics 1` in its slot. Without the last one it pushes against its own truck, which then trembles at up to 0.5 m/s for good. The collider follows `OverrideTransformLS`. A part hidden on the wreck keeps its collider: `Andx_CorePartComponent` switches it off.
- The stairs of the cabin have no collision, and nobody gets up the 1.6 m by walking or jumping (0 of 7). So **Get in** has to stay at the rear, next to the one at the seats. Tried and given up: steps or a slope of 34 to 48 degrees, on `VehicleComplex` or `Vehicle`. Soldiers got up now and then, mostly not (0 of 8). One walk that works proves nothing: repeat it from several places.
- Nothing between x 0.82 and 1.20 above the rear tyres below 1.44 m: so high they come with the springs pressed in. The plates with holes once hung there; the real ones sit on the frame.
- A list of points (`array<vector>`) in a prefab is read wrongly: use single vector attributes.
- `AddChild` moves a light: set its place afterwards with `SetOrigin`, in world coordinates.
- Settings in the Game Master's window: one more entry in `Configs/Editor/AttributeLists/Edit.conf` and a class like `Andx_KAT1CanvasEditorAttribute`. `tool canvas 1` calls it (open the Game Master first).
- Supplies: `stacks()` and `SUPPLY_STORE` in `tools/build_addon.py`, only on beds without benches. GM Arland starts with supplies switched off: `tool supplies on`, then `tool supplies 600` fills the truck. Wait 1.5 s between two supply actions, the game updates the numbers late.

## Command post and repair truck
- LOST (Bundeswehr Mod) runs on the monitor of the desk: `Room_Monitor` in `shelter_room.py`, its glass `model/desk_screen.py` from `kat1_shelter.blend` (`manifest_screen.json`, no baking), prefab parts `LOST...` in `build_addon.py`. It draws only for a local player in one of its seats.
- The spawn point draws a white wall in the Game Master: `m_fHeight 0` on its area mesh.
- `SetCompartmentAccessible` does not keep anyone out, a lock component does (`Andx_KAT1CabinLockComponent`).
- The game lets nobody spawn at a vehicle that is not exactly at rest. Never use `ALWAYS_ACTIVE` in tests: the vehicle then trembles for good. `tool rest park`, then `tool rest` shows it; `tool spawnpoints 1` allows spawning at radio vehicles and lists the points.
- The game shows a repair only to a soldier with a repair kit in the hand: `tool kit` gives one to the test soldier (call it twice). `health Engine_01 0.3` damages.

## Trailer
- The game has none. `PhysicsJoint.CreateBallSocket` counts its points from the centre of mass of each body, and joined bodies do not collide.
- A car without a driver's seat crashes the engine, so the trailer has a locked one. It needs two axles with the fixed IDs (see Vehicle in the engine).
- Do not give a vehicle the Ural's vehicle animation (`URAL_vehicle.asi`): it sets `v_body` to the place it has on the Ural, 0.9 m further ahead. Colliders and lamps stay, so it looks as if those were wrong.
- Mines: collider on layer `MineTriggerFire`, wheels on `MineTrigger` from 2 cm above the ground. With an `ArmingTime` on the trigger the mine never goes off: wait first, then `ActivateTrigger`.

## Conflict
- Vehicle depots: entries in `BWAR_Vehicles_EntityCatalog.conf` with spawner data only (`DEPOT`), price and rank by `price()` under the game's ID `{5EDC86E4AF8908B6}`. A new ID without a type counts as props. Light depots take cars and trucks, heavy ones `TRAIT_ARMOR`; each has 20 places for all mods.
- The game's check of a parking slot fails with a script error, half a second each, for every entity without physics: `Andx_CoreDepotSlot.c` in Andx Core lets it pass them. `CTI_Campaign_Arland.ent` as world of the test server is Conflict.

## Server
- Test everything that moves or acts on a server with a client: Workbench is both at once and hides the faults. `python ../kat1_testserver/run.py` does it in about two minutes, with the imported addon, no packing needed, Workbench closed: joining late, command post with door, seats and side boards, rear winch with the tailgate, MG3 gunner, supplies. `wtDiag` only walks in and around the cabin. It must not use the folder of the Workshop mods: the released KAT1 lies there and is taken instead of the working copy; the script says so if that happens. A test that moves a soldier has to press the keys (`SetActionValue`), `SetMovement` does nothing for a player. Not covered: several players, driving, trailer. Never publish its helper `KAT1_NetTest`.
- The game as `-server` listens on all addresses, `-bindIP` has no effect. The script therefore runs a copy of the game that the firewall does not let anybody reach: answer its question with Cancel. Without `-noBackend` the server throws the client out, because both use the same Steam account.
- Clients never get `EOnFrame` or `EOnFixedFrame` for vehicles they do not simulate, `EntityFlags.ACTIVE` does not help. Move visible things with `CallLater(Tick, 0, true, owner)` and remove it in `OnDelete`.
- Get out with the animation ends 45 cm in front of the seat, whatever `OverrideExitPositionInfo` says. In the cabin that is inside the desks: on a client the player could not move any more, without an error message. Our own actions use `GetOutVehicle_NoDoor` (`STAND` in `build_addon.py`). After every change to seats walk away from them, on a client.
- The server keeps simulating a vehicle that a client drives and corrects the client. Joints, forces and brakes must work on both: `IsOwner() || Replication.IsServer()`.
- The game brakes a car that stands still, also with a driver. `GetPersistentHandBrake` is what the driver has set.
- Do not use replicated signals (`AddOrFindMPSignal`). They take their value from the owner of the vehicle: while a player sits at the wheel (turret: at the gun), the server's changes are lost, without an error message. A signal registered only at its first use also loses the first change. Keep values in `Andx_CoreSignalsComponent.Set(vehicle, signal, value, pace)`, server only.
- `animation(..., secs)`: for a part whose signal changes in every frame use 0. The smoother starts again with every change, the part stands still and jumps at the end. Measure the bone, not the signal: both looked right at the end.
- A new spawn is refused with `NOT_ALLOWED_TIMER` until the respawn timer has run out.

## Test commands
- Points for actions: a large radius covers its neighbours, and a greyed out action counts too (Get in at the closed cabin door hid the door, the ladder and the winch). Hide what cannot be done there, keep the radius small, and test by looking: `view` tells what the game offers. To turn the view by script: on foot `SetHeadingAngle` and `GetInputContext().SetAimingAngles`, in a seat `GetInputContext().SetLookAtAngles`, all in radians.
- Flat world for driving tests: `worlds/Tests/TestFramework/Autotest_GameMode_Plain.ent`. `spawn prefab x z yaw keep` leaves the vehicle before it, `pick "x z"` takes the nearest, `trailer` prints the state of trailer and mines, `mine prefab x z depth` lays an armed mine, `hitch` and `fuel` test coupling and tanker.
- Open the Game Master (`tool gm KAT1`) first, or the world stands still.
- Test in the flat world and in the Game Master: some faults show only in one. Spawn only on a free place, a second truck in the same spot pushes the first away.
- `tool walk "x y z dx dz seconds [crouch]"` lets a soldier walk in the truck's coordinates, `tool seat` says where he got to: shows what people can walk through. `tool trace` also finds colliders that stop only bullets.
- `tool input <action> <value> <seconds>` holds an input like a player, `tool input Turret` lists names; `tool act N` starts an action, `tool gun` prints the state of the gun.
- After getting in, the game refuses getting out for 6 to 7 seconds.
- Measure the frame rate by switching between with and without several times: it drifts by a third within a minute.
- `tools/build_addon.py` needs Python 3.12 or newer; the one inside Blender (`5.3/python/bin/python.exe`) works. The glowing disc of the headlamp (`Lamp_White`) is translucent, so that the lamp behind it shows while it is off.
- Take a picture of every scene that is measured: in GM Arland bushes and hedges hid the trucks from 25 m on and the numbers meant nothing. The flat test world has ground from 0 to about 200 in x and z and starts at night (`tool time 13`).
