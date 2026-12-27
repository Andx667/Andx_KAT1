# Plan and data

## Decisions (2026-12-26)
- Name `Andx_KAT1`, title "Andx' MAN KAT1". The Bundeswehr Mod is required (faction, crew).
- Order: 5 t, then 7 t, then 10 t. All share the cab.
- First release: flatbed with and without canvas, troop seats, MG3 on the roof ring, plates and signs, Flecktarn. No supplies.

### Decisions for the second round (2026-12-27, answers of Andx)
- **Side boards** open one by one, only on open flatbeds: plain bed and tanker. Later special versions build on the flatbed.
- **Winch** on every type that really has one.
- **Load class number** on every truck: 15 (5 t, photo 8327), 20 (7 t, 2320), 25 (10 t, 2681).
- **Orange beacon:** left out. Wanted on every truck, but only with a good photo. None of the 1,255 pictures in `refs/mns` seen so far and no web search showed one on a KAT1; shops only sell pole mounts "for MAN KAT".
- **Tanker:** 10 t with two tanks after `refs/mns` 10to 1. The real one is out of service.
- **MiV 85:** a trailer that works. Every KAT1 can tow it; mines are carried in the truck and fed into the trailer. One soldier on the trailer is enough. The mine is a simple stand-in of our own, to be replaced by one of another mod. If towing cannot be made to work, the trailer becomes a prop.
- First release when this list is done, by Andx. The server test comes later.

## Steps
1. [x] References and measurements
2. [x] Rough model to scale
3. [x] Skeleton, colliders, first drive in Workbench
4. [x] Cab interior (below), 14 seats on benches in the bed, canvas open at the rear with bows, front and rear lamps, turning steering wheel, tailgate that opens with fold-out steps
5. [x] Detailed outside and surfaces with Flecktarn (below)
6. [x] Corrections of the outside after `refs/mns` (below)
7. [x] Functions: MG3, number plates with tape, tactical signs (below)
   - [x] Working mirrors (2026-12-27, also in the Fennek): live picture in both side mirrors and the kerb mirror, only for a player in the cab who looks their way. Two mirrors at once cost about 5 to 8 % of the frame rate (Workbench, Arland, by day). Tested on the 5 t by day and night, 7 t (as passenger, and as a wreck) and 10 t (by day), one player
   - [x] Steering wheel moved to the hands of the crew pose, column 25 degrees instead of 20
8. [x] 7 t, type 452 (below)
9. [x] 10 t flatbed, type 454 (below)
10. [x] Features for all three types: blackout lights, wreck, dashboard lighting and warning lamps, roof hatch that opens (below)
11. [x] Guide in `docs`, Workshop texts, license
12. [x] Game Master list with preview pictures
13. [x] Truck: load class number, folding side boards, winch (below)
14. [x] Tanker 10 t (below)
15. [x] Trailer trial: a 5 t on a ball joint behind the 10 t. At 30 km/h, in bends, braking and reversing the gap stayed under 1 mm, so the MiV 85 is a working trailer
16. [x] MiV 85: trailer, stand-in mine, laying (below)
17. [ ] Release (Andx), test with several players (local server test done 2026-12-27)
18. [ ] Later: see "Ideas for later"

## Data, Lkw 5 t mil gl (MAN type 451, with winch 461)
Source: https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-5t-mil-gl/

| | |
| --- | --- |
| Length | 8.02 m, chassis 7.58 m |
| Width | 2.50 m |
| Height | cab 2.89 m, canvas 3.47 m (lowered 3.17 m) |
| Wheelbase | 4.50 m |
| Ground clearance, fording | 0.42 m, 1.20 m |
| Bed inside | 5.01 x 2.38 m |
| Weight | 9.15 t empty (9.6 t with winch), 14.3 t loaded |
| Engine | Deutz F8L413F, air cooled V8, 188 kW (256 hp) at 1600 rpm as the source has it (check, looks low for the rated speed) |
| Speed, tank | 90 km/h, 270 l |
| Tyres | 14.00 R 20 |
| Winch | only type 461: Rotzler, 49 kN, 30 to 40 m by source, cable to front or rear, drum on the right between rear wheel and storage box |
| Crew | 2 to 3 |

Measured from photos (error about 5 cm): bumper 1.41 m ahead of the front axle, bed ends 2.11 m behind the rear axle, side boards from 1.50 to 2.32 m. Track width is an estimate.

## Driving, tested in Workbench on 2026-12-26 (single player, Arland and the flat test world)
| | |
| --- | --- |
| Top speed | 90 km/h on the flat |
| 0 to 60 km/h | about 11 s, empty |
| Turning circle | about 17 m, centre of the truck, on grass |
| Braking from 80 | 3 to 4 s |
| Stance | wheels within 2 cm of the model |
| Seats | driver and two passengers get in and out through the doors |

Also tested: all 17 seats filled, a man in and out at the tailgate (he then stands in the bed, as on the Ural), low and high beam, rear lights and indicators at night, 27 to 33 km/h off road with 17 people. The driver's hands follow the steering wheel.

The tailgate opens and closes by its action, swings outwards, its collision moves along, boarding works with it open, 35 km/h with it open.

Not tested: switches used by a player, the tailgate in multiplayer, storage at the tailgate, a real player's key presses, AI drivers, multiplayer, damage, a loaded truck.

Estimates in `tools/build_addon.py`: engine torque 820 Nm at 1600 rpm and rated speed 2500 rpm, gear ratios, final drive 7.0, springs and dampers, centre of mass, places of tank and battery. The benches (14 seats, 45 cm high) are a part of their own; no photo shows them. No reversing lamp yet: not found on the photos. Engine sound and crew poses are those of the game's Ural 4320.

## Detailed outside (2026-12-26)
Modelled after the photos: tyre tread, rims with nuts and hubs, wheel arch trim, doors with pressed fields, engine door, battery box and air intake on the left, spare wheel with ladder on the right, front panel, corner pods, headlight cages, tow gear, mirrors, wipers, frame around the roof ring, ribbed storage boxes, exhaust, axles with springs, arms and dampers, pressed side boards with lashing eyes and latches, mudguards, tailgate, coupling, marker cross, canvas with rope.

| Triangles | near | far |
| --- | --- | --- |
| Body | 53,000 | 2,700 |
| One wheel | 6,300 | 1,000 |
| Canvas | 5,200 | 500 |

Estimates, hardly visible on the photos: springs, arms, dampers, drive shafts, air tanks, coupling, carrier of the spare wheel. Axles do not move with the wheels yet. Louvres on the rear wall of the cab are missing.

## Cab interior (2026-12-26)
Built after the pictures of a 5 t and a 10 t in `refs/mns` (list below): instrument panel, warning lights, heater, steering column, pedals, driver's seat, bench, lockers, roof hatch from below, door linings, first-aid box, extinguisher. The speedometer follows the speed, the fuel gauge the tank, the oil temperature rises within about 15 seconds after the engine starts (the game has no temperature); air pressure stands at a fixed value.

Estimates: sizes measured by eye from pictures without a scale; floor and seats up to 10 cm off, because the crew sits in the pose of the Ural; underside of the hatch; layout and wording of the warning lights where the pictures are not readable; fuel consumption 45. On purpose different from the original: white cross on green on the first-aid box (the red cross is a protected sign), no maker's names on the plates. Missing: switches do nothing, warning lights and instruments do not light up at night, hatch and windows do not open.

## Surfaces (2026-12-26)
Flecktarn traced from rectified photos of four trucks (right, left, front, rear); the roof by eye after pictures of a 7 t. Three baked sheets of 4096 pixels: Truck (outside of the body), Cab (inside of the cab) and Gear (wheels, canvas, benches), for rounded edges, dirt in recesses, dust low down and on top, chipped edges. Tested in Workbench on Arland by day: near, 45 m, about 115 m, from above, tailgate open, driving. Not tested: night, rain, the wreck, other maps.

Estimates: colour and wear of the bed's planks from above (the photos show them from below), amount of dirt, plain olive canvas. The new pictures of the 5 t show a camouflaged canvas, most others a plain one. Decided on 2026-12-26: it stays plain; since 2026-12-27 camouflage is a setting.

## What the pictures in `refs/mns` are good for
| Subject | Pictures (file number) |
| --- | --- |
| Dashboard, steering wheel, pedals, floor | 7 t Kipper/2: 4758 to 4764, 4770 to 4774, 4895 to 4899; 10 t 3: IMG_0214, 0840, 0841 |
| Seats, rear wall, roof hatch from inside | Kipper/2: 4759, 4765 to 4767, 4797; 10 t 3: 0842, 0847 |
| Doors from inside, passenger side | Kipper/2: 4756, 4768, 4769, 4800 to 4808; 10 t 3: 0839, 0856 |
| Engine bay behind the cab, batteries | Kipper/2: 4740 to 4750, 4873 to 4891 |
| Roof from above | 7 t FSB 1: 5103 to 5109, 5124, 5125 |
| Underside, axles, springs | 5 t 1: 8351 to 8358, 8416; Kipper/2: 4705 to 4711, 4843 to 4848; FSB 1: 5118 to 5123, 5132 to 5138 |
| Every part of the 5 t outside | 5 t 1: 8303 to 8444 |

## Corrections of the outside (2026-12-26)
In `model/outside_details.py`, after "MAN 5to/1" and the roof of a 7 t: hatch lid, grille, louvres and torsion bar on the roof; latches with chains, lashing eyes and hinges on boards and tailgate; kerb mirror, door hinges, cages on the indicators; filler neck, step and wheel chocks on the right; folding step on the left; jerrycans on both sides, spade, small convoy lamps, towing hook, rear plate below the cans. The damage zone of the batteries now sits in the lower box behind the left front wheel, the refuelling point at the filler neck.

Tested in Workbench on Arland by day: views from all sides, tailgate open, canvas version, driving. Not tested: night, rain, damage zones, refuelling at the new point (no action was listed there for a soldier without a fuel source).

Still different: eyelets around the windows are round studs instead of loops, the steps' steel ropes are plain rods, roof parts taken from a 7 t.

## Functions (2026-12-26)
Versions: `KAT1_5t`, `KAT1_5t_canvas`, `KAT1_5t_MG3`, `KAT1_5t_canvas_MG3`.

- **MG3** on a ring over the roof hatch. The gunner stands where the middle passenger sits, so the MG3 versions have no middle seat. The gun swings 20 degrees to each side, then the ring turns along; -12 to 45 degrees up and down; 200-round belts, four spare. Getting in and out at both cab doors, switching from the other cab seats.
- **Ring** after `refs/ring`: Bundeswehr pictures of KAT1 trucks with the mount, one of them manned, the same mount on the MULTI, and a kit of it. Gun on a post at the edge of the ring, bore 0.33 m above the plate, roller, brake lever, clamp, holder, rail and back rest. No part of gun or box touches ring or roof at 20 degrees to each side and -12 to 45 degrees (checked in Blender in steps of 10 to 15 degrees).
- **Sights of the MG3** checked against the Bundeswehr's close-ups (`refs/mg3`): range leaf with flared plate and V-notch, folding front stem with a roof-shaped bead and no ears, anti-aircraft sight folded down. Sight radius 430 mm ([Wikipedia](https://en.wikipedia.org/wiki/MG3)); line 88 mm above the bore, measured from two side views (82 to 91 mm). Notch and bead are a little wider than the real ones, so that they show on a screen. The range cannot be set, the anti-aircraft sight cannot be raised.
- **Number plates** front and rear (default Y-201 955). One action at either plate tapes over both or removes the tape, 5 seconds.
- **Tactical signs** on the cab front and the tailgate: symbol, unit size, two characters left, three right.
- Number, signs and tape can be set per vehicle and are written to saved games.

Tested in Workbench on 2026-12-26 (single player, Arland, by day), partly with the player's inputs held by a script: aiming down the sights, turning the ring past the limit, firing, reloading, getting in from both sides, getting out, switching between driver and gunner, tape on and off at both plates, all four versions from outside. Not tested: a real player's keys, multiplayer, night, saved games, wreck, AI gunner, other numbers and signs than the default.

Estimates: box for the belt and its bracket (none is visible on the pictures of the mount), stand under the gunner, how the lid opens (it lies on the left of the roof on a picture, no hinge is visible: taken as swivelling flat), size and place of the sign on the tailgate. On purpose different: roller, brake and clamp sit further from the gun, to leave room for the box. The hatch lid does not move: closed in versions without gun, open in the others.

## 7 t (2026-12-27)
Lkw 7 t mil gl, MAN type 452, 6x6. Versions: `KAT1_7t`, `KAT1_7t_canvas`, `KAT1_7t_MG3`, `KAT1_7t_canvas_MG3`. Source: https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-7t-mil-gl/

| | source | in the game |
| --- | --- | --- |
| Length, width | 8.62 m, 2.50 m | the same |
| Height | cab 2.90 m, canvas 3.52 m | canvas 3.48 m, as on the 5 t |
| Wheelbase | 3.80 + 1.40 m | the same |
| Bed inside | 5.61 x 2.38 m | 5.67 x 2.40 m |
| Weight | 11.3 t empty (11.7 t with winch), 18.7 t loaded | 11.75 t with crew and fuel |
| Engine | Deutz BF8L413F, 253 kW / 320 PS (the two do not fit together) | 235 kW, which is 320 PS; the sign on a truck in `refs/mns` (DSC04153) says the same |
| Speed, tank | 90 km/h, 270 l | 87 km/h in a wide curve and still rising, 270 l |

Same cab, wheels, gun, plates and signs as the 5 t. Different after photos (`refs/ulrich7`): third axle, longer bed, short storage box on the right, silencer further ahead, second exhaust pipe behind the tank, lamps between the rear wheels, rear plate on the left mudflap, no jerrycans on the left, no spade.

Tested in Workbench on 2026-12-27 (single player): stands level within 2 cm on flat ground, 0 to 60 km/h in 12 s, from 87 km/h to a stop in 33 m, turning circle about 18 m (centre of the truck), all 19 seats filled and driving with them, in and out at the bed and as gunner, firing, tape on both plates, tailgate, rear lamps at night. The 5 t was looked at again: its prefab has not changed in content. Not tested: multiplayer, a real player's keys, saved games, damage, wreck, off-road driving with load, the look from more than 50 m.

Estimates: torque 1080 Nm, share of the axles in the torque (40/30/30), springs and dampers, centre of mass, 16 seats on the benches, course of the right exhaust pipe below the truck, places of air tanks and drive shafts. The camouflage is that of the 5 t, stretched by a tenth along the bed: the photos of the 7 t show nearly the same scheme.

Fixed for both types: the sign on the tailgate now moves with it. Before, it stayed in the air when the tailgate was open.

## 10 t
Lkw 10 t mil gl, MAN type 454, 8x8, without the loading crane of type 464. Versions: `KAT1_10t`, `KAT1_10t_MG3` with an empty bed, `KAT1_10t_troops`, `KAT1_10t_troops_MG3` with benches. Source: https://www.ulrichwrede.de/rundgang-um-fahrzeuge/man-rmmv-familie/lkw-10t-mil-gl/

| | source | in the game |
| --- | --- | --- |
| Length, width | 10.12 m, 2.50 m | the same |
| Wheelbase | 1.93 + 3.67 + 1.40 m | the same |
| Bed inside | 7.11 x 2.38 m | 7.17 x 2.40 m |
| Weight | 13.8 t empty, 25.4 t loaded | 14.2 t with crew and fuel |
| Engine | Deutz BF8L413F, 320 PS | 235 kW, as in the 7 t |
| Speed, tank | 90 km/h, 270 l | 76 km/h in a wide curve and still rising, then the test field ended; 270 l |

The real one is an open cargo truck: no canvas, no seats in the bed. The benches (20 seats) are an addition for the game, because there are no supplies to carry. Both front axles steer, the second one less (24 against 33 degrees), so that all wheels roll around the same point.

Different from the 7 t after photos (`refs/ulrich10`, `refs/mns` 10to 2): fourth axle, three side boards, storage boxes behind the second axle, wheel chocks behind the right box, silencer below the left one with its open end pointing outwards, two jerrycans on the right.

Tested in Workbench on 2026-12-27 (single player): stands level within 2 cm, 0 to 60 km/h in 18 s, from 60 km/h to a stop in 15 m, turning circle about 20 m, all 23 seats filled and driving with them, in and out at the bed and as gunner, firing, tape, tailgate, load of the empty bed, lamps at night. The prefabs of 5 t and 7 t did not change through it.

Estimates: place of the right mirror (further ahead than on the photos, or the pillar hides it from the driver), direction and field of view of the mirrors, steering angle of the second axle, torque and its even share, springs and dampers, centre of mass, course of the exhaust pipe inside the frame, places of gearbox, shafts and air tanks. The winch came later (see "Winch, boards, tanker"). Camouflage: that of the 5 t on the two front boards, mirrored on the third.

## Blackout lights, dashboard, hatch, wreck (2026-12-27, all types)
- **Blackout lights:** the driver switches them with the light switch. White cross and two small red lamps at the rear; the normal lights go out, and switching those on ends blackout. Nothing at the front, because the photos show no lamp for it. Not solved: the brake lights still come on during blackout. AI drivers switch the normal lights on by themselves at night.
- **Dashboard:** the four gauges glow with the normal and the blackout lights. Warning lamps that work: high beam, indicators, handbrake, battery and oil pressure (engine off), cylinder head temperature (engine below half health). They are lit when somebody sits at the wheel or the engine runs. The other fields stay dark.
- **Roof hatch:** in versions without MG3 the lid lifts, swivels to the left and lies down where the version with the gun has it. Nobody can stand in it. Guess: the flat handle.
- **Wreck:** burnt body on its rims, driver's door open, without glass, canvas and benches. The MG3 on its ring stays on it as a burnt model.

Tested in Workbench (single player): all actions as driver, lamps by night, hatch from inside and outside, destruction by setting the health to zero, with crew on board. Not tested: multiplayer, damage by real weapons, single shot-out wheels, saved games.

## Winch, boards, tanker (2026-12-27)
Tested in Workbench on the flat test world, one player.

- **Winch:** Rotzler 7000H/2-58 after its rating plate: 49, 55 and 61 kN, 40 m of 14 mm rope. On all three types. Tested at both ends: take, attach, pull, stop, stow. An unbraked 10 t pulls itself at 0.4 m/s. Estimates: winding speed, places where the rope leaves on 5 t and 7 t
- **Side boards:** 5 t and 7 t four, 10 t six, each with a bone and an action of its own. Not with canvas, which is lashed to them
- **Load class:** ring on the front and on both sides, 15, 20, 25, can be changed or left out in the prefab
- **Tanker:** "Tankanlage 4600", two tanks and a pump. Refuels vehicles within 9 m like the game's tankers; tested with a 5 t beside it (920 to 902.5 l). The wreck takes the tanks with it. Estimates: width of the tanks, weight of the tank unit (1.2 t), places of the air tanks beside it

## MiV 85 (2026-12-27)
Trailer `KAT1_MiV_85` and the truck for it, `KAT1_7t_canvas_mines` with 72 mines. Model: `model/miv.py`, measured on the photos in `refs/024 ...` with the wheel (1.26 m) and the plate (0.52 m) as scale, about 5 cm off.

- **Towing:** ball joint between coupling and eye. The trailer rolls to the coupling by itself, at most 1.2 m/s. Coupled bodies do not collide, so a script stops the trailer at 50 degrees to the truck.
- **Mine:** a low poly stand-in with the effect of the game's M15. To be replaced by one of another mod.
- **Laying:** every 4, 6 or 8 m, up to 20 km/h, buried or on the surface, armed after 10 s.

Tested in Workbench (single player, flat test world):

| Test | Result |
| --- | --- |
| Coupling behind 5 t, 7 t and 10 t, uncoupling | works, eye within 1 mm |
| Bends left and right, reversing until the trailer stands at an angle, tight turn | gap below 2 mm, stops before it touches the truck |
| Operator gets in, lays, gets out | works, laying ends when the operator leaves |
| Laying | 4 and 6 m measured, 72 mines counted down, none above 20 km/h |
| 5 t rolls over a mine, on the surface and buried | goes off, hull at about 60 %, as with the game's mine |
| Lamps follow the truck, wreck, truck destroyed while towing | works, the trailer is let go |

Not tested: 8 m spacing, running out of mines, mines of other mods, rough ground, a second player, servers, saved games.

Estimates: weight (2.9 t) and centre of mass of the trailer, springs, weight of the mine (7.5 kg), spacing, size of the cages, arms of the wheels and underside, inside of the chute.

## Third round: shelter truck, convoy flags, canvas, loads (decided 2026-12-27)
Answers of Andx: no photos of the rear and right side of the shelter or of a flag on a KAT1, so these are guesses. Shelter stays closed for now. Command post and repair truck both. The repair truck may carry supplies, the only exception. Camouflaged canvas is a setting, not an entry of its own. Loads: pallets with crates, and fuel drums, two entries for each size. Release only after this round.

Order: flags, canvas, shelter with command post, repair truck, loads. Each step is built, tested and shown before the next.

1. **Convoy flags.** Blue on every vehicle but the last, green on the last, on the driver's side (flyer "Achtung Kolonne", https://www.bundeswehr.de/resource/blob/5953136/84b91075922e2eef574177979934370d/flyer-achtung-kolonne-data.pdf). Yellow for a breakdown is known only from forums, black and white for the leader is disputed: both left out. Action at the holder for anyone on foot: none, blue, green. All trucks, not the trailer. Cloth: the game's flag with its wind (`Flag_Base.et`, `FlagAnimationComponent`), blue and green exist. To try first: does it move on a driving truck, and can it be small enough? Otherwise a small flag of our own. Guess: place and size of the holder, no photo of a flag on a KAT1.
   - [x] Done 2026-12-27. The game's cloth at 0.28 of its size (0.56 x 0.28 m) works on a moving truck. Pole: `model/flag_pole.py`, script `Andx_KAT1FlagComponent`. Tested in Workbench, flat test world, one player: actions on 5 t, 7 t and 10 t, blue, green, down, truck facing four ways, driving, not offered from inside, gone with the wreck. Not tested: second player, late joiner, server, saved games, night. Picture for the guide still to be taken with the others of this round.
2. **Canvas.** Rear flap that an action opens and closes, after `refs/ulrich` canvas 13, 47, 49 and `ulrich7` 020; closed, nobody looks in or out at the rear, seats stay usable. Camouflaged canvas after canvas 45 to 47, 66 to 70, `ulrich7` 010, 025, 084 and `pigrp`. 5 t and 7 t.
   - [x] Done 2026-12-27. Model `model/canvas.py`, cloth `model/make_canvas_textures.py`: own sheet, unrolled, so no baking. The flap hangs inside the tailgate as in canvas_38. Script `Andx_KAT1CanvasComponent`, colour also as a setting in the Game Master's window for vehicles. Tested in Workbench, one player: flap on 5 t and 7 t, tailgate with closed flap, colour there and back through the Game Master's setting (called by the test tool, not clicked), not offered on trucks without canvas, wreck, all sides. Not tested: second player, late joiner, server, saved games, night, use of the flap from a seat in the bed.
   - Guesses: camouflage in the middle of the roof and on the front of the canvas, look of the rolled up flap.
3. **Shelter truck 7 t** after `ulrich7` 041: closed cabin on the flatbed inside the side boards, chains, two units at its front end, ladder at the rear. Sizes to settle on the photo: about 3.7 to 3.9 m long there; makers list 2.99 x 2.05 x 1.83 m (FM I) and 4.25 x 2.20 x 2.08 m (FM II), https://www.rheinmetall.com/de/produkte/mobile-funktionsraeume-und-shelter/aluminium-shelter. Sides from one photo, rear, right and roof are guesses until there are photos. One new baked sheet, own wreck, hit zone.
   - **Command post:** `COMM_TRUCK` with radio relay and the game's spawn point for radio vehicles (as `M923A1_command.et`). Deploying as a mobile command post works only in Conflict and needs a test there.
   - [x] Command post done 2026-12-27, not yet committed. The cabin is an FM2 (Dornier, Zeppelin), 4.25 x 2.20 x 2.07 m, after the photos in `refs/fm2`: outside, roof and inside are measured there. `model/shelter.py`, `model/shelter_room.py`, `model/radio_panels.py`, sheet by `model/export_shelter.py`, script `Andx_KAT1CommandPostComponent`.
   - Wishes of Andx on the way: tailgate folds down and the ladder comes out when set up, door opens, antennas only while set up, better interior with a white map board. Two operator seats, light and displays only while set up.
   - Tested in Workbench, one player: set up and pack up, door, both seats, locked while the door is shut, stands on six wheels, drives, packs up when driving off, night and day, wreck (cabin stayed on 5 of 5; before, the game hid it at times), spawn point off when packed and on when set up, truck comes to rest after driving, Game Master setting (called by the test tool, not clicked). In the Game Master spawning at radio vehicles is a setting of the session that is off by default: goes into the guide.
   - Tested on a local dedicated server with one client (see "Server test"): respawn, late joiner, seat, wreck.
   - Not tested: several players, saved games, Conflict, console, distant view of the interior.
   - Guesses: width and front of the two units at the front end, antennas, places of the racks, right desk, map board, clock, distribution board, screen, things on the desks. The awning is left out.
4. **Repair truck:** same cabin, other signs, with the game's repair station (`Vehicle_RepairBox_Base.et`). Repairs cost supplies where the game mode uses them, so it would need a supply store.
5. **Loads** as decoration on the open flatbeds: pallets with crates, fuel drums, from the game's files. Fixed, no supplies, gone with the wreck.

Tests for each: all types it is on, wreck, mirrors, distant views, Game Master entry with picture, log without new errors. Not possible here: several players.

## Server test (2026-12-27)
Packed addon on a local dedicated server, one game client on the same computer, Game Master on Arland. A test helper outside the addon (`../kat1_testserver/addons/KAT1_NetTest`, never publish) acted as server and player and logged what both sides see. Final build, all passed:
- Joining after the trucks were changed: command post, door, ladder, antennas, canvas colour and flap, flag, tape, coupled trailer are right at once.
- Changes by the server and actions by the client arrive on both sides; cab doors move for others.
- Tailgate and roof hatch while the client sits at the wheel: same movement on both sides, measured on the bones (second round, after the fixes below). Speedometer needle follows the speed on both.
- Client drives with the trailer up to 28 km/h, a soldier lays mines: gap at the coupling below 6 cm forward, up to 12 cm in reverse.
- Winch between two trucks, with and without a driver. Cabin seat. Respawn at the command post, 6.8 m behind the truck. Destroyed command post burns out on both sides.

Found there and fixed: nothing moved on clients (`EOnFrame`), the trailer was coupled only on the driver's machine and tore off, the winch crawled because the game brakes a standing car, a pulled truck rolled away afterwards.

Second round, found with the Fennek and fixed in both mods: tailgate, side boards and roof hatch did not react at all while a player sat at the wheel, because the engine takes replicated signals from the driver's computer (now `Andx_KAT1SignalsComponent`). The roof hatch did not swivel but jumped by 90 degrees at the end, also in single player, because of the smoothing in its animation. The side boards use the same action as the tailgate, but were not tried on their own.

Not tested: several players, bad connection, side boards, gun, lights and refuelling on a server, saved games, Conflict, consoles.

Guide cross at the rear: measured again on four photos after a remark by Andx: plate 270 mm, bars 52 x 240 mm, `model/guide_cross.py`.

## Fourth round: tanker 7 t, removable canvas, supply, repair, Conflict (decided 2026-12-27)
Andx: 0.1.0 is released first, without any of this. Then these together. Supplies are wanted now (replaces "no supplies" above). Nothing built yet; `addon/` stays untouched until 0.1.0 is out. **Changed by Andx on the same day:** the Workshop did not take the upload, so tanker 7 t, removable canvas, supplies and repair truck go with the first release 0.1.0, and so do the Conflict entries.

Found in the game's files (1.9):
- **Supply:** M923A1 cargo beds carry a resource container (`CARGO_VEHICLE`), stacks of boxes that show the load (`SupplyStack_Small_01_Vehicle_CanvasTruck.et`), vehicle type `SUPPLY_TRUCK`, label `TRAIT_SUPPLYSTORAGE_LARGE`. Loading and unloading come with it.
- **Repair:** `Vehicle_RepairBox_Base.et` brings repair station, salvage and a supply store of 350. Vehicle: labels `TRAIT_REPAIRING`, `TRAIT_VEHICLE_REARMING`, four repair kits.
- **Conflict:** vehicle depots read the vehicle catalogue of the faction; an entry needs `SCR_EntityCatalogSpawnerData` with a slot size. The Bundeswehr Mod has a catalogue (`BWAR_Vehicles_EntityCatalog.conf`) with such entries, but its faction managers use `SCR_Faction`, not `SCR_CampaignFaction`, and it has no Conflict scenario: nobody can play Conflict as the Bundeswehr with that mod alone.
- Catalogue entries with editor data list a truck twice in the Game Master (lesson of the Fennek): give them spawner data only.

Order: tanker 7 t, removable canvas, supply, repair truck, Conflict. Decided by Andx:
- Conflict: only entries in the vehicle catalogue of the Bundeswehr Mod's faction, for scenarios made by others. No scenario of our own, no trucks for the US side. A test needs a throwaway Conflict setup with the Bundeswehr as a side, outside the addon.
- Supplies only on beds without benches (final word of Andx, replaces "between the benches"). So far only the empty 10 t is one, every 5 t and 7 t with a bed has benches. New: flatbed 5 t and 7 t without benches, each with and without MG3 like the other versions (4 prefabs, same body, no new model).
  Amounts in stacks of 250 that show the load: 1000 (5 t), 1500 (7 t, as M923A1 and Ural), 2500 (10 t, existing empty version and its MG3 twin). Troop versions, mine truck, tanker and command post carry none; the repair truck gets the store of 350 of the game's station.
  No canvas version without benches: the removable canvas below covers the closed supply truck.
- **Removable canvas** (Andx agreed): put up and taken down in the game on every 5 t and 7 t with a bed, with and without benches. Not on the 10 t, tanker, command post and mine truck (its load is made for the canvas; assumed). The ready-made canvas versions stay, theirs comes off too.
  - Player: "Put up canvas" / "Take down canvas" at the rear of the bed, held about 10 s, only while the truck stands still. Game Master: a checkbox in the properties.
  - Server decides, state replicated in `Andx_KAT1CanvasComponent`, right for late joiners, stored in saved games.
  - Side boards must be closed first and stay locked while it is up. Flap action and camouflage only while it is up.
  - Supply stacks must fit under the canvas and between the closed side boards.
  - To check: collider of the canvas after the change, wreck with and without it, getting in and out, side boards on a server with a client.

Done (2026-12-27, working copy `../kat1_dev`, branch `tanker-7t`, so that `addon/` of the release stays as tested):
- [x] **Tanker 7 t:** `KAT1_7t_tanker` and `_MG3`. Same pump as the 10 t, one tank of 2,300 l, about 3 m of the bed stay free. Own version without a photo; a model maker sells a 7 t with the whole 4,600 l unit. Estimates: weight of unit and fuel 1.6 t, places of gauges, valve and pressure vessel. Tested in Workbench: refuelling, driving, side boards, tailgate, wreck. Tested on a local server with one client: fuel, side boards and wreck are the same on both sides. The hold of the refuel button was not tried by a real player on a server.
- [x] **Removable canvas:** `Andx_KAT1CanvasComponent.SetFitted`, action at the right rear corner, "Canvas up" in the Game Master. The canvas has no collider. Tested in Workbench: all rules, Game Master with an open board, wreck with canvas up and down, not offered on 10 t and mine truck. Tested on a local server with one client: joining after it went up, flap, take down, side board, put up. Not tested: saved games, several players.
- [x] **Supplies:** `KAT1_5t_flatbed`, `KAT1_7t_flatbed`, each also `_MG3`, and the empty 10 t with its MG3 twin. The store sits on the truck itself (as on the UAZ-452), its stacks are the game's `SupplyStack_Small_01_Vehicle_CanvasTruck`, two side by side; the large ones would go through the canvas. `Andx_KAT1SuppliesComponent` empties the store when the truck is destroyed (own decision: the load is lost). Tested in Workbench on all three types: filling, stacks, open boards, driving, wreck; canvas up and loading and unloading with a player's soldier on the 5 t; colliders of the stacks on the 7 t. Tested on a local server with one client who joined with 600 on board: stacks, actions and numbers, wreck. Not tested: holding the button as a real player on a server, Conflict, saved games.
- [x] **Repair truck:** `KAT1_7t_repair`, the cabin of the command post without antennas and spawn point. Repair station, store of 350 and four repair kits as in the game's repair trucks, repairing works without setting up. **Guess:** the whole inside (`model/workshop_room.py`), no photo or description of a Bundeswehr workshop cabin was found. Own decisions: tactical sign `Maintenance` as default, the store is lost with the truck. Weight as the command post. Tested in Workbench: set up, door, packing up by driving off, engine of a 5 t repaired from 30 % to full for 9 supplies, refused at 25 m, four kits on board, both seats, wreck, command post still as before. Tested on a local server with one client who joined after setting up: ladder, door, repair with the kit in the hand, loading and unloading 100, packing up, wreck. Not tested: taking wrecks apart (the action did not appear in a short test, not on the game's M923A1 either), holding the buttons as a real player on a server, several players, saved games.
- [x] **Conflict:** 24 entries added to `BWAR_Vehicles_EntityCatalog.conf`, 15 of them for depots (`DEPOT` in `build_addon.py`), slot size medium like the game's trucks. The rest have no depot entry: a depot of the game has 20 actions for all mods. They are listed only because the game looks up the salvage value there. Command post, repair truck, mine truck and trailer are never picked as abandoned vehicles (weight 0). Every version now has a price in supplies (ID `{5EDC86E4AF8908B6}` of `Vehicle_Base.et`); before, only command post and repair truck had a value, under an ID of our own that counted as props in the Game Master. Prices after the game's trucks (transport 200, tanker 160, repair 125, command 420 from sergeant, ammunition 380 from corporal). **Own estimates:** steps between 5 t, 7 t and 10 t, 100 more for the MG3, 100 for the trailer. Found by the test: the game's check of a parking slot failed with a script error for every part without physics (lamps, canvas, flap) and held the server up for half a second each; `Andx_KAT1DepotSlot.c` fixes it. Tested on a local server with the game's Conflict world, a client as player and the Bundeswehr's list given to the US side by a test helper: all 15 can be ordered at a light depot, cost the right supplies, need the right rank, stand still in the slot and block it; the player sees the right names and prices; works together with the Fennek's entries. Game Master: every truck is listed once. Not tested: a whole match, a scenario that really has the Bundeswehr as a side, respawn at the command post in Conflict, salvage.

The decorative loads are dropped: the supply stacks show the cargo.

## Ideas for later (2026-12-27, kept on the user's word, nothing decided)
| Version | Pictures in `refs/mns` | Use in the game | Effort |
| --- | --- | --- | --- |
| Shelter truck: command, radio, workshop | a few of `ulrich7`, outside only | command post or repair truck, the game has both | small while closed |
| Tipper 7 t, type 453 | Kipper 1 to 3, 280 | low | medium |
| 10 t with loading crane, type 464 | 10to 3, 52 | low | medium as a fixed crane |
| Decontamination truck 7 t | Entgiftungsanlage, 21 | none | medium |
| Folding bridge carrier, type 455 | FSB 1 to 3, 314 | only if the bridge can be laid | very high |
| Bridge trailer | 14 | none | after the MiV 85 |

Features: convoy flags (wish of Andx, 2026-12-27), see the third round. Suggested first: shelter truck, then tipper.

## Missing references
Box for the belt on the ring mount, benches in the bed, bed from above, reversing lamp.
