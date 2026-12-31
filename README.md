# DUM-ET: a small six-legged walking robot

DUM-ET is a design for a small robot that walks on **flat floors indoors and watches mosquitoes and fruit flies**. One fixed wide camera spots movement, with a night lamp on each side; a second camera turns and tilts up to follow and record it, and is also what you drive by. A range sensor is meant to stop it before it walks into things.

**Status: `planned`, 2026-12-28.** Nothing is bought, built, simulated or tested. The strength figures are calculated and the servo's strength is the seller's claim.

![DUM-ET up close, four views](closeup.png)

![DUM-ET beside a 5 ft 11 in person](picture.png)

## Main facts

| | |
|---|---|
| Size, legs included | 16.8 in wide, 17.5 in long, 9.2 in tall with the head; body 13.4 x 7 in, 2.4 in off the floor |
| Weight | about 8.9 lb: 18 servos 2.5 lb, leg metal 1.2 lb, the rest is a guess with 15 % added |
| Legs | six, three joints each: hip swings, thigh lifts, knee bends. Thigh 3.5 in, shin 4.7 in |
| Servos (motor, gears and position sensor in one box) | 18 Hiwonder HTD-45H, one per joint. They report their position |
| Load on top | plan for 1 lb; 2 lb if it lifts one foot at a time |
| Battery | 11.1 V, 5 Ah, roughly 38 minutes of walking, or sitting still and watching for 1.8 hours in daylight and about 1.4 with the night lamps on, on paper |
| Cost | about $1,210 before tax and shipping |

## Why this servo and this size

Run `python3 flat_walk.py`; `--check` tests it (5 of 5 pass). 1.0 is the limit, already only 40 % of the servo's claimed stall strength. The tightest joint counts.

| Case | Margin |
|---|---|
| Walking with its camera head and no load, three feet down | 1.33 |
| 1 lb on top | 1.19 |
| 2 lb on top | 1.08 (1.35 lifting one foot at a time) |
| Servos give only 73 % of the claim, empty | **0.97, just under the limit** |
| The same with 2 lb, one foot at a time | **0.98, just under the limit** |
| Robot 1.5 lb heavier than planned, empty | 1.13 |
| Cheaper Waveshare ST3215 servos, empty | **0.86, under the limit** |

- **Smaller is stronger here:** at the old size the same servos would fail. Strong enough motors for that size are what cost thousands.
- **Legs at 30 degrees:** front and rear legs point outwards and the feet sit a little inside the knees. That shares the work between thigh and knee.
- **Movement:** a 2 in step with the foot lifted 1 in stays inside the joint limits. No parts touched, moving each joint alone in 13 steps and in ten combined poses with the head turned and the camera tilted. That is a quick look, not an exact check.

## Camera head

![The tilting camera on its neck, and the fixed wide spotter between two night lamps](head.png)

| Part | What it does | Facts |
|---|---|---|
| Tilting camera: Raspberry Pi Camera Module 3 NoIR, standard lens | Follows, records, and is what you drive by | [66 degrees across](https://www.theregister.com/on-prem/2023/01/10/i-spy-with-my-little-pi-camera-upgrades/640204?td=rt-3a), autofocus, [25 x 24 x 11.5 mm](https://raspberrypi.com/products/camera-module-3) |
| Fixed spotter: Camera Module 3 NoIR Wide | Watches the room in front and above for movement | [102 degrees across, 67 up and down](https://core-electronics.com.au/raspberry-pi-camera-v3-wide-angle.html.plain.md), aimed forward and 45 degrees up |
| Two night lamps: Waveshare Infrared LED Board (B) | Light up a dark room for the cameras; people can't see it apart from perhaps a faint red glow | [3 W, 850 nm, 100 degrees wide, 0.7 oz each](https://www.waveshare.com/infrared-led-board-b.htm); the maker says best within 10 ft. Size not given, so the drawing guesses it. A published [mosquito study](https://archive.lstmed.ac.uk/5845/1/J_Roy_Soc_Interface_2016_13_20150974.pdf) lit them with 850 nm because they can't see it |
| Raspberry Pi 5, inside the body | Runs both cameras, finds movement, sends the video over home Wi-Fi | [Takes two cameras at once](https://www.raspberrypi.com/documentation/computers/camera_software.html); the Zero 2 W took one. 85 x 56 mm, about 1.8 oz, 3 W idle to about 9 W busy. It replaces the Zero 2 W |
| Benewake TF-Luna range sensor | Distance to whatever is straight ahead of the head | [8 in to 26 ft](https://files.waveshare.com/upload/c/c3/SJ-GU-TF-Luna_A05_Datasheet.pdf) on light surfaces, about 8 ft on dark ones; within about 2.4 in up to 10 ft; invisible Class 1 beam, 2 degrees wide |
| Small motors | One turns the head, one tilts the camera | MG90S hobby servo, 180 degrees, [22.8 x 12.2 x 28.5 mm](https://waveshare.com/MG90S-Servo.htm), under half an ounce each |

- **Swivel:** 80 degrees left and right, on a printed neck in the middle of the body. The neck is 1.8 in tall so a lifted knee never blocks the range sensor; a shorter one did. The camera's flat cable must flex every time it turns, so leave slack and check it for wear.
- **Tilt:** 20 degrees below level to 85 degrees up. The lens is 8.4 in off the floor. Level, it sees the floor from about 16 in past the nose; tilted down, from about 4 in. The legs and body never block the view upward, in any leg position checked. The range sensor stays level, so it keeps watching the way ahead while the camera looks up.
- **What the range sensor measures:** a spot, not a point: 1.7 in across at 3 ft and 4.6 in at 10 ft, centered 1.4 in below the middle of a level picture. It cannot measure insects: they fill far too little of the spot. It sees only where the head points, so not low things, side obstacles or drops.
- **Privacy:** home network only, no cloud, and a small light that is meant to show when the camera is on.

## Watching mosquitoes and fruit flies indoors

Run `python3 insect_view.py`; `--check` tests it (3 of 3 pass). Best case, against a plain wall or ceiling. "Notice" assumes 4 pixels and "name it" 20. A fruit fly is taken as [2.5 mm long](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100750), a mosquito as 5 mm (an assumption).

| Insect | Wide spotter notices it | Tilting camera, smooth video | Tilting camera, full detail | Close enough to name it |
|---|---|---|---|---|
| Fruit fly | 3.8 ft | 3.0 ft | 7.3 ft | 1.5 ft |
| Mosquito | 7.7 ft | 6.1 ft | 14.5 ft | 2.9 ft |

- **The spotter sets the limit:** plan for about 3 ft for fruit flies and 6 ft for mosquitoes. It will not cover a whole room.
- **Full detail is slow:** about 14 pictures a second, against about 50 for smooth video. An insect at 3 ft/s moves almost 3 in between full-detail pictures.
- **How it would work:** DUM-ET walks to a spot and sits still. The spotter looks for small moving things, the tilting camera turns to one, follows it and saves a clip. While it walks, everything in the picture moves, so spotting won't work.
- **Small aiming errors are fine:** at 3 ft the tilting camera's picture is about 4 ft wide, so a motor 1 degree off still keeps the insect in view.
- **Focus must be locked,** since autofocus won't find something this small. Set to 3 ft, the spotter is sharp from about 2 to 11 ft and the tilting camera only from about 2.5 to 3.7 ft.
- **It looks up from the floor,** so a counter or table top hides fruit flies above it. Put the fruit bowl on a low stool 2 to 3 ft in front. Don't stand the robot on a table: nothing stops it from walking off the edge.
- **In the dark** the lamps point forward and halfway up, so it can only follow an insect in front of it, not all the way round. In a lit room it can turn 80 degrees each way. These cameras see infrared, so daylight colors look off.
- **How far the lamps reach for something this small is unknown.** The maker's 10 ft is for ordinary objects. Dust near the lamps will also show up as moving specks.
- **Lamp care:** no eye-safety rating is given. Don't look into them up close, keep them away from small children and pets, let the software switch them off after a set time, and give them a heat path; the maker suggests heat sinks. Don't power them from the Raspberry Pi's pins.
- **What it can't do:** tell which mosquito species it is, count every insect, or measure the distance to one well.
- **Privacy:** it is a camera with night vision inside the home. Keep clips on the home network, save only clips with insect-like movement, and tell the people who live there or visit.
- **Test this first, before buying a robot:** the two cameras, the Pi 5 and the two lamps on a table facing a fruit bowl 3 ft away, about $200. It shows whether fruit flies and mosquitoes appear at all, by day and in the dark.

## Steering from a phone

[phone/index.html](phone/index.html) is a demo of the control page: a pretend room seen from 8 in off the floor, the distance to the middle, and the controls. Download it and open it in a browser. It is not connected to a robot.

**The demo is one step behind:** it still shows one wide camera that looks up by tilting the body. It has no insect view or night view yet.

- Slide the bar, or drag the picture, to turn the camera.
- Drag the round pad to walk and turn. The robot can also step sideways and look up or down.
- Everything that moves it works only while held. Letting go, or leaving the page, stops it.
- Forward walking stops about 10 in from whatever is straight ahead, **but only while the camera faces forward.** With the head turned it walks at half speed and the page says there is no automatic stop.

## Rough cost

| Part | Price | How sure |
|---|---|---|
| 18 HTD-45H servos and 2 spares | $600 | Seen in search results: [$29.99 each](https://www.robotshop.com/products/hiwonder-hiwonder-htd-45h-high-voltage-serial-bus-servo-w-45kg-torque-three-connectors-data-feedback), 2.3 oz, about 51 x 20 x 40 mm. Stock not checked |
| Controller and servo board | $30 | Guess |
| Battery, charger, fire-safe bag | $79 | Estimate |
| Fuses, main switch, wire, 5 V supply | $70 | Estimate |
| Leg plates, body shell, screws, rubber feet | $140 | Guess |
| Foot switches, tilt and current sensors | $25 | Estimate |
| 12 V bench supply | $25 | Estimate |
| Wide spotter camera, NoIR | $45 | Seen: [SparkFun](https://www.sparkfun.com/raspberry-pi-camera-module-3-noir-wide-angle.html), $45.05 |
| Tilting camera, NoIR, standard lens | $25 | Seen: [Adafruit](https://www.adafruit.com/product/5659?media_type=image), $25.00 |
| Two night lamps | $9 | Seen: [Waveshare](https://www.waveshare.com/infrared-led-board-b.htm), $4.49 each |
| Raspberry Pi 5, 2 GB | $83 | A price tracker showed [$82.38](https://sbc.compare/raspberry-pi-5) on 2026-10-10; check first, prices rose in 2026 |
| Its cooler and a stronger 5 V supply | $20 | Guess |
| Two camera cables and a memory card | $20 | Guess; the Pi 5 needs its own cable type |
| TF-Luna range sensor | $31 | Seen: [Waveshare](https://www.waveshare.com/tf-luna-lidar-range-sensor.htm), $30.99 |
| Two small motors | $5 | Seen: [Waveshare](https://waveshare.com/MG90S-Servo.htm), $2.59 each; other shops ask more |
| **Total** | **about $1,210** | |

## Not solved

- **The link between phone and robot.** The control page is a demo with a pretend room. The robot must also stop by itself when the phone goes quiet.
- **Walking speed.** The demo uses 6 in a second, a guess: three 2 in steps.
- **Servo strength is unproven, and the cameras and swivels used up much of the spare.** Buy one and test it before buying eighteen.
- **All servos jammed at once could draw about 54 A.** Fuses must stop that.
- **Guesses in the drawing:** where the servo's shaft sits, the frame weights, and whether everything fits inside the body. Screws, wires and inside parts aren't drawn, and the thin leg plates haven't been stress tested.
- **Room and heat inside the body.** The Raspberry Pi 5 is bigger, runs warm and needs air. Its place is not drawn.
- **The insect-spotting software** is not written, and whether the Raspberry Pi 5 can search full-detail pictures fast enough is untested.
- Thick carpet, door sills, falls, and the walking and video software. One [bug report](https://github.com/bluenviron/mediamtx/issues/5093) describes the video program crashing the smaller Zero 2 W, so test video early.

**Have someone qualified check the battery wiring and the load-bearing parts before anything is built or used.**

## Where it came from

DUM-ET started from an earlier six-legged design with an arm and rails for a bigger robot. Both were removed and the robot was made smaller.

## Files here

| File | What it is |
|---|---|
| `model/` | Source files of the 3D model, in the text format of the 3D tool it was drawn in. Not STEP or STL files. `person.stl.txt` is only the figure for scale (CC0, "Low Poly Male Base Mesh" by Shingox, OpenGameArt) |
| [insect_view.py](insect_view.py) | How far away fruit flies and mosquitoes still show up |
| [flat_walk.py](flat_walk.py) | Strength, balance, weight and run time of this robot. Uses `notes/hexapod_calc.py` |
| [notes/hexapod_calc.py](notes/hexapod_calc.py) | The leg and balance sums that `flat_walk.py` uses |
| [phone/index.html](phone/index.html) | Demo of the phone control page |

## License

[MIT](LICENSE). The scale figure `model/person.stl.txt` is CC0, by Shingox.
