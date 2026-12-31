# DUM-ET

A small six-legged robot that walks around indoors and watches mosquitoes and fruit flies with two cameras.

**Status: Design** (2026-12-30). Nothing is bought, built or tested. The sizes come from a 3D model and the strength figures from calculations.

![DUM-ET from four sides](docs/images/closeup.png)

## What it does

- Walks on flat floors, steered from a phone.
- Sits still, spots small things that move, then turns a second camera to follow and record them.
- Sees in the dark with two infrared night lamps.
- Uses a range sensor that is meant to stop it before it walks into things.

It only watches. It can't tell mosquito species apart or cover a whole room.

## How it works

1. **Spotter:** a fixed wide camera looks forward and up for movement.
2. **Tracker:** a second camera on a turning neck tilts up to follow what the spotter found. You also drive by it.
3. **Computer:** a Raspberry Pi 5 inside the body runs both cameras and sends video over home Wi-Fi.
4. **Legs:** six legs with three motors each, 18 in all.

More detail: [cameras](docs/cameras.md), [watching insects](docs/insects.md), [phone control](docs/phone.md).

## Main facts

| | |
|---|---|
| Size, legs included | 16.8 in wide, 17.5 in long, 9.2 in tall |
| Weight | about 8.9 lb, partly a guess |
| Motors | 18 Hiwonder HTD-45H servos, plus 2 small ones for the camera |
| Spots a fruit fly | from about 3.8 ft at best |
| Spots a mosquito | from about 7.7 ft at best |
| Battery | 11.1 V, 5 Ah: about 38 minutes of walking or 1.4 to 1.8 hours of watching, on paper |
| Leg strength | 1.33 times the limit used here, but 0.97 if the motors are about a quarter weaker than claimed ([details](docs/strength.md)) |
| Cost | about $1,210 before tax and shipping ([list](docs/cost.md)) |

## Problems solved

These are solved on paper only.

- **Too weak at full size:** the same motors failed on a bigger body, so the robot was made smaller.
- **Knees in the way:** lifted knees blocked the range sensor, so the neck was raised to 1.8 in.
- **One camera wasn't enough:** a wide view finds insects and a narrower one follows them. That needed a computer that takes two cameras.
- **Mosquitoes fly in the dark:** both cameras see infrared, with a lamp on each side of the spotter.

## What isn't done yet

- The insect-spotting, walking and video software isn't written. It's unknown whether the Raspberry Pi 5 is fast enough.
- The [phone page](phone/index.html) is a demo with a pretend room. It isn't connected to a robot and doesn't show insects or night view.
- Motor strength is the seller's claim. Test one before buying the rest.
- Wires, screws, inside parts and cooling aren't drawn, and the leg plates haven't been stress tested.
- Thick carpet, door sills and falls aren't covered.

**First test to do:** the two cameras, computer and lamps on a table facing a fruit bowl 3 ft away, about $200.

## Tests

Needs only Python 3.

```bash
python3 flat_walk.py --check
python3 insect_view.py --check
```

These test the calculations, not a robot. Run them without `--check` to see the tables.

## Safety

**Have someone qualified check the battery wiring and the load-bearing parts before anything is built or used.**

- All motors jammed at once could draw about 54 A, so the battery needs fuses.
- The night lamps have no eye-safety rating. Don't look into them up close, and keep children and pets away.
- It has cameras with night vision. Keep the video on the home network and tell the people who live there or visit.
- Don't run it on a table: nothing stops it from walking off the edge.

## Files here

| Path | What it is |
|---|---|
| [docs/](docs/) | Cameras, insects, strength, cost and phone control in detail |
| `model/` | 3D model source files, in the text format of the tool it was drawn in. Not STEP or STL |
| [phone/index.html](phone/index.html) | Phone control demo. Download it and open it in a browser |
| [flat_walk.py](flat_walk.py) | Strength, balance, weight and run time. Uses [notes/hexapod_calc.py](notes/hexapod_calc.py) |
| [insect_view.py](insect_view.py) | How far away insects still show up |
| [CHANGELOG.md](CHANGELOG.md) | What changed, by date |

## License

[MIT](LICENSE), for the DUM-ET design, scripts and notes.

**About the person figure in older versions:** the project history includes a gray person standing next to the robot (`model/person.stl.txt` and `picture.png`). It was only there to show the robot's size. It is not part of the design, and the MIT license here does not cover it. The figure is "Low Poly Male Base Mesh" by Shingox, from [OpenGameArt](https://opengameart.org/content/low-poly-male-base-mesh).
