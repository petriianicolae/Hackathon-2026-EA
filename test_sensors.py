#!/usr/bin/env python3
"""
Quick hardware check before running line_navigator.py.
Same pins and settings as line_navigator.py.

  python3 test_sensors.py          -> live readout of the 3 line sensors + ultrasonic
  python3 test_sensors.py motors   -> each wheel forward / backward for 1 s (lift the car first!)
"""

import sys
import time

from gpiozero import DigitalInputDevice, DistanceSensor

import line_navigator as L


def sensors():
    kw = dict(pull_up=None, active_state=L.LINE_ACTIVE_HIGH)
    left = DigitalInputDevice(L.PIN_LINE_L, **kw)
    mid = DigitalInputDevice(L.PIN_LINE_M, **kw)
    right = DigitalInputDevice(L.PIN_LINE_R, **kw)
    sonar = DistanceSensor(echo=L.PIN_ECHO, trigger=L.PIN_TRIG, max_distance=2.0)
    print("Move the car over the black line by hand. Ctrl+C to stop.")
    print("Over the line a sensor should show #, on the floor it should show .")
    try:
        while True:
            l, m, r = (s.is_active for s in (left, mid, right))
            mark = lambda v: "#" if v else "."
            d = sonar.distance * 100
            print(f"\r  L {mark(l)}  M {mark(m)}  R {mark(r)}    raw pins L={left.value} M={mid.value} R={right.value}"
                  f"    distance {d:6.1f} cm   ", end="", flush=True)
            time.sleep(0.1)
    except KeyboardInterrupt:
        print()


def motors():
    d = L.Drive()
    print("Lift the car so the wheels are in the air!")
    time.sleep(2)
    for name, motor in (("LEFT", d.left), ("RIGHT", d.right)):
        for speed, word in ((0.5, "forward"), (-0.5, "backward")):
            print(f"  {name} wheel {word}")
            motor.set(speed)
            time.sleep(1)
            motor.set(0)
            time.sleep(0.5)
    print("Done. If a wheel turned the wrong way, flip INVERT_LEFT / INVERT_RIGHT in line_navigator.py")


if __name__ == "__main__":
    motors() if "motors" in sys.argv[1:] else sensors()
