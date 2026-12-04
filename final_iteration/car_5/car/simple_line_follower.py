#!/usr/bin/env python3
"""
Simple line follower - only the 3 line sensors and the 2 motors.
No camera, no ultrasonic, no signs.
It never stops: if the line is lost it keeps turning to the side where it saw it last
(or keeps going straight if it was going straight).

Run:  python3 simple_line_follower.py      (Ctrl+C to stop)
"""

import time

from gpiozero import DigitalInputDevice, DigitalOutputDevice, PWMOutputDevice

# ---------- pins (BCM) ----------
ENA_RIGHT, IN1, IN2 = 18, 7, 16     # right motor
ENB_LEFT, IN3, IN4 = 12, 20, 21     # left motor
SENSOR_L, SENSOR_M, SENSOR_R = 24, 25, 8

# ---------- settings ----------
LINE_IS_LOW = True       # sensor gives LOW over the black line (set False if it's the other way)
INVERT_LEFT = False      # flip if a wheel goes backwards
INVERT_RIGHT = False

SPEED = 0.50             # base speed on straight line, 0..1
KP = 0.25                # how hard it steers on small errors
KD = 0.08                # calms down the wobbling

# corners: outer wheel pushes hard, inner wheel goes backwards -> the car pivots
# and doesn't get stuck in the corner
CORNER_OUTER = 0.90
CORNER_INNER = -0.50

MIN_DUTY = 0.35          # below this the motors only buzz, so anything smaller is raised to it
PWM_FREQ = 200           # Hz, lower frequency = more torque at low speed on the L298N


# ---------- motors ----------
class Motor:
    def __init__(self, en, in_a, in_b, invert):
        self.en = PWMOutputDevice(en, frequency=PWM_FREQ)
        self.a = DigitalOutputDevice(in_a)
        self.b = DigitalOutputDevice(in_b)
        self.invert = invert

    def set(self, speed):
        speed = max(-1.0, min(1.0, -speed if self.invert else speed))
        if abs(speed) < 0.05:                  # practically zero -> stop
            self.stop()
            return
        if abs(speed) < MIN_DUTY:              # too weak to turn the wheel -> give it the minimum
            speed = MIN_DUTY if speed > 0 else -MIN_DUTY
        if speed > 0:
            self.a.on(); self.b.off()
        else:
            self.a.off(); self.b.on()
        self.en.value = abs(speed)

    def stop(self):
        self.a.off(); self.b.off(); self.en.value = 0


left_motor = Motor(ENB_LEFT, IN3, IN4, INVERT_LEFT)
right_motor = Motor(ENA_RIGHT, IN1, IN2, INVERT_RIGHT)

# ---------- sensors ----------
kw = dict(pull_up=None, active_state=not LINE_IS_LOW)   # "active" = over the line
sensor_l = DigitalInputDevice(SENSOR_L, **kw)
sensor_m = DigitalInputDevice(SENSOR_M, **kw)
sensor_r = DigitalInputDevice(SENSOR_R, **kw)


def read_error(last_error):
    """Where is the line? negative = left, 0 = middle, positive = right."""
    l, m, r = sensor_l.is_active, sensor_m.is_active, sensor_r.is_active
    if l and m and r:
        return 0          # crossing: go straight
    if l and m:
        return -1
    if m and r:
        return 1
    if m:
        return 0
    if l:
        return -2
    if r:
        return 2
    # no sensor sees the line: keep doing what we did last
    # (turning to the side where it disappeared, or straight if it was straight)
    if last_error < 0:
        return -3
    if last_error > 0:
        return 3
    return 0


def main():
    last_error = 0
    print("Line follower running, Ctrl+C to stop")
    try:
        while True:
            error = read_error(last_error)

            if error <= -2:                    # sharp corner / lost on the left -> pivot left
                left, right = CORNER_INNER, CORNER_OUTER
            elif error >= 2:                   # sharp corner / lost on the right -> pivot right
                left, right = CORNER_OUTER, CORNER_INNER
            else:                              # small error -> smooth PD steering
                correction = KP * error + KD * (error - last_error)
                left, right = SPEED + correction, SPEED - correction

            left_motor.set(left)
            right_motor.set(right)
            last_error = error
            time.sleep(0.01)                   # ~100 times per second
    except KeyboardInterrupt:
        pass
    finally:
        left_motor.stop(); right_motor.stop()
        print("motors off")


if __name__ == "__main__":
    main()
