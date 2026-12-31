#!/usr/bin/env python3
"""DUM-ET on flat floors, no arm: joint strength, balance, weight and run time.

    python3 flat_walk.py            the chosen robot, empty and loaded, and what-ifs
    python3 flat_walk.py --check    test this script

It uses the leg and balance sums in notes/hexapod_calc.py with the arm set to nothing.
Same limits: rigid and static, with allowances. For choosing parts, not proof of safety.
A margin of 1.0 is the limit: 40 % of the servo's claimed stall strength for seconds.
"""
import os
import sys
from dataclasses import replace

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes"))
import hexapod_calc as h

LB = 0.45359237
h.MOTORS["NONE"] = h.Motor("no arm", 1e9, 1e9, 0, 0, 0, 0, 11.1)

# Sizes in metres, weights in kg. Frame, wiring and electronics weights are guesses.
BOT = h.Robot(
    "DUM-ET, flat floors", "HTD45H", "HTD45H", "HTD45H", "NONE", 1, "NONE",
    hip_x=0.130, hip_y=0.055, mid_hip_y=0.070, splay=60.0, coxa=0.045, foot_out=0.045,
    femur=0.090, tibia=0.120, hip_h=0.090, stride=0.050,
    shoulder_x=-0.15, tuck=0.15, reach=0.15, shoulder_z=0.28, grip_low=0.17,  # load sits at the centre
    bottle_kg=0.0, claw_kg=0, upper_kg=0, fore_kg=0, arm_base_kg=0,
    frame_kg=0.55, leg_frame_kg=0.09, battery_kg=0.44, battery_x=0.0,
    electronics_kg=0.25 + 0.37, electronics_w=25.0,  # 0.37 kg and 13 W: two cameras, range sensor, Raspberry Pi 5 with cooler, two small motors, night lamps (off while walking)
    wiring_kg=0.20, growth=0.15)


def run(bot=BOT, load_lb=0.0, gait="tripod", strength=1.0):
    bot = replace(bot, bottle_kg=load_lb * LB)
    c = h.run_case(bot, "", gait, bot.tuck, True)
    m = h.MOTORS[bot.thigh_motor]
    joints = [m.short * strength / t for t in c.torque]
    return {"margin": min(joints), "joints": joints, "minutes": m.hold * strength / max(c.heat),
            "tip_mm": c.margin * 1000, "slope": c.tilt, "amps": c.amps, "lb": c.kg / LB,
            "run": bot.battery_ah * bot.battery_use / c.amps * 60}


def main():
    print(f"{'':46}{'weight':>9}{'margin':>8}{'minutes':>9}{'tip room':>10}{'amps':>6}{'run':>8}")

    def row(name, r):
        print(f"{name:46}{r['lb']:6.1f} lb{r['margin']:8.2f}{r['minutes']:9.2f}{r['tip_mm']:7.0f} mm"
              f"{r['amps']:6.1f}{r['run']:4.0f} min")
    row("Nothing on board, three feet down", run())
    row("1 lb on top, three feet down", run(load_lb=1))
    row("2 lb on top, three feet down", run(load_lb=2))
    row("2 lb on top, one foot lifted at a time", run(load_lb=2, gait="wave"))
    row("Servos give 73 % of the claim, empty", run(strength=0.73))
    row("Servos give 73 %, 2 lb, one foot at a time", run(load_lb=2, gait="wave", strength=0.73))
    row("Robot 1.5 lb heavier than planned, empty", run(replace(BOT, frame_kg=BOT.frame_kg + 1.5 * LB / 1.15)))
    row("Cheaper ST3215 servos, empty",
        run(replace(BOT, hip_motor="ST3215", thigh_motor="ST3215", knee_motor="ST3215")))


def check():
    e = run()
    tests = {
        "weight adds up by hand": abs(e["lb"] * LB - 1.15 * (18 * 0.064 + 6 * 0.09 + 0.55 + 0.44 + 0.62 + 0.20)) < 1e-6,
        "a load costs margin": run(load_lb=2)["margin"] < e["margin"],
        "five feet down is easier than three": run(gait="wave")["margin"] > e["margin"],
        "longer legs cost margin": run(replace(BOT, femur=0.12, tibia=0.16, foot_out=0.08))["margin"] < e["margin"],
        # one tripod leg at mid stride by hand: middle leg carries half the weight
        "middle leg carries half": abs(max(h.foot_loads([h.feet(BOT)[n] for n in ("LF", "RM", "LR")],
                                       e["lb"] * LB, 0, 0)) / (e["lb"] * LB * h.G) - 0.5) < 0.06,
    }
    for k, v in tests.items():
        print("ok   " if v else "FAIL ", k)
    print(f"{sum(tests.values())} of {len(tests)} checks passed")
    return all(tests.values())


if __name__ == "__main__":
    sys.exit(0 if (check() if "--check" in sys.argv else main() or True) else 1)
