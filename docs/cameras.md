# Camera head

Part of [DUM-ET](../README.md). Design only: nothing is bought, built or tested.

![The tilting camera on its neck, and the fixed wide spotter between two night lamps](images/head.png)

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
