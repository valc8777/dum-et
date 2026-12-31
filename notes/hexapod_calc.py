#!/usr/bin/env python3
"""Feasibility numbers for a six-legged robot whose arm lifts a full 2 L bottle.

Plain Python, nothing to install.

    python3 hexapod_calc.py                      all concepts, all load cases
    python3 hexapod_calc.py --concept medium     one concept
    python3 hexapod_calc.py --concept medium --set femur=0.12 --set bottle_kg=1.5
    python3 hexapod_calc.py --servo-strength 0.73   hobby servos give 73 % of the claim
    python3 hexapod_calc.py --list               every size that --set can change
    python3 hexapod_calc.py --check              test the script itself

Units: metres, kilograms, newtons, newton-metres (Nm), amps. 1 Nm = 10.2 kg.cm.
Axes: x forward, y left, z up; the body centre is x = y = 0 and the floor z = 0.

This is a rigid, static model with allowances for walking. It leaves out bending
frames, slopes, play in the gears and falls. It is for choosing parts, not proof
that a machine is safe.
"""
import argparse
import math
import sys
from dataclasses import dataclass, fields, replace

G = 9.81
KGCM = G / 100  # 1 kg.cm in Nm


# ---------------------------------------------------------------- motors
@dataclass(frozen=True)
class Motor:
    name: str
    top: float          # Nm, stall (servos) or peak (brushless)
    rated: float        # Nm it can hold for long, 0 = maker gives none
    kg: float
    usd: float
    amps_top: float     # A at `top`
    amps_run: float     # A just to move with no load (partly guessed)
    volts: float
    short_share: float = 0.40  # share of `top` allowed for a few seconds

    @property
    def hold(self):
        """Torque allowed for minutes: the maker's rating, else 20 % of stall."""
        return self.rated or 0.20 * self.top

    @property
    def short(self):
        """Torque allowed for a few seconds."""
        return self.short_share * self.top

    def amps(self, torque):
        return self.amps_run + abs(torque) / self.top * (self.amps_top - self.amps_run)


MOTORS = {
    # 150 kg.cm is the 10 V figure (165 at 12 V); 10 V is a nearly flat battery.
    "RDS51150": Motor("RDS51150 hobby servo", 150 * KGCM, 0, 0.170, 35, 8.0, 0.3, 11.1),
    "RDS51150x2": Motor("two RDS51150 sharing one joint", 300 * KGCM, 0, 0.340, 70, 16.0, 0.6, 11.1),
    "ST3215": Motor("Waveshare ST3215 bus servo", 30 * KGCM, 10 * KGCM, 0.069, 21, 2.7, 0.2, 11.1),
    "HTD45H": Motor("Hiwonder HTD-45H bus servo", 45 * KGCM, 0, 0.064, 30, 3.0, 0.1, 11.1),
    "STS3250": Motor("Feetech STS3250 bus servo", 50 * KGCM, 16 * KGCM, 0.0745, 99, 4.2, 0.28, 11.1),
    # Brushless: `amps_top` is a battery-side guess, see README.
    "DM4340": Motor("Damiao DM-J4340 brushless", 27.0, 9.0, 0.362, 155, 8.0, 0.3, 24.0, 0.5),
    "DM4310": Motor("Damiao DM-J4310 brushless", 7.0, 3.0, 0.300, 125, 7.5, 0.3, 24.0, 0.5),
    "GIM8108": Motor("SteadyWin GIM8108-8 brushless", 22.0, 7.5, 0.396, 129, 25.0, 0.3, 24.0, 0.5),
    "GIM6010": Motor("SteadyWin GIM6010-8 brushless", 11.0, 5.0, 0.388, 94, 24.0, 0.3, 24.0, 0.5),
}


# ---------------------------------------------------------------- a robot
@dataclass(frozen=True)
class Robot:
    name: str
    hip_motor: str        # swings the leg forward and back
    thigh_motor: str      # lifts the leg
    knee_motor: str
    shoulder_motor: str
    shoulder_count: int
    elbow_motor: str
    legs: int = 6             # 4, 6 or 8
    # legs
    hip_x: float = 0.14       # front and rear hips, ahead of / behind centre
    hip_y: float = 0.10       # front and rear hips, off the centre line
    mid_hip_y: float = 0.12   # middle hips
    splay: float = 35.0       # degrees the front and rear legs point outwards
    coxa: float = 0.055       # hip pivot to thigh pivot
    foot_out: float = 0.075   # thigh pivot to foot, measured flat
    femur: float = 0.10       # thigh length
    tibia: float = 0.17       # shin length
    hip_h: float = 0.13       # height of the thigh pivot
    stride: float = 0.05
    lean: float = 0.0         # body held this far back over its feet when loaded
    # arm
    shoulder_x: float = 0.05
    shoulder_z: float = 0.28
    upper: float = 0.23
    fore: float = 0.16
    reach: float = 0.30       # shoulder to bottle centre line, furthest
    tuck: float = 0.15        # the same with the bottle carried close in
    grip_low: float = 0.27    # neck height of a bottle standing on the floor
    grip_high: float = 0.47
    spring: float = 0.0       # Nm of lift added at the shoulder by a spring
    carry_rest: int = 1       # 1 = the claw sits on a bracket on the body while carrying
    # masses other than motors
    bottle_kg: float = 2.15
    claw_kg: float = 0.30
    upper_kg: float = 0.12
    fore_kg: float = 0.10
    arm_base_kg: float = 0.15
    frame_kg: float = 0.90
    leg_frame_kg: float = 0.18  # brackets, tubes and foot, each leg
    battery_kg: float = 0.44
    battery_x: float = -0.15
    electronics_kg: float = 0.35
    wiring_kg: float = 0.35
    growth: float = 0.10      # unknown extra weight, share of the robot
    # allowances
    jolt: float = 1.20        # footfalls while walking
    side: float = 0.15        # sideways foot push, share of the foot load
    # electrical
    battery_ah: float = 5.0
    battery_use: float = 0.80
    electronics_w: float = 12.0


CONCEPTS = {
    "small": Robot(
        "Small, 45 kg.cm bus servos", "HTD45H", "HTD45H", "HTD45H", "RDS51150", 2, "RDS51150",
        hip_x=0.12, hip_y=0.09, mid_hip_y=0.10, coxa=0.045, foot_out=0.060, femur=0.08,
        tibia=0.14, hip_h=0.11, stride=0.04, shoulder_x=0.03, shoulder_z=0.26,
        frame_kg=0.60, leg_frame_kg=0.09, electronics_kg=0.30, wiring_kg=0.25),
    "medium": Robot(
        "Medium, 150 kg.cm hobby servos", "ST3215", "RDS51150", "RDS51150", "RDS51150", 2,
        "RDS51150"),
    "large": Robot(
        "Large, geared brushless motors", "DM4310", "DM4340", "DM4340", "DM4340", 1, "DM4340",
        hip_x=0.17, hip_y=0.12, mid_hip_y=0.15, coxa=0.07, foot_out=0.09, femur=0.13,
        tibia=0.21, hip_h=0.16, stride=0.07, shoulder_x=0.07, shoulder_z=0.32,
        frame_kg=1.40, leg_frame_kg=0.30, battery_kg=0.80, electronics_kg=0.60,
        wiring_kg=0.60, grip_high=0.50),
}


# ---------------------------------------------------------------- geometry and forces
def two_link(a, b, x, z, elbow_up=True):
    """Middle joint of a two-part limb from (0,0) to (x,z). None if out of reach."""
    d = math.hypot(x, z)
    if d > a + b or d < abs(a - b) or d == 0:
        return None
    along = (a * a - b * b + d * d) / (2 * d)
    off = math.sqrt(max(a * a - along * along, 0))
    sign = 1 if elbow_up else -1
    return (along * x / d - sign * off * z / d, along * z / d + sign * off * x / d)


def arm_torques(r, robot, reach, grip_z, bottle):
    """Shoulder and elbow torque (Nm) with the bottle hanging `reach` out."""
    j = two_link(robot.upper, robot.fore, reach, grip_z - robot.shoulder_z)
    if j is None:
        raise ValueError(f"arm cannot reach {reach:.2f} m out at height {grip_z:.2f} m")
    ex = j[0]
    tip = (robot.bottle_kg if bottle else 0) + robot.claw_kg
    shoulder = G * (tip * reach + robot.fore_kg * (ex + reach) / 2
                    + r["elbow"].kg * ex + robot.upper_kg * ex / 2)
    elbow = G * (tip * (reach - ex) + robot.fore_kg * (reach - ex) / 2)
    return shoulder - robot.spring, elbow


def motors(robot):
    return {"hip": MOTORS[robot.hip_motor], "thigh": MOTORS[robot.thigh_motor],
            "knee": MOTORS[robot.knee_motor], "shoulder": MOTORS[robot.shoulder_motor],
            "elbow": MOTORS[robot.elbow_motor]}


def hips(robot):
    """name -> (hip x, hip y, direction the leg points)."""
    s = math.radians(robot.splay)
    out = {}
    if robot.legs != 6:       # evenly spaced pairs, the inner ones pointing nearly sideways
        rows = {4: (("F", 1.0),  ("R", -1.0)),
                8: (("F", 1.0), ("A", 1 / 3), ("B", -1 / 3), ("R", -1.0))}[robot.legs]
        for side, sy in (("L", 1), ("R", -1)):
            for name, where in rows:
                a = s * where
                y = robot.hip_y if abs(where) == 1 else robot.mid_hip_y
                out[side + name] = (robot.hip_x * where, sy * y,
                                    (math.sin(a), sy * math.cos(a)))
        return out
    for side, sy in (("L", 1), ("R", -1)):
        out[side + "F"] = (robot.hip_x, sy * robot.hip_y, (math.cos(s), sy * math.sin(s)))
        out[side + "M"] = (0.0, sy * robot.mid_hip_y, (0.0, sy))
        out[side + "R"] = (-robot.hip_x, sy * robot.hip_y, (-math.cos(s), sy * math.sin(s)))
    return out


def feet(robot, shift=0.0):
    """Foot positions with the body moved `shift` forward over them."""
    r = robot.coxa + robot.foot_out
    return {n: (x + r * d[0] - shift, y + r * d[1]) for n, (x, y, d) in hips(robot).items()}


def weights(robot, reach, bottle):
    """[(kg, x, y, z)] of everything. Heights are rough: only the tilt figure uses them."""
    m = motors(robot)
    grow = 1 + robot.growth
    leg = m["hip"].kg + m["thigh"].kg + m["knee"].kg + robot.leg_frame_kg
    low, high = robot.hip_h, robot.shoulder_z
    grip = robot.grip_low + 0.10  # neck height while carrying
    parts = [(robot.frame_kg + robot.wiring_kg, 0, 0, low + 0.03),
             (robot.battery_kg, robot.battery_x, 0, low),
             (robot.electronics_kg, robot.battery_x / 2, 0, low + 0.05),
             (robot.arm_base_kg + robot.shoulder_count * m["shoulder"].kg, robot.shoulder_x, 0,
              high - 0.03)]
    for x, y, d in hips(robot).values():
        out = robot.coxa  # the leg's own weight sits near its thigh pivot
        parts.append((leg, x + d[0] * out, y + d[1] * out, low))
    ex = robot.shoulder_x + reach / 2
    parts.append((robot.upper_kg + robot.fore_kg + m["elbow"].kg, ex, 0, high + 0.10))
    parts.append((robot.claw_kg, robot.shoulder_x + reach, 0, grip))
    parts = [(kg * grow, x, y, z) for kg, x, y, z in parts]
    if bottle:
        parts.append((robot.bottle_kg, robot.shoulder_x + reach, 0, grip - 0.15))
    return parts


def centre(parts):
    m = sum(p[0] for p in parts)
    return (m,) + tuple(sum(p[0] * p[i] for p in parts) / m for i in (1, 2, 3))


def solve3(a, b):
    """Solve a 3x3 linear system by elimination."""
    m = [row[:] + [v] for row, v in zip(a, b)]
    for i in range(3):
        p = max(range(i, 3), key=lambda k: abs(m[k][i]))
        if abs(m[p][i]) < 1e-12:
            raise ValueError("feet are in a straight line")
        m[i], m[p] = m[p], m[i]
        for k in range(3):
            if k != i:
                f = m[k][i] / m[i][i]
                m[k] = [u - f * v for u, v in zip(m[k], m[i])]
    return [m[i][3] / m[i][i] for i in range(3)]


def foot_loads(points, kg, cx, cy):
    """Upward force on each foot (N). Exact for three feet. For more, the split of
    equally springy legs. A negative value means that foot would lift: tipping."""
    w = kg * G
    rows = [(1.0, x, y) for x, y in points]
    a = [[sum(r[i] * r[j] for r in rows) for j in range(3)] for i in range(3)]
    k = solve3(a, [w, w * cx, w * cy])
    return [sum(k[i] * r[i] for i in range(3)) for r in rows]


def tip_margin(points, cx, cy):
    """Metres from the centre of mass to the nearest tipping edge, minus = tips."""
    pts = sorted(set(points))

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1])
                                  - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    hull = half(pts) + half(pts[::-1])
    best = math.inf
    for (x1, y1), (x2, y2) in zip(hull, hull[1:] + hull[:1]):
        best = min(best, ((x2 - x1) * (cy - y1) - (y2 - y1) * (cx - x1))
                   / math.hypot(x2 - x1, y2 - y1))
    return best


def leg_torques(robot, load, out, side):
    """(hip, thigh, knee) torque in Nm for `load` N on a foot `out` m from the thigh
    pivot. `side` is a sideways push at the floor, taken in its worst direction."""
    k = two_link(robot.femur, robot.tibia, out, -robot.hip_h)
    if k is None:
        raise ValueError(f"leg cannot reach {out:.3f} m out at hip height {robot.hip_h}")
    knee_h = robot.hip_h + k[1]
    push = side * load
    return (push * (robot.coxa + out),
            load * abs(out) + push * robot.hip_h,
            load * abs(out - k[0]) + push * knee_h)


TRIPODS = (("LF", "RM", "LR"), ("RF", "LM", "RR"))
ALL = ("LF", "LM", "LR", "RF", "RM", "RR")
FOURS = (("LF", "RA", "LB", "RR"), ("RF", "LA", "RB", "LR"))  # eight legs, half down


@dataclass
class Case:
    name: str
    margin: float
    torque: tuple     # worst (hip, thigh, knee)
    heat: tuple       # worst long-run average of the same
    amps: float
    kg: float
    tilt: float       # degrees of floor slope before it tips
    bend: float       # Nm trying to bend the hip pivot over


def run_case(robot, name, gait, reach, bottle):
    """gait: 'stand' six feet, 'tripod' three at a time, 'wave' one foot lifts."""
    parts = weights(robot, reach, bottle)
    kg, cx, cy, cz = centre(parts)
    walk = gait != "stand"
    names = tuple(hips(robot))
    half = {4: (), 6: TRIPODS, 8: FOURS}[robot.legs]
    groups = {"stand": (names,), "tripod": half,
              "wave": tuple(tuple(n for n in names if n != up) for up in names)}[gait]
    share = {"stand": 1.0, "tripod": 0.5, "wave": 1 - 1 / robot.legs}[gait]  # time each foot is down
    steps = [robot.stride * (i / 10 - 0.5) for i in range(11)] if walk else [0.0]
    m = motors(robot)
    worst, margin, amps, bend = [0.0] * 3, math.inf, [], 0.0
    square = {n: [[], [], []] for n in names}
    for s in steps:
        spots = feet(robot, s - (robot.lean if bottle else 0))
        for g in groups:
            pts = [spots[n] for n in g]
            margin = min(margin, tip_margin(pts, cx, cy))
            total = 0.0
            for n, load in zip(g, foot_loads(pts, kg, cx, cy)):
                hx, hy, _ = hips(robot)[n]
                out = math.hypot(spots[n][0] - hx, spots[n][1] - hy) - robot.coxa
                load = max(load, 0)
                peak = leg_torques(robot, load * (robot.jolt if walk else 1.0), out, robot.side)
                calm = leg_torques(robot, load, out, 0.0)
                worst = [max(a, b) for a, b in zip(worst, peak)]
                bend = max(bend, load * (robot.jolt if walk else 1.0) * (robot.coxa + out))
                for i in range(3):
                    square[n][i].append(calm[i] ** 2)
                total += sum(m[j].amps(t) for j, t in zip(("hip", "thigh", "knee"), calm))
            total += (robot.legs - len(g)) * sum(m[j].amps_run for j in ("hip", "thigh", "knee"))
            amps.append(total)
    heat = tuple(max(math.sqrt(share * sum(square[n][i]) / len(square[n][i])) for n in names)
                 for i in range(3))
    sh, el = arm_torques(m, robot, reach, robot.grip_low + 0.10, bottle)
    if bottle and walk and reach == robot.tuck and robot.carry_rest:
        sh = el = 0.0
    arm = (robot.shoulder_count * m["shoulder"].amps(sh / robot.shoulder_count)
           + m["elbow"].amps(el))
    volts = m["thigh"].volts
    current = sum(amps) / len(amps) + arm + robot.electronics_w / volts
    return Case(name, margin, tuple(worst), heat, current, kg,
                math.degrees(math.atan2(margin, cz)), bend)


def cases(robot):
    return [
        run_case(robot, "Stand, lift bottle at full reach", "stand", robot.reach, True),
        run_case(robot, "Walk empty, three legs", "tripod", robot.tuck, False),
        run_case(robot, "Carry tucked, one leg at a time", "wave", robot.tuck, True),
        run_case(robot, "Carry tucked, three legs", "tripod", robot.tuck, True),
        run_case(robot, "WORST: three legs, full reach", "tripod", robot.reach, True),
    ]


def arm_worst(robot):
    """Highest shoulder and elbow torque anywhere the arm works, and when tucked."""
    m = motors(robot)
    best = [0.0, 0.0]
    for i in range(21):
        for k in range(21):
            r = robot.tuck + (robot.reach - robot.tuck) * i / 20
            z = robot.grip_low + (robot.grip_high - robot.grip_low) * k / 20
            t = arm_torques(m, robot, r, z, True)
            best = [max(a, abs(b)) for a, b in zip(best, t)]
    tucked = arm_torques(m, robot, robot.tuck, robot.grip_low + 0.10, True)
    return best, tucked


def motor_cost(robot):
    m = motors(robot)
    return (robot.legs * (m["hip"].usd + m["thigh"].usd + m["knee"].usd)
            + robot.shoulder_count * m["shoulder"].usd + m["elbow"].usd)


def verdict(limit, value):
    """How many times over the limit covers the value."""
    return math.inf if value <= 0 else limit / value


def report(robot):
    m = motors(robot)
    empty = centre(weights(robot, robot.tuck, False))[0]
    print(f"\n=== {robot.name} ===")
    print(f"Weight {empty / 0.45359237:.1f} lb empty, {(empty + robot.bottle_kg) / 0.45359237:.1f} lb with the bottle. "
          f"Motors about ${motor_cost(robot):.0f}.")
    print("\nJoint limits (Nm):   few seconds   minutes")
    for j in ("hip", "thigh", "knee", "shoulder", "elbow"):
        n = robot.shoulder_count if j == "shoulder" else 1
        print(f"  {j:9s}{m[j].short * n:14.1f}{m[j].hold * n:11.1f}   {n} x {m[j].name}")
    (sh, el), (tsh, tel) = arm_worst(robot)
    ns = robot.shoulder_count
    print("\nArm (Nm needed, and margin = limit / need; 1.0 is the edge):")
    print(f"  shoulder, full reach {sh:5.1f}  margin {verdict(ns * m['shoulder'].short, sh):.2f} (seconds)")
    print(f"  elbow, worst place   {el:5.1f}  margin {verdict(m['elbow'].short, el):.2f} (seconds)")
    print(f"  shoulder, tucked     {tsh:5.1f}  margin {verdict(ns * m['shoulder'].hold, tsh):.2f} (minutes)")
    print(f"  elbow, tucked        {tel:5.1f}  margin {verdict(m['elbow'].hold, tel):.2f} (minutes)")
    if robot.carry_rest:
        print("  With the carry rest, the frame holds the tucked bottle and the arm motors idle.")
    print("\nLegs: worst torque in Nm, then margin for seconds / for minutes")
    print(f"  {'':34s}{'hip':>10s}{'thigh':>17s}{'knee':>17s}{'tip room':>10s}{'slope':>7s}"
          f"{'amps':>6s}{'min':>5s}")
    done = cases(robot)
    for c in done:
        cells = f"{c.torque[0]:5.1f} {verdict(m['hip'].short, c.torque[0]):4.1f}"
        for j, t, h in list(zip(("hip", "thigh", "knee"), c.torque, c.heat))[1:]:
            cells += f"{t:6.1f} {verdict(m[j].short, t):4.2f}/{verdict(m[j].hold, h):4.2f} "
        mins = robot.battery_ah * robot.battery_use / c.amps * 60
        print(f"  {c.name:34s}{cells}{c.margin * 1000:7.0f} mm{c.tilt:5.0f}\u00b0{c.amps:6.1f}{mins:5.0f}")
    print(f"\nBending load on a hip pivot: {max(c.bend for c in done[:-1]):.1f} Nm. "
          "Bearings must take it, not the servo.")
    top = (robot.legs * sum(m[j].amps_top for j in ("hip", "thigh", "knee"))
           + ns * m["shoulder"].amps_top + m["elbow"].amps_top)
    print(f"Every motor jammed at once: {top:.0f} A at about {m['thigh'].volts:.0f} V. "
          "Fuses must stop this.")


# ---------------------------------------------------------------- testing the script
def self_check():
    robot = CONCEPTS["medium"]
    m = motors(robot)
    done = []

    def ok(name, cond):
        done.append(cond)
        print(("ok    " if cond else "FAIL  ") + name)

    def near(a, b, tol=1e-6):
        return abs(a - b) <= tol * max(1.0, abs(b))

    # Hand sums.
    ok("1 kg on a 1 m flat arm needs 9.81 Nm", near(arm_torques(
        {"elbow": replace(m["elbow"], kg=0)}, replace(
            robot, upper=0.5, fore=0.5, bottle_kg=1, claw_kg=0, upper_kg=0, fore_kg=0,
            shoulder_z=0), 1.0, 0.0, True)[0], 9.81))
    tri = [(0, 0), (3, 0), (0, 3)]
    ok("a load at the middle of three feet splits evenly",
       all(near(f, G) for f in foot_loads(tri, 3, 1, 1)))
    ok("a load right over one foot sits on that foot only",
       all(near(a, b) for a, b in zip(foot_loads(tri, 2, 3, 0), (0, 2 * G, 0))))
    ok("tip room in a 3-4-5 triangle is 1 at its inner centre",
       near(tip_margin([(0, 0), (4, 0), (0, 3)], 1, 1), 1))

    # Laws of physics, on the real design.
    spots, bal, agree = feet(robot, 0.02), True, True
    for g in TRIPODS + (ALL,):
        pts = [spots[n] for n in g]
        for cx, cy in ((0, 0), (0.05, 0.02), (0.4, 0), (-0.02, 0.3)):
            f = foot_loads(pts, 9, cx, cy)
            bal &= near(sum(f), 9 * G)
            bal &= near(sum(a * p[0] for a, p in zip(f, pts)), 9 * G * cx)
            bal &= near(sum(a * p[1] for a, p in zip(f, pts)), 9 * G * cy)
            if len(g) == 3:
                agree &= (min(f) < 0) == (tip_margin(pts, cx, cy) < 0)
    ok("foot loads balance the weight and its leverage", bal)
    ok("a foot goes light exactly when the tipping sum says it tips", agree)

    # Energy test: torque must equal how fast the height energy changes with the joint
    # angle. It uses joint angles and none of the lever arms used above.
    good = True
    for reach, z in ((0.30, 0.37), (0.15, 0.30), (0.25, 0.47)):
        ex, ez = two_link(robot.upper, robot.fore, reach, z - robot.shoulder_z)
        a1 = math.atan2(ez, ex)
        a2 = math.atan2(z - robot.shoulder_z - ez, reach - ex)
        tip = robot.bottle_kg + robot.claw_kg

        def energy(p, q):
            e = robot.upper * math.sin(p)
            t = e + robot.fore * math.sin(q)
            return G * (tip * t + robot.fore_kg * (e + t) / 2 + m["elbow"].kg * e
                        + robot.upper_kg * e / 2)
        h = 1e-6
        want = ((energy(a1 + h, a2 + h) - energy(a1 - h, a2 - h)) / (2 * h),
                (energy(a1, a2 + h) - energy(a1, a2 - h)) / (2 * h))
        got = arm_torques(m, robot, reach, z, True)
        good &= all(near(a, b, 1e-4) for a, b in zip(got, want))
    ok("arm torques match the energy method", good)

    good = True
    for out in (0.05, 0.085, 0.12):
        kx, kz = two_link(robot.femur, robot.tibia, out, -robot.hip_h)
        a1, a2 = math.atan2(kz, kx), math.atan2(-robot.hip_h - kz, out - kx)

        def foot_z(p, q):
            return robot.femur * math.sin(p) + robot.tibia * math.sin(q)
        h = 1e-6
        thigh = 50 * (foot_z(a1 + h, a2 + h) - foot_z(a1 - h, a2 - h)) / (2 * h)
        knee = 50 * (foot_z(a1, a2 + h) - foot_z(a1, a2 - h)) / (2 * h)
        got = leg_torques(robot, 50, out, 0)
        good &= near(got[1], abs(thigh), 1e-4) and near(got[2], abs(knee), 1e-4)
        good &= near(math.hypot(kx, kz), robot.femur)
        good &= near(math.hypot(out - kx, robot.hip_h + kz), robot.tibia)
    ok("leg torques match the energy method, and the leg parts keep their length", good)

    # Things that must move the right way.
    base = cases(robot)[2]
    heavy = cases(replace(robot, bottle_kg=3.0))[2]
    wide = cases(replace(robot, foot_out=0.11))[2]
    ok("a heavier bottle needs more leg torque and more current",
       heavy.torque[1] > base.torque[1] and heavy.amps > base.amps)
    ok("wider feet need more thigh torque but give more tip room",
       wide.torque[1] > base.torque[1] and wide.margin > base.margin)
    far = weights(robot, 0.9, True)
    ok("an absurdly long reach is reported as tipping",
       tip_margin([spots[n] for n in ALL], *centre(far)[1:3]) < 0)
    print(f"\n{sum(done)} of {len(done)} checks passed")
    return all(done)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--concept", choices=CONCEPTS)
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--servo-strength", type=float, default=1.0, metavar="SHARE",
                    help="share of the claimed torque that motors without a maker's rating deliver")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if self_check() else 1)
    if not 0 < a.servo_strength <= 1.5:
        ap.error("--servo-strength is a share, for example 0.73")
    for key, m in MOTORS.items():
        if not m.rated:
            MOTORS[key] = replace(m, top=m.top * a.servo_strength)
    chosen = [CONCEPTS[a.concept]] if a.concept else list(CONCEPTS.values())
    if a.list:
        for f in fields(Robot):
            print(f"{f.name:16s}{getattr(chosen[0], f.name)}")
        return
    kinds = {f.name: type(getattr(CONCEPTS["medium"], f.name)) for f in fields(Robot)}
    for item in a.set:
        key, _, val = item.partition("=")
        if key not in kinds or not val:
            ap.error(f"unknown size '{item}', see --list")
        if key.endswith("_motor") and val not in MOTORS:
            ap.error(f"unknown motor '{val}', choose from {', '.join(MOTORS)}")
        try:
            chosen = [replace(c, **{key: kinds[key](val)}) for c in chosen]
        except ValueError:
            ap.error(f"'{val}' is not a number that {key} can use")
    for c in chosen:
        try:
            report(c)
        except ValueError as e:
            print(f"\n{c.name}: this shape does not work: {e}")


if __name__ == "__main__":
    main()
