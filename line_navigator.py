#!/usr/bin/env python3
"""
LineNavigator - control logic for the RPi 5 line-follower (Code Quest 2026).

Covers the functional requirements from the rules sheet:
  1. Line detection         - 3 IR sensors (L / M / R)
  2. Motion control         - PID on the line error, differential drive via L298N
  3. Obstacle avoidance     - HC-SR04 (trigger) + camera (early slow-down)
  4. Traffic light          - waits for GREEN on the monitor before starting,
                              RED = stop, YELLOW = get ready (doesn't stop), GREEN = go
  + road signs              - turn left / turn right / roundabout 2-3-4 /
                              lightning = faster / fuel pump = slower

The signs are read by our own small neural nets (sign_model/): blue disc ->
white symbol only -> edges -> sign MLP; roundabouts -> digit MLP (digit cut
out of the ring) x number MLP (whole sign), then a vote over several frames.
numpy only. The monitor colour is read
with HSV thresholds. Needs sign_model/ next to this file.

Run:   python3 line_navigator.py               (with camera + model)
       python3 line_navigator.py --no-camera   (line following + sonar only)
"""

import argparse
import os
import sys
import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass

# our sign model lives in ./sign_model
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sign_model"))
import line_camera          # noqa: E402  camera as a line sensor

import cv2
import numpy as np
from gpiozero import (DigitalInputDevice, DigitalOutputDevice, DistanceSensor,
                      PWMOutputDevice)

# =============================================================================
# PINS (BCM numbering)
# =============================================================================
PIN_ENA_RIGHT = 18      # physical pin 12, PWM right motor
PIN_ENB_LEFT = 12       # physical pin 32, PWM left motor
PIN_IN1, PIN_IN2 = 7, 16    # right motor direction
PIN_IN3, PIN_IN4 = 20, 21   # left motor direction

PIN_LINE_L, PIN_LINE_M, PIN_LINE_R = 24, 25, 8

PIN_TRIG, PIN_ECHO = 23, 15  # HC-SR04 - ECHO is 5 V: use a voltage divider!

# =============================================================================
# TUNING - adjust on the track
# =============================================================================
INVERT_LEFT = False         # flip if a wheel spins backwards on "forward"
INVERT_RIGHT = False
LINE_ACTIVE_HIGH = False    # False: sensor outputs LOW over the black line
PWM_FREQ = 1000

LOOP_DT = 0.01              # 100 Hz control loop

BASE_SPEED = 0.45           # duty 0..1
SLOW_SPEED = 0.30
MAX_SPEED = 0.80
APPROACH_SPEED = 0.33       # while waiting for a junction (pending turn)
ROUNDABOUT_SPEED = 0.35
ACCEL = 1.5                 # duty per second (soft start / speed changes)

KP, KI, KD = 0.30, 0.01, 0.010
I_LIMIT = 2.0
D_FILTER = 0.2              # low-pass on the derivative (0..1)

TURN_SPEED = 0.45
TURN_APPROACH_TIME = 0.15   # drive forward so the axle is over the junction
TURN_MIN_TIME = 0.20        # spin at least this long before looking for line
TURN_TIMEOUT = 3.0
UTURN_MIN_TIME = 0.60

JUNCTION_CONFIRM = 2        # consecutive samples
JUNCTION_DEBOUNCE = 0.8     # s, ignore new junctions right after one
PENDING_TURN_TIMEOUT = 60.0 # s, a turn sign is used at the NEXT junction (any kind); forgotten only after this

LINE_LOST_TIMEOUT = 0.6     # s with no sensor on line -> keep going on our own (never stops)
SEARCH_TIME = 2.0
# line lost: pivot to the side where it disappeared (outer wheel hard, inner backwards),
# or keep going straight if it was straight (gap in the line)
LOST_OUTER = 0.80
LOST_INNER = -0.40
# Camera as a look-ahead line sensor (line_camera.py). It's tilted up, so the line it sees
# is far in front of the car = what's COMING, not where the car is now. So:
#  - the IR sensors steer (they know where the car is now)
#  - a curve coming up -> slow down before it (CURVE_SLOWDOWN)
#  - a small early push into the curve (CAM_FF)
#  - IR lost the line -> the camera says where it went
CAM_LINE = True             # use the camera for line following
CAM_BLEND = 0.0             # mix camera into the position error when IR sees the line (0 = IR only,
                            # raise it only if the camera is tilted down and sees the floor near the car)
CAM_NEAR_W = 0.6            # look-ahead = bottom of the picture ...
CAM_FAR_W = 0.4             # ... + top of the picture (further ahead)
CAM_FF = 0.05               # early steering into a coming curve (duty at full look-ahead), 0 = off
IR_LOST_TRUST = 0.6         # s, IR just lost the line -> keep steering by where IR saw it last,
                            # only after this ask the camera (it sees the future, not where the line is now)
CURVE_SLOWDOWN = 0.40       # a sharp curve ahead -> speed down by this part (0.4 = 40 % slower)
CURVE_FULL = 0.5            # look-ahead from which the slowdown is full (0 = straight ahead, 1 = frame edge)
CAM_MAX_AGE = 0.35          # s, older camera results are not used
# sharp corner: pivot hard instead of a soft PID curve
CORNER_PIVOT = True
CORNER_ERROR = 2.0          # |error| from here on counts as a sharp corner (IR outer sensor only = 2)
CORNER_OUTER = 0.90
CORNER_INNER = -0.45

OBSTACLE_DIST = 0.20        # m, start avoidance
AVOID_SIDE = "left"         # go around the obstacle on this side
AVOID_BACK_SPEED = 0.45     # first back up far enough, so the arc around meets the line again
AVOID_BACK_TIME = 0.8       # s
AVOID_SPIN_TIME = 0.45      # ~60 deg spin away from the line
AVOID_ARC_OUTER = 0.55
AVOID_ARC_INNER = 0.22
AVOID_IGNORE_LINE = 0.5     # s, don't react to the line we just left
AVOID_TIMEOUT = 5.0
SONAR_IGNORE_AFTER_AVOID = 1.5

WAIT_FOR_GREEN = True       # don't move at the start until the monitor is green
# The light goes RED -> YELLOW -> GREEN, so yellow only comes while we already wait at red.
# Yellow never stops the car (the wooden floor can look yellow) - it only means "prepare".
YELLOW_STOPS = False
LIGHT_CONFIRM_FRAMES = 4    # a light colour must be seen in this many frames within VOTE_WINDOW (no random stops)
ROUNDABOUT_SIDE = "right"   # turn used to enter AND to exit the roundabout
# The roundabout has 1 way in and 1 way out. The number on the sign = how many full rounds.
# Every junction is counted, the way in included:  total = JUNCTIONS_PER_LAP * rounds + FIRST_EXIT + 1
#   2 rounds -> way in (1), out (2), in (3), out (4), in (5), out (6) -> leaves at junction 6
JUNCTIONS_PER_LAP = 2       # branches you pass in one full round (way in + way out)
FIRST_EXIT = 1              # after entering, the way out is the 1st branch you meet (2 if the way in comes first)
ROUNDABOUT_ENTRY_TIMEOUT = 20.0   # s, after seeing the sign, the next junction is the way in
ROUNDABOUT_IGNORE_AFTER = 10.0    # s, after leaving, ignore the same sign (it's still in view)

# Vision
CAM_SIZE = (1600, 1200)     # full frame: signs are cut out of this (sharp, readable from far)
DETECT_WIDTH = 800          # blue discs are searched on a copy this wide (fast)
CAMERA_UPSIDE_DOWN = True   # camera is mounted upside down -> turn the picture 180 degrees
MIN_CONF = 0.75             # softmax probability needed to trust a sign (one frame)
# A sign counts when it was seen in CONFIRM_FRAMES frames within the last VOTE_WINDOW seconds
# (not "in a row" any more: one bad frame doesn't reset it). It fires once, and can fire again
# only after it was out of view for FORGET_TIME.
CONFIRM_FRAMES = 3
VOTE_WINDOW = 1.5           # s
FORGET_TIME = 2.5           # s
EVENT_COOLDOWN = 4.0        # s (kept for the roundabout re-entry check)
DEFAULT_MIN_AREA = 0.003    # sign area / frame area - "sign is close enough" (~17 px radius at 800x600)
MIN_AREA = {"light_red": 0.03, "light_yellow": 0.03, "light_green": 0.03,
            "obstacle": 0.05}
LIGHT_STALE = 1.0           # s, light state expires if not seen
# roundabout number: one frame can be wrong, so every frame votes (bigger = closer = counts more)
RB_MIN_CONF = 0.6           # sign net must be this sure it's a roundabout
RB_VOTE_WINDOW = 5.0        # s, votes older than this are forgotten
RB_MIN_SHARE = 0.6          # winning number needs this share of the votes

# Map your model's class names -> names used here.
LABEL_MAP = {
    "TURN_LEFT": "turn_left",
    "TURN_RIGHT": "turn_right",
    # ROUNDABOUT_2/3/4/? are handled by DetectionFilter._roundabout (vote over frames)
    "LIGHTNING": "speed_up",
    "FUEL": "slow_down",
    "RED": "light_red",
    "YELLOW": "light_yellow",
    "GREEN": "light_green",
    # "NONE" is not here -> ignored
}


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    if WEB_LOG is not None:
        WEB_LOG(line)          # also shown on the web dashboard


WEB_LOG = None


def other(side):
    return "right" if side == "left" else "left"


# =============================================================================
# HARDWARE
# =============================================================================
class Motor:
    def __init__(self, in_a, in_b, en, invert=False):
        self.a = DigitalOutputDevice(in_a)
        self.b = DigitalOutputDevice(in_b)
        self.en = PWMOutputDevice(en, frequency=PWM_FREQ)
        self.invert = invert

    def set(self, speed):
        """speed in -1..1"""
        speed = max(-1.0, min(1.0, speed))
        if self.invert:
            speed = -speed
        if abs(speed) < 0.01:
            self.a.off(); self.b.off(); self.en.value = 0
            return
        if speed > 0:
            self.a.on(); self.b.off()
        else:
            self.a.off(); self.b.on()
        self.en.value = abs(speed)

    def brake(self):
        self.a.on(); self.b.on(); self.en.value = 1


class Drive:
    def __init__(self):
        self.right = Motor(PIN_IN1, PIN_IN2, PIN_ENA_RIGHT, INVERT_RIGHT)
        self.left = Motor(PIN_IN3, PIN_IN4, PIN_ENB_LEFT, INVERT_LEFT)
        self.cmd = (0.0, 0.0)       # last command, for the dashboard

    def set(self, left, right):
        self.cmd = (left, right)
        self.left.set(left)
        self.right.set(right)

    def spin(self, side, speed):
        if side == "left":
            self.set(-speed, speed)
        else:
            self.set(speed, -speed)

    def stop(self):
        self.set(0, 0)

    def brake(self, t=0.1):
        self.left.brake(); self.right.brake()
        time.sleep(t)
        self.stop()


class LineSensors:
    def __init__(self):
        kw = dict(pull_up=None, active_state=LINE_ACTIVE_HIGH)
        self.l = DigitalInputDevice(PIN_LINE_L, **kw)
        self.m = DigitalInputDevice(PIN_LINE_M, **kw)
        self.r = DigitalInputDevice(PIN_LINE_R, **kw)

    def read(self):
        return self.l.is_active, self.m.is_active, self.r.is_active


class PID:
    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.reset()

    def reset(self):
        self.i = 0.0
        self.d = 0.0
        self.prev_e = None
        self.prev_t = None

    def update(self, e, now):
        dt = LOOP_DT if self.prev_t is None else max(1e-3, now - self.prev_t)
        self.i = max(-I_LIMIT, min(I_LIMIT, self.i + e * dt))
        if self.prev_e is not None:
            raw_d = (e - self.prev_e) / dt
            self.d = D_FILTER * raw_d + (1 - D_FILTER) * self.d
        self.prev_e, self.prev_t = e, now
        return self.kp * e + self.ki * self.i + self.kd * self.d


def line_error(l, m, r, last_error):
    """Negative = line is to the left. Returns (error, line_seen)."""
    if l and m and r:
        return 0.0, True
    if l and m:
        return -1.0, True
    if m and r:
        return 1.0, True
    if m:
        return 0.0, True
    if l:
        return -2.0, True
    if r:
        return 2.0, True
    # lost: keep steering hard towards the side we last saw it
    if last_error <= -0.5:
        return -3.0, False
    if last_error >= 0.5:
        return 3.0, False
    return 0.0, False


# =============================================================================
# VISION
# =============================================================================
@dataclass
class Detection:
    label: str          # class name from your model
    confidence: float   # 0..1
    area: float         # bbox area / frame area, 0..1 (proxy for distance)


class SignDetector:
    """Our two nets: preprocessing.extract() finds the blue discs and keeps only the
    white symbol, the sign net says which sign it is, for roundabouts the digit net
    reads the number inside the ring. The monitor colour is checked on the same frame."""

    def __init__(self):
        import preprocessing
        from sign_classifier import SignReader
        self.P = preprocessing
        here = os.path.dirname(os.path.abspath(__file__))
        self.reader = SignReader(os.path.join(here, "sign_model"))
        self.last_signs = []            # (ellipse, name, prob) of the last frame, for the dashboard
        self.last_small = None
        self.last_light = None
        log("sign + digit models loaded")

    def detect(self, frame):
        P = self.P
        small, scale, items = P.scan(frame, DETECT_WIDTH)
        h, w = small.shape[:2]
        out, drawn = [], []
        for it in items:
            ellipse = it["ellipse"]
            (_, _), (ew, eh), _ = ellipse
            if "reason" in it:      # blue disc we can't read - only shown on the dashboard
                drawn.append((ellipse, it["reason"], 0.0))
                continue
            name, prob = self.reader.read(it["crop"], it["mask"], it["feat"])
            # ROUNDABOUT_? = it's a roundabout but the number isn't sure in this frame
            out.append(Detection(name, prob, np.pi * ew * eh / 4 / (w * h)))
            drawn.append((ellipse, name, prob))
        light, box = P.detect_light_box(small)
        if light:
            out.append(Detection(light, 1.0, 1.0))
        self.last_small = small
        self.last_signs, self.last_light = drawn, (light, box) if light else None
        return out


class DetectionFilter:
    """Turns noisy per-frame detections into clean one-shot events (signs) and a
    continuous state (traffic light). Every frame votes; a sign fires when it has
    CONFIRM_FRAMES votes in the last VOTE_WINDOW seconds - frames in between can miss it."""

    def __init__(self):
        self.lock = threading.Lock()
        self.hits = defaultdict(deque)      # label -> times it was seen
        self.last_seen = {}
        self.fired = set()                  # fired and still in view -> don't fire again
        self.last_fired = {}
        self.events = deque()
        self.light = None
        self.light_t = 0.0
        self.obstacle_t = 0.0
        self.rb_votes = deque()             # (time, number or None, weight)
        self.cam_line = None                # (time, near, far, found, points) from line_camera
        self.cam_mask = None

    def _rb_number(self):
        w = defaultdict(float)
        for _, num, weight in self.rb_votes:
            if num:
                w[num] += weight
        if not w:
            return None
        num = max(w, key=w.get)
        return num if w[num] >= RB_MIN_SHARE * sum(w.values()) else None

    def roundabout_number(self):
        """Current best guess of the roundabout number (it gets better as we get closer)."""
        with self.lock:
            return self._rb_number()

    def push(self, detections, now):
        present = {}
        for d in detections:
            if d.area < DEFAULT_MIN_AREA:
                continue
            if d.label.startswith("ROUNDABOUT"):
                # ROUNDABOUT_2/3/4/? all mean "a roundabout is there", the number is voted apart
                if d.confidence >= RB_MIN_CONF:
                    if "roundabout" not in present or d.area > present["roundabout"].area:
                        present["roundabout"] = d
                continue
            label = LABEL_MAP.get(d.label)
            if label is None or d.confidence < MIN_CONF:
                continue
            if label not in present or d.confidence > present[label].confidence:
                present[label] = d

        with self.lock:
            for label, d in present.items():
                self.hits[label].append(now)
                self.last_seen[label] = now
                if label == "roundabout":
                    num = d.label.split("_")[1]
                    # bigger (closer) = more reliable
                    self.rb_votes.append((now, None if num == "?" else num, d.area * d.confidence))
            for label, q in self.hits.items():
                while q and now - q[0] > VOTE_WINDOW:
                    q.popleft()
                if now - self.last_seen.get(label, 0) > FORGET_TIME:
                    self.fired.discard(label)
            while self.rb_votes and now - self.rb_votes[0][0] > RB_VOTE_WINDOW:
                self.rb_votes.popleft()

            # traffic light: the colour with the most votes, if it has enough
            lights = {l: len(self.hits[l]) for l in ("light_red", "light_yellow", "light_green")}
            best = max(lights, key=lights.get)
            if lights[best] >= LIGHT_CONFIRM_FRAMES and best in present:
                self.light, self.light_t = best[6:], now

            # signs
            for label in present:
                if label.startswith("light_") or label in self.fired:
                    continue
                if len(self.hits[label]) < CONFIRM_FRAMES:
                    continue
                if label == "roundabout":
                    num = self._rb_number()
                    if not num:
                        continue            # wait until the number is readable
                    self.events.append(f"roundabout_{num}")
                elif label == "obstacle":
                    self.obstacle_t = now
                    continue
                else:
                    self.events.append(label)
                self.fired.add(label)
                self.last_fired[label] = now

    def votes(self):
        """For the dashboard: label -> (votes in the window, already fired)."""
        with self.lock:
            return {l: (len(q), l in self.fired) for l, q in self.hits.items() if q}

    def pop_events(self):
        with self.lock:
            ev = list(self.events)
            self.events.clear()
            return ev

    def current_light(self, now):
        with self.lock:
            return self.light if now - self.light_t < LIGHT_STALE else None

    def obstacle_ahead(self, now):
        with self.lock:
            return now - self.obstacle_t < 1.0


class Vision(threading.Thread):
    def __init__(self, detector, dfilter):
        super().__init__(daemon=True)
        self.detector = detector
        self.dfilter = dfilter
        self.running = True
        self.frame_sink = None      # dashboard.new_frame, set when the web page is on

    def run(self):
        from picamera2 import Picamera2
        cam = Picamera2()
        soft_flip = False
        cfg = {"main": {"size": CAM_SIZE, "format": "RGB888"}}
        if CAMERA_UPSIDE_DOWN:
            try:
                from libcamera import Transform     # flip in the camera itself, costs nothing
                cfg["transform"] = Transform(hflip=1, vflip=1)
            except ImportError:
                soft_flip = True                    # fallback: flip every frame with OpenCV
        cam.configure(cam.create_preview_configuration(**cfg))
        cam.start()
        log("camera started" + (" (upside down -> turned 180)" if CAMERA_UPSIDE_DOWN else ""))
        try:
            while self.running:
                frame = cam.capture_array()
                if soft_flip:
                    frame = cv2.rotate(frame, cv2.ROTATE_180)
                try:
                    dets = self.detector.detect(frame)
                except Exception as e:  # never let the model kill the robot
                    log(f"detector error: {e}")
                    dets = []
                self.dfilter.push(dets, time.monotonic())
                # the same frame is also used as a line sensor
                small = self.detector.last_small if self.detector.last_small is not None else frame
                prev = self.dfilter.cam_line
                res = line_camera.find_line(small, prev[1] if prev and prev[3] else None)
                self.dfilter.cam_line = (time.monotonic(), res["near"], res["far"], res["found"], res["points"])
                self.dfilter.cam_mask = res["mask"]
                if self.frame_sink is not None:
                    try:
                        small = self.detector.last_small if self.detector.last_small is not None else frame
                        self.frame_sink(small, self.detector.last_signs, self.detector.last_light, frame)
                    except Exception as e:
                        log(f"dashboard frame error: {e}")
        finally:
            cam.stop()


class NoVision:
    def pop_events(self): return []
    def current_light(self, now): return None
    def obstacle_ahead(self, now): return False
    def roundabout_number(self): return None
    def votes(self): return {}
    cam_line = None
    cam_mask = None


# =============================================================================
# ROBOT / STATE MACHINE
# =============================================================================
class Robot:
    def __init__(self, vision_filter):
        self.drive = Drive()
        self.line = LineSensors()
        self.sonar = DistanceSensor(echo=PIN_ECHO, trigger=PIN_TRIG,
                                    max_distance=2.0, queue_len=3)
        self.pid = PID(KP, KI, KD)
        self.vf = vision_filter

        self.state = "WAIT_LIGHT" if WAIT_FOR_GREEN else "FOLLOW"   # FOLLOW | WAIT_LIGHT | DONE
        self.speed = 0.0
        self.last_error = 0.0
        self.last_seen_t = time.monotonic()
        self.junction_streak = defaultdict(int)
        self.last_junction_t = 0.0
        self.line_lost = False
        # for the dashboard
        self.paused = False
        self.last_sensors = (False, False, False)
        self.last_error_now = 0.0
        self.ir_error = None
        self.cam_error = None
        self.look = 0.0
        self.curve_ahead = 0.0
        self.ir_seen_t = time.monotonic()
        self.last_dist = None
        self.loop_hz = 0.0
        self.rb_ignore_until = 0.0

        self.pending_turn = None      # "left" / "right"
        self.pending_reason = None    # sign | roundabout
        self.pending_t = 0.0

        self.roundabout = None        # {"exit": N, "count": k, "inside": bool}
        self.speed_mode = "normal"    # normal | fast (lightning) | slow (fuel)
        self.last_light_msg = None
        self.sonar_ignore_until = 0.0
        self.green_until = 0.0        # after green, don't re-stop for a moment

    # ---------------------------------------------------------------- helpers
    def read_line(self):
        return self.line.read()

    def arm_turn(self, side, reason, timeout=PENDING_TURN_TIMEOUT):
        self.pending_turn, self.pending_reason = side, reason
        self.pending_t = time.monotonic() + timeout
        log(f"armed turn {side} ({reason})")

    def target_speed(self, now):
        s = {"fast": MAX_SPEED, "slow": SLOW_SPEED}.get(self.speed_mode, BASE_SPEED)
        if self.vf.obstacle_ahead(now):
            s = min(s, SLOW_SPEED)
        if self.pending_turn:
            s = min(s, APPROACH_SPEED)
        if self.roundabout and self.roundabout["inside"]:
            s = min(s, ROUNDABOUT_SPEED)
        return s

    # -------------------------------------------------------------- maneuvers
    def turn(self, side, min_time=TURN_MIN_TIME):
        """Spin towards `side` until the middle sensor leaves the current
        line and lands on the new one."""
        log(f"turning {side}")
        self.drive.set(APPROACH_SPEED, APPROACH_SPEED)
        time.sleep(TURN_APPROACH_TIME)
        self.drive.spin(side, TURN_SPEED)
        t0 = time.monotonic()
        left_line = False
        while time.monotonic() - t0 < TURN_TIMEOUT:
            _, m, _ = self.read_line()
            dt = time.monotonic() - t0
            if not left_line:
                if not m and dt > min_time:
                    left_line = True
            elif m:
                break
            time.sleep(0.003)
        else:
            log("turn timeout")
        self.drive.stop()
        self.pid.reset()
        self.last_error = 0.0
        self.last_junction_t = time.monotonic()
        self.last_seen_t = time.monotonic()

    def avoid_obstacle(self):
        log("obstacle! avoiding")
        side = AVOID_SIDE
        self.drive.brake()
        self.drive.set(-AVOID_BACK_SPEED, -AVOID_BACK_SPEED)   # back up enough to come back to the line
        time.sleep(AVOID_BACK_TIME)
        self.drive.stop()
        time.sleep(0.1)
        self.drive.spin(side, TURN_SPEED)      # point away from the line
        time.sleep(AVOID_SPIN_TIME)
        # arc back towards the line around the obstacle
        if side == "left":
            self.drive.set(AVOID_ARC_OUTER, AVOID_ARC_INNER)   # curves right
        else:
            self.drive.set(AVOID_ARC_INNER, AVOID_ARC_OUTER)   # curves left
        t0 = time.monotonic()
        found = False
        while time.monotonic() - t0 < AVOID_TIMEOUT:
            if time.monotonic() - t0 > AVOID_IGNORE_LINE and any(self.read_line()):
                found = True
                break
            time.sleep(0.003)
        if not found:
            log("avoidance: line not found yet, continuing")
            self.drive.stop()
            self.sonar_ignore_until = time.monotonic() + SONAR_IGNORE_AFTER_AVOID
            self.last_seen_t = time.monotonic() - LINE_LOST_TIMEOUT   # -> "line lost" mode right away
            self.last_error = -1 if AVOID_SIDE == "right" else 1      # the line is back on that side
            return False
        # align with the line (it runs back towards `side` from here)
        time.sleep(0.08)
        self.drive.spin(side, TURN_SPEED)
        t0 = time.monotonic()
        while time.monotonic() - t0 < 1.5:
            if self.read_line()[1]:
                break
            time.sleep(0.003)
        self.drive.stop()
        self.pid.reset()
        self.sonar_ignore_until = time.monotonic() + SONAR_IGNORE_AFTER_AVOID
        self.last_seen_t = time.monotonic()
        log("back on line")
        return True

    def search_line(self):
        side = "left" if self.last_error < 0 else "right"
        log(f"line lost, searching {side}")
        self.drive.spin(side, TURN_SPEED * 0.8)
        t0 = time.monotonic()
        while time.monotonic() - t0 < SEARCH_TIME:
            if any(self.read_line()):
                self.drive.stop()
                self.pid.reset()
                self.last_seen_t = time.monotonic()
                return True
            time.sleep(0.003)
        self.drive.stop()
        return False

    def finish(self, why):
        log(f"STOP: {why}")
        self.drive.brake()
        self.state = "DONE"

    # ----------------------------------------------------------------- events
    def handle_event(self, label, now):
        log(f"sign: {label}")
        if label == "turn_left":
            self.arm_turn("left", "sign")
        elif label == "turn_right":
            self.arm_turn("right", "sign")
        elif label.startswith("roundabout_"):
            n = int(label.split("_")[1])
            if self.roundabout or now < self.rb_ignore_until:
                return          # already doing this roundabout (the sign stays in view)
            self.roundabout = {"rounds": n, "count": 0, "inside": False,
                               "exit_at": JUNCTIONS_PER_LAP * n + FIRST_EXIT + 1}
            log(f"roundabout ahead: {n} rounds, entering at the next junction")
            self.arm_turn(ROUNDABOUT_SIDE, "roundabout", timeout=ROUNDABOUT_ENTRY_TIMEOUT)
        elif label == "speed_up":       # lightning
            self.speed_mode = "fast"
            log("speed -> FAST")
        elif label == "slow_down":      # fuel pump
            self.speed_mode = "slow"
            log("speed -> SLOW")

    def handle_junction(self, side, now):
        if now - self.last_junction_t < JUNCTION_DEBOUNCE:
            return
        self.last_junction_t = now
        log(f"junction: {side}")

        rb = self.roundabout
        if rb and rb["inside"]:
            if side in (ROUNDABOUT_SIDE, "both"):
                rb["count"] += 1
                log(f"roundabout junction {rb['count']}/{rb['exit_at']} (the way in was 1)"
                    f" - rounds done {min((rb['count'] - 1) // JUNCTIONS_PER_LAP, rb['rounds'])}/{rb['rounds']}")
                if rb["count"] >= rb["exit_at"]:
                    log("roundabout done -> exit")
                    self.turn(ROUNDABOUT_SIDE)
                    self.roundabout = None
                    self.pending_turn = self.pending_reason = None
                    self.rb_ignore_until = time.monotonic() + ROUNDABOUT_IGNORE_AFTER
            return

        if self.pending_turn:      # a turn sign is used at the very next junction, whatever kind
            side_to_turn, reason = self.pending_turn, self.pending_reason
            self.pending_turn = self.pending_reason = None
            self.turn(side_to_turn)
            if reason == "roundabout":
                self.roundabout["inside"] = True
                self.roundabout["count"] = 1        # the way in is junction 1
                log(f"inside the roundabout - junction 1/{self.roundabout['exit_at']}")

    # --------------------------------------------------------------- main loop
    def step(self, now):
        if self.paused:             # STOP button on the dashboard
            self.drive.stop()
            self.speed = 0.0
            return

        # 1. vision events
        for label in self.vf.pop_events():
            self.handle_event(label, now)
            if self.state == "DONE":
                return

        # the roundabout number can still change while we drive closer (better view)
        if self.roundabout and not self.roundabout["inside"]:
            num = self.vf.roundabout_number()
            if num and int(num) != self.roundabout["rounds"]:
                log(f"roundabout number corrected: {self.roundabout['rounds']} -> {num}")
                self.roundabout["rounds"] = int(num)
                self.roundabout["exit_at"] = JUNCTIONS_PER_LAP * int(num) + FIRST_EXIT + 1

        if self.pending_turn and now > self.pending_t:
            log("pending turn expired")
            self.pending_turn = self.pending_reason = None
            if self.roundabout and not self.roundabout["inside"]:
                self.roundabout = None

        # 2. traffic light
        light = self.vf.current_light(now)
        if self.state == "WAIT_LIGHT":
            self.drive.stop()
            self.speed = 0.0
            if light != self.last_light_msg and light in ("red", "yellow"):
                # yellow: still stopped, but ready to go the moment it turns green
                log("light RED -> wait" if light == "red" else "light YELLOW -> prepare")
                self.last_light_msg = light
                self.pid.reset()
            if light == "green":
                log("light GREEN -> go")
                self.state = "FOLLOW"
                self.last_light_msg = None
                self.green_until = now + 3.0
                self.pid.reset()
            return
        stop_colours = ("red", "yellow") if YELLOW_STOPS else ("red",)
        if light in stop_colours and now > self.green_until:
            log(f"light {light.upper()} -> stop")
            self.drive.brake()
            self.state = "WAIT_LIGHT"
            return

        # 3. sonar
        dist = self.sonar.distance
        self.last_dist = dist
        if now > self.sonar_ignore_until and dist < OBSTACLE_DIST:
            self.avoid_obstacle()       # even if it fails, we keep going (line-lost mode)
            return

        # 4. line + junctions
        l, m, r = self.read_line()
        self.last_sensors = (l, m, r)
        patterns = {"both": l and m and r,
                    "left": l and m and not r,
                    "right": r and m and not l}
        for key, active in patterns.items():
            self.junction_streak[key] = self.junction_streak[key] + 1 if active else 0
            if self.junction_streak[key] == JUNCTION_CONFIRM:
                self.handle_junction(key, now)
                return

        error, seen = line_error(l, m, r, self.last_error)
        self.ir_error = error if seen else None
        if seen:
            self.ir_seen_t = now
        # camera = what's coming (it looks far ahead)
        self.cam_error = None
        self.look = 0.0
        cam = self.vf.cam_line
        if CAM_LINE and cam and cam[3] and now - cam[0] < CAM_MAX_AGE:
            self.look = max(-1.0, min(1.0, CAM_NEAR_W * cam[1] + CAM_FAR_W * cam[2]))
            self.cam_error = 3.0 * self.look
            if seen:
                error = (1 - CAM_BLEND) * error + CAM_BLEND * self.cam_error
            elif now - self.ir_seen_t > IR_LOST_TRUST:
                error, seen = self.cam_error, True      # IR lost it for a while, the camera knows where it went
        self.last_error_now = error
        if seen:
            if self.line_lost:
                log("line found again")
                self.line_lost = False
                self.pid.reset()
            self.last_seen_t = now
            self.last_error = error
        elif now - self.last_seen_t > LINE_LOST_TIMEOUT:
            # don't stop: continue the way the line was going until we find it again
            if not self.line_lost:
                log("line lost, continuing " + ("straight" if abs(self.last_error) < 0.5 else
                                                "left" if self.last_error < 0 else "right"))
                self.line_lost = True
            if self.last_error <= -0.5:
                self.drive.set(LOST_INNER, LOST_OUTER)
            elif self.last_error >= 0.5:
                self.drive.set(LOST_OUTER, LOST_INNER)
            else:
                self.drive.set(self.speed, self.speed)
            return

        # 5. PID drive
        target = self.target_speed(now)
        # curve coming up (seen by the camera) -> slow down before we get there
        self.curve_ahead = min(1.0, abs(self.look) / max(CURVE_FULL, 1e-3))
        target *= 1.0 - CURVE_SLOWDOWN * self.curve_ahead
        step = ACCEL * LOOP_DT
        self.speed += max(-step, min(step, target - self.speed))
        corr = self.pid.update(error, now) + CAM_FF * self.look   # + a small early push into the curve
        if CORNER_PIVOT and abs(error) >= CORNER_ERROR:
            # only the outer sensor sees the line = sharp corner: outer wheel pushes,
            # inner wheel goes backwards, the car turns on the spot
            if error < 0:
                left, right = CORNER_INNER, CORNER_OUTER
            else:
                left, right = CORNER_OUTER, CORNER_INNER
        else:
            left = max(-0.3, min(1.0, self.speed + corr))
            right = max(-0.3, min(1.0, self.speed - corr))
        self.drive.set(left, right)

    def run(self):
        log("LineNavigator starting" + (" - waiting for GREEN" if self.state == "WAIT_LIGHT" else ""))
        try:
            last = time.monotonic()
            while self.state != "DONE":
                t = time.monotonic()
                self.step(t)
                time.sleep(max(0.0, LOOP_DT - (time.monotonic() - t)))
                dt = time.monotonic() - last
                last = time.monotonic()
                self.loop_hz = 0.95 * self.loop_hz + 0.05 / max(dt, 1e-4)
        except KeyboardInterrupt:
            log("interrupted")
        finally:
            self.drive.stop()
            log("motors off")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-camera", action="store_true",
                    help="line following + sonar only")
    ap.add_argument("--no-web", action="store_true", help="don't start the web dashboard")
    ap.add_argument("--port", type=int, default=8080, help="web dashboard port")
    args = ap.parse_args()
    me = sys.modules[__name__]

    dash = None
    if not args.no_web:
        import web_dashboard
        web_dashboard.capture_terminal()    # everything printed in the terminal also goes to the page

    vision = None
    if args.no_camera:
        vf = NoVision()
        global WAIT_FOR_GREEN
        WAIT_FOR_GREEN = False      # no camera = nobody can see the light
    else:
        vf = DetectionFilter()
        vision = Vision(SignDetector(), vf)
        vision.start()
        time.sleep(2.0)  # camera warm-up

    robot = Robot(vf)
    if not args.no_web:
        dash = web_dashboard.Dashboard(robot, me, args.port)
        dash.load_file()            # tuning saved from the web page last time
        if args.no_camera:
            WAIT_FOR_GREEN = False
        robot.state = "WAIT_LIGHT" if WAIT_FOR_GREEN else "FOLLOW"
        if vision is not None:
            vision.frame_sink = dash.new_frame
        dash.start()
    robot.run()


if __name__ == "__main__":
    main()
