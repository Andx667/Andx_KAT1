# Plan and data

What is still open, the decisions that hold, the sizes with their sources, and every estimate. How the mod works is in [technical.md](../docs/technical.md), what is untested for players in [known-limits.md](../docs/known-limits.md), working rules and lessons in [CLAUDE.md](../CLAUDE.md). The history of each step is in git.

## Open

**Tests**
- Several players on a server: list in `../kat1_testserver/CHECKLIST.md`
- Saved games, all components
- Conflict: a whole match, a scenario with the Bundeswehr as a side, respawn at the command post, salvage with the repair truck (the action did not appear in a short test, not on the game's M923A1 either)
- Mines: spacing of 8 m, running out of mines, mines of other mods, rough ground
- Rain, other maps than Arland, AI drivers and AI gunner

**Faults and gaps**
- Brake lights come on during blackout
- Axles do not move with the wheels
- Louvres on the rear wall of the cab are missing
- The stand-in mine should come from another mod one day

**Ideas, nothing decided**

| Idea | Pictures in `refs/mns` | Remark |
| --- | --- | --- |
| Tipper 7 t, type 453 | Kipper 1 to 3, 280 | medium effort |
| 10 t with loading crane, type 464 | 10to 3, 52 | medium as a fixed crane |
| Folding bridge carrier, type 455 | FSB 1 to 3, 314 | very high effort, only if the bridge can be laid |
| Decontamination truck 7 t | Entgiftungsanlage, 21 | no use in the game yet |
| Bridge trailer | 14 | can build on the MiV 85 |
| Mines visible on the chute, moving canvas flap, awning and medical cabin on the shelter | | |

**Missing references:** belt box on the ring mount, benches in the bed, bed from above, reversing lamp, orange beacon, flag on a KAT1, inside of a workshop cabin.

## Decisions of Andx
- Side boards open one by one, only on beds without canvas.
- Winch on every type that really has one, load class number on every truck: 15 (5 t, photo 8327), 20 (7 t, 2320), 25 (10 t, 2681).
- Orange beacon only with a good photo of one on a KAT1. None found in the 1,255 pictures of `refs/mns` or on the web.
- Every KAT1 can tow the MiV 85. The truck only carries the mines, they are fed into the trailer. One soldier on the trailer is enough.
- Convoy flags: blue, green on the last vehicle, on the driver's side ([flyer "Achtung Kolonne"](https://www.bundeswehr.de/resource/blob/5953136/84b91075922e2eef574177979934370d/flyer-achtung-kolonne-data.pdf)). Yellow and black and white are not confirmed and left out.
- Canvas: olive by default, camouflage is a setting. It can be put up and taken down on every 5 t and 7 t with a bed, also with the load of mines, which always starts with it up. Not on 10 t, tanker and cabins.
- No versions that differ only in the canvas: one troop truck each for 5 t and 7 t. The four former open ones (`RETIRED` in `build_addon.py`) stay as files for missions and saved games.
- Supplies only on beds without benches: 1000 (5 t), 1500 (7 t), 2500 (10 t). The repair truck is the exception with the 350 of the game's station.
- Cabin: tailgate folds down, ladder and antennas come out only while it is set up. White map board.
- Conflict: only entries in the catalogue of the Bundeswehr Mod's faction, no scenario of our own, no trucks for the US side. 15 of 20 vehicles are offered at depots, because a depot has 20 places for all mods.
- Own choices, not from Andx: supplies are lost with the truck, the repair truck has the tactical sign `Maintenance`.

## Sizes
Sources: Ulrichs Referenzbilder, [5 t](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-5t-mil-gl/), [7 t](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-7t-mil-gl/), [10 t](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-10t-mil-gl/). In brackets: in the game, where it differs.

| | 5 t, type 451 | 7 t, type 452 | 10 t, type 454 |
| --- | --- | --- | --- |
| Length, width | 8.02 m, 2.50 m | 8.62 m, 2.50 m | 10.12 m, 2.50 m |
| Height of cab, canvas | 2.89 m, 3.47 m (lowered 3.17 m) | 2.90 m, 3.52 m (3.48 m) | no canvas |
| Wheelbase | 4.50 m | 3.80 + 1.40 m | 1.93 + 3.67 + 1.40 m |
| Bed inside | 5.01 x 2.38 m | 5.61 x 2.38 m (5.67 x 2.40 m) | 7.11 x 2.38 m (7.17 x 2.40 m) |
| Weight empty, loaded | 9.15 t (9.6 t with winch), 14.3 t | 11.3 t (11.7 t with winch), 18.7 t | 13.8 t, 25.4 t |
| Engine | Deutz F8L413F, 188 kW (256 hp) | Deutz BF8L413F, 320 PS (235 kW) | the same as the 7 t |
| Speed, tank | 90 km/h, 270 l | 90 km/h, 270 l | 90 km/h, 270 l |
| Seats | 3 + 14 on benches | 3 + 16 | 3 + 20 |

- All: ground clearance 0.42 m, fording 1.20 m, tyres 14.00 R 20. The source gives 1600 rpm for the 5 t's power, which looks low for a rated speed. For the 7 t it gives 253 kW and 320 PS, which do not fit together; the sign on a truck in `refs/mns` (DSC04153) says 320 PS.
- Measured on photos of the 5 t, about 5 cm off: bumper 1.41 m ahead of the front axle, bed ends 2.11 m behind the rear axle, side boards from 1.50 to 2.32 m.
- **Winch:** Rotzler 7000H/2-58 after its rating plate: 49, 55 and 61 kN, 40 m of 14 mm rope.
- **Tanker 10 t:** "Tankanlage 4600", two tanks and a pump, after `refs/mns` 10to 1. The 7 t with one tank of 2,300 l is our own version; a model maker sells a 7 t with the whole unit.
- **MiV 85:** measured in `refs/024 ...` with the wheel (1.26 m) and the plate (0.52 m) as scale, about 5 cm off.
- **Cabin:** FM2 (Dornier, Zeppelin), 4.25 x 2.20 x 2.07 m, outside, roof and inside measured in `refs/fm2`.
- **MG3:** bore 0.33 m above the plate of the ring. The gun with cradle, bracket and box is the model of kingstonlee96 (CC BY 4.0, `third_party/`), wanted by Andx instead of our own and the same as on the Unimog; its notch and bead are a little wider than real, so that they show on a screen. Roller, brake and clamp are measured on close-ups of the same mount. Its gun rest is left out: it had no use in the game.
- **Gunner:** swings round the mount with the gun. Further than 5 degrees to the right or 25 to the left the hips go through the ring, so `LimitsHoriz` is -20 5; seat `Offset 0.05 0 0.051`: gun and gunner stand 41 mm (`AHEAD`) further forward than on the Unimog, by so much is this ring wider. Aiming does not turn the ring, A and D do.
- **Guide cross** at the rear, on four photos: plate 270 mm, bars 52 x 240 mm.

## Measured in the game
Workbench, one player, flat ground. Compare with these after changes to mass, engine or springs.

| | 5 t | 7 t | 10 t |
| --- | --- | --- | --- |
| 0 to 60 km/h | 11 s | 12 s | 18 s |
| Speed reached | 90 km/h | 87 km/h, still rising | 76 km/h, still rising |
| Braking | from 80 in 3 to 4 s | from 87 in 33 m | from 60 in 15 m |
| Turning circle, centre of the truck | 17 m | 18 m | 20 m |

- Wheels stand within 2 cm of the model on all three.
- Off road the 5 t does 27 to 33 km/h with 17 people.
- Winch: an unbraked 10 t pulls itself at 0.4 m/s.
- Trailer: gap at the coupling below 2 mm in Workbench, on a server below 6 cm forward and up to 12 cm in reverse, tested up to 28 km/h.
- A mine leaves the 5 t with about 60 % of its hull, as the game's mine does.
- Repairing the engine of a 5 t from 30 % to full costs 9 supplies.
- Both side mirrors together cost 5 to 8 % of the frame rate.

## Estimates
No source was found for these.

- **Heaviest trailer of 7 t and 10 t:** 20 t with brakes, taken from the 5 t. For the 5 t with winch an owner lists 20,000 kg braked and 3,000 kg unbraked ([kat-1.de](http://kat-1.de/kat.html)). A former Patriot radar carrier on the 8x8 is registered with only 9,000 kg, but weighs 28 t empty ([KAT-Forum](https://kat-forum.de/viewtopic.php?f=12&t=2579)). In the game trailers brake with the truck, so the braked figure counts

- **Driving:** torque (5 t 820 Nm, 7 t and 10 t 1080 Nm) and its share per axle, rated speed 2500 rpm, gear ratios, final drive 7.0, springs, dampers, centre of mass, track width, fuel consumption 45, steering angle of the 10 t's second axle (24 against 33 degrees)
- **Underside:** springs, arms, dampers, drive shafts, air tanks, gearbox, battery and tank position, course of the exhaust pipes, carrier of the spare wheel, coupling
- **Cab:** sizes by eye; floor and seats up to 10 cm off, because the crew sits in the pose of the Ural; underside of the hatch, its handle, layout and wording of unreadable warning lights
- **Close-up parts of the cab:** checked by eye against the full-size photos `refs/commons/front_left` and `front_right`, not measured: wipers (two equal arms, upright blade held in its middle), stone guard (two upright bars, three across), oblong net fittings with a staple, hinge leaves with clipped corners, feet and clamp of the mirrors, flange of the indicators. Still guessed: profile of the window rubber, inside and screws of the headlamp, knuckles of the hinges, number of net fittings on the right door, washers, all weld seams. The farther levels have the same wipers, guard and fittings in a simpler form, on all types
- **Close-up parts of wheels, chassis and bed** (`wheel_closeup.py`, `chassis_closeup.py`): shapes by eye from `refs/ulrich` 034, 035, 042, 077, 079, 123, 154 and 166, places and sizes from the coarse parts. Guessed: brake chambers and their hoses, course of the air and fuel pipes, straps of the silencer, inside of the rear lamps, all weld seams, number of rivets in a group, depth of the pressed swages, depth of the tyre profile
- **Close-up parts of the cabin** (`cabin_closeup.py`): places and sizes from the coarse parts, because the photos of the cabin (`refs/fm2`) were not at hand. Guessed: depth and shape of the openings in the castings, section of the chain links, heads of rivets and bolts, bent edges of the roof steps, knobs of the lids
- **Sharpness of chassis and bed** in pixels per metre: 5 t 466 and 511, 7 t 422 and 356, 10 t 407 and 333. The beds of 7 t and 10 t stay below 400, because tank and benches share their sheet. Undersides have half of that
- **Close-up parts of the trailer** (`miv_closeup.py`, `miv_details.py`): shapes by eye from `refs/024 ...`, places and sizes from the coarse parts, about 1 cm off. Guessed: course of the hoses and cables where another part hides them, place of the horn, marker lamp at the rear (only the left one is on a photo), weld seams, underside of the engine. Sheet `Trailer` 343 pixels per metre, not the 400 aimed at. Left out: writing on the hydraulic tank, the makers' names
- **Close-up parts of the tank units** (`tank_closeup.py`): shapes by eye from `019 ...` (see SOURCES.md), _DSC2655 to 2709 (10 t), places and sizes from the coarse parts. Guessed: everything on the 7 t that differs (closed branch on the manhole, pressure vessel, leads to the valve), pipes behind the pumps, back of the hose reels, course of the leads, rings in the floor for the hooks, weld seams. Left out: the makers' names
- **Mirrors:** place of the right one, direction and field of view of all
- **Bed:** all benches, planks from above, amount of dirt. Camouflage of the 7 t is that of the 5 t stretched by a tenth, on the 10 t repeated on the third board; roof parts of the 5 t come from a 7 t
- **Canvas:** camouflage in the middle of the roof and at the front, look of the rolled up flap
- **MG3 mount:** stand under the gunner, how the lid opens, order and times of the reload, recoil (`KICK` in `tools/build_addon.py`, between the game's mounted M60 and its M2)
- **Signs and flag:** size and place of the tactical sign on the tailgate, place and size of the flag holder
- **Window covers:** windscreen cover in one part, straps at the pillars, colours, caps on the headlamps in one size. The brackets around windscreen and door windows are on the photos (`refs/commons/front_left`)
- **Winch:** winding speed, places where the rope leaves on 5 t and 7 t
- **Tank units:** width of the tanks, weight (10 t 1.2 t empty, 7 t 1.6 t with fuel), places of gauges, valve and pressure vessel
- **MiV 85:** weight 2.9 t, centre of mass, springs, weight of a mine (7.5 kg), spacing, size of the cages, arms of the wheels, underside, inside of the chute
- **Command post:** width and front of the two units at the front end, antennas, places of racks, right desk, map board, clock, distribution board. The monitor is of today: Andx wanted a modern, larger one for LOST instead of the tube of the photos
- **Repair truck:** the whole inside (`workshop_room.py`)
- **Conflict:** prices follow the game's trucks (transport 200, tanker 160, repair 125, command 420 from sergeant, ammunition 380 from corporal); own are the steps between 5 t, 7 t and 10 t, 100 more for the MG3 and 100 for the trailer

## Where to look in `refs/mns`
Sources and rights of all folders: [SOURCES.md](refs/SOURCES.md).

| Subject | Pictures (file number) |
| --- | --- |
| Dashboard, steering wheel, pedals, floor | 7 t Kipper/2: 4758 to 4764, 4770 to 4774, 4895 to 4899; 10 t 3: IMG_0214, 0840, 0841 |
| Seats, rear wall, roof hatch from inside | Kipper/2: 4759, 4765 to 4767, 4797; 10 t 3: 0842, 0847 |
| Doors from inside, passenger side | Kipper/2: 4756, 4768, 4769, 4800 to 4808; 10 t 3: 0839, 0856 |
| Engine bay behind the cab, batteries | Kipper/2: 4740 to 4750, 4873 to 4891 |
| Roof from above | 7 t FSB 1: 5103 to 5109, 5124, 5125 |
| Underside, axles, springs | 5 t 1: 8351 to 8358, 8416; Kipper/2: 4705 to 4711, 4843 to 4848; FSB 1: 5118 to 5123, 5132 to 5138 |
| Every part of the 5 t outside | 5 t 1: 8303 to 8444 |
