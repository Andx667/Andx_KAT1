# Plates, signs and flags

## For mission makers

![Tactical sign on the front of the cab](images/sign.jpg)

1. Place a KAT1 in the **World Editor** and select it.
2. In the object properties, open **Andx_KAT1MarkingsComponent**.
3. Change the values. The truck updates front and rear together.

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

**Symbols:** air defence, armour, artillery, engineers, headquarters, infantry, maintenance, mechanised infantry, medical, reconnaissance, signals, supply, transport, an empty frame, or none.

!!! tip "One prefab per unit"

    To use the same markings in several missions, create your own prefab that inherits from a KAT1 version and set the values there.

## Tape over the number plates

![Number plate covered with olive tape](images/plate-tape.jpg)

The white plates are easy to see from far away. Go to the front or rear plate, choose **Tape over number plate** and hold the action key for five seconds. This always covers both. **Remove tape** takes it off again.

## Convoy flags

In a Bundeswehr convoy every vehicle carries a **blue flag** on the driver's side, only the last one a **green flag**. So everybody sees which vehicles belong together and where the convoy ends.

<div class="shots" markdown>

<figure markdown="span">
  ![Blue convoy flag at the left end of the front bumper](images/flag-blue.jpg)
  <figcaption>Blue: vehicle in the convoy</figcaption>
</figure>

<figure markdown="span">
  ![Green convoy flag at the left end of the front bumper](images/flag-green.jpg)
  <figcaption>Green: last vehicle</figcaption>
</figure>

</div>

Go on foot to the **left end of the front bumper** and choose **Put up blue flag (convoy)**, **Put up green flag (last vehicle)** or **Take convoy flag down**. The truck must stand still.

Mission makers can let a truck start with a flag: **Andx_KAT1FlagComponent**, value **Flag**.
