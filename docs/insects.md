# Watching mosquitoes and fruit flies indoors

Part of [DUM-ET](../README.md). Design only: nothing is bought, built or tested.

From the top folder, run `python3 insect_view.py`; `--check` tests it (3 of 3 pass). Best case, against a plain wall or ceiling. "Notice" assumes 4 pixels and "name it" 20. A fruit fly is taken as [2.5 mm long](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100750), a mosquito as 5 mm (an assumption).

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
