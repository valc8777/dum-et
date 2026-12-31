#!/usr/bin/env python3
"""How far away a flying insect still shows up for DUM-ET's two cameras, indoors.

    python3 insect_view.py            the tables
    python3 insect_view.py --check    test this script

Simple geometry in the middle of the picture. An insect needs about 4 pixels to be
noticed moving against a plain wall or ceiling and about 20 for a guess at its kind.
The pixel counts are assumptions. Blur, clutter and poor light make it worse, so treat
these as best cases.
"""
import math
import sys

# degrees across, pixels across, pictures a second
VIEWS = {
    "Spotter, wide, full detail": (102.0, 4608, 14),
    "Tracker, smooth video": (66.0, 1920, 50),
    "Tracker, full detail": (66.0, 4608, 14),
}
INSECTS = {"Fruit fly": 2.5, "Mosquito": 5.0}  # body length in mm; the mosquito is an assumption
SPEED = 1.0  # metres a second, rough
NOTICE, IDENTIFY = 4, 20


def per_pixel(view):
    across, pixels, _ = VIEWS[view]
    return 2 * math.tan(math.radians(across / 2)) / pixels


def feet(size_mm, view, pixels):
    return size_mm / (pixels * per_pixel(view)) / 304.8


def check():
    # by hand: 90 degrees across is 2 m wide at 1 m, so 2000 pixels make 1 mm each
    VIEWS["test"] = (90.0, 2000, 10)
    s, t = "Spotter, wide, full detail", "Tracker, full detail"
    tests = {
        "square lens by hand": abs(feet(4, "test", 4) * 304.8 - 1000) < 1e-6,
        "narrower lens sees farther": feet(3, t, 4) > feet(3, s, 4),
        "naming needs to be closer": abs(feet(3, s, 4) / feet(3, s, 20) - 5) < 1e-9,
    }
    for name, ok in tests.items():
        print("ok   " if ok else "FAIL ", name)
    return all(tests.values())


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(not check())
    print(f"{'':30}{'insect':12}{'notice':>9}{'name it':>9}{'moves between pictures':>25}")
    for view, (_, _, rate) in VIEWS.items():
        for name, mm in INSECTS.items():
            print(f"{view:30}{name:12}{feet(mm, view, NOTICE):6.1f} ft{feet(mm, view, IDENTIFY):6.1f} ft"
                  f"{SPEED / rate / 0.0254:22.1f} in")
