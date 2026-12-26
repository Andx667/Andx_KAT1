# Plan and data

## Decisions (2026-12-26)
- Name `Andx_KAT1`, title "Andx' MAN KAT1". The Bundeswehr Mod is required (faction, crew).
- Order: 5 t, then 7 t, then 10 t. All share the cab.
- Suggested for the first release: flatbed with and without canvas, troop seats, supplies, winch, MG3 on the roof ring, Flecktarn.
- The tanker is out of service (lack of ABS, see source): only as an older version, if at all.

## Steps
1. [x] References and measurements
2. [x] Rough model to scale
3. [x] Skeleton, colliders, first drive in Workbench
4. [ ] Cab interior after pictures (now a placeholder). Done on 2026-12-26: 14 seats on benches in the bed, canvas open at the rear with bows, front and rear lamps, turning steering wheel, tailgate that opens with fold-out steps
5. [ ] Detailed outside done on 2026-12-26 (below). Open: surfaces (second UV set from the start), Flecktarn
6. [ ] Functions: canvas, supplies, winch, MG3, plates and signs
7. [ ] Test on a server, guide, Workshop texts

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
| Winch | Rotzler, 49 kN, 40 m |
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

Not tested: switches used by a player, the tailgate in multiplayer, storage at the tailgate, a real player's key presses, AI drivers, multiplayer, damage, a loaded truck, winch.

Estimates in `tools/build_addon.py`: engine torque 820 Nm at 1600 rpm and rated speed 2500 rpm, gear ratios, final drive 7.0, springs and dampers, centre of mass, places of tank and battery. The benches (14 seats, 45 cm high) are a part of their own; no photo shows them. No reversing lamp yet: not found on the photos. Engine sound and crew poses are those of the game's Ural 4320.

## Detailed outside (2026-12-26)
Modelled after the photos: tyre tread, rims with nuts and hubs, wheel arch trim, doors with pressed fields, engine door, battery box and air intake on the left, spare wheel with ladder on the right, front panel, corner pods, headlight cages, tow gear, mirrors, wipers, frame around the roof ring, ribbed storage boxes, exhaust, axles with springs, arms and dampers, pressed side boards with lashing eyes and latches, mudguards, tailgate, coupling, marker cross, canvas with rope.

| Triangles | near | far |
| --- | --- | --- |
| Body | 53,000 | 2,700 |
| One wheel | 6,300 | 1,000 |
| Canvas | 5,200 | 500 |

Estimates, hardly visible on the photos: springs, arms, dampers, drive shafts, air tanks, coupling, carrier of the spare wheel. Axles do not move with the wheels yet. The mirror for the kerb (right door) and louvres on the rear wall of the cab are missing.

## Missing references
Benches in the bed, reversing lamp. Cab interior (dashboard, seats, roof hatch from inside), view from above, underside.
