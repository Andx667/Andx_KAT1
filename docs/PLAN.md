# Plan and data

## Decisions (2026-12-26)
- Name `Andx_KAT1`, title "Andx' MAN KAT1". The Bundeswehr Mod is required (faction, crew).
- Order: 5 t, then 7 t, then 10 t. All share the cab.
- First release: flatbed with and without canvas, troop seats, MG3 on the roof ring, plates and signs, Flecktarn. No supplies.
- Winch: not now, an optional addition for later. Realistic only as type 461.
- The tanker is out of service (lack of ABS, see source): only as an older version, if at all.

## Steps
1. [x] References and measurements
2. [x] Rough model to scale
3. [x] Skeleton, colliders, first drive in Workbench
4. [x] Cab interior (below), 14 seats on benches in the bed, canvas open at the rear with bows, front and rear lamps, turning steering wheel, tailgate that opens with fold-out steps
5. [x] Detailed outside and surfaces with Flecktarn (below)
6. [x] Corrections of the outside after `refs/mns` (below)
7. [x] Functions: MG3, number plates with tape, tactical signs (below)
   - Later, optional: winch (type 461)
   - Later: working mirrors (wish of 2026-12-26, also for the Fennek). Not looked into yet: what a live picture per mirror costs in performance
8. [ ] **Next:** test on a server, guide, Workshop texts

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

Estimates: colour and wear of the bed's planks from above (the photos show them from below), amount of dirt, plain olive canvas. The new pictures of the 5 t show a camouflaged canvas, most others a plain one. Decided on 2026-12-26: it stays plain.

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

## Missing references
Box for the belt on the ring mount, benches in the bed, bed from above, reversing lamp.
