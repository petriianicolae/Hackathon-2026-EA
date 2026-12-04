"""
Web dashboard for testing the car, served by the Pi on the local network.

  live video (with the detected signs drawn on it)
  telemetry: line sensors, motors, PID error, ultrasonic, traffic light, state, log
  all tuning values (PID, speeds, corners, obstacle, roundabout, vision) changed live
  STOP / RUN / GO buttons

Only the Python standard library (+ OpenCV for the jpeg), nothing to install.
Started by line_navigator.py, open  http://<pi-ip>:8080  from a phone or laptop
on the same WiFi. No password - only use it on your own network.
"""

import json
import os
import re
import socket
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS_FILE = os.path.join(HERE, "params.json")
FRAMES_DIR = os.path.join(HERE, "pi_frames")     # "Save frame" / "Record" put the raw camera frames here

# (name, min, max, step, what it does) - grouped for the page.
# min/max None = on/off switch
PARAMS = [
    ("PID", [
        ("KP", 0, 1.5, 0.01, "steering strength - higher = reacts harder to the error"),
        ("KI", 0, 0.2, 0.005, "fixes a constant pull to one side (keep small)"),
        ("KD", 0, 0.3, 0.005, "damping - higher = less zig-zag"),
    ]),
    ("Speed", [
        ("BASE_SPEED", 0, 1, 0.01, "normal speed"),
        ("SLOW_SPEED", 0, 1, 0.01, "after the fuel sign"),
        ("MAX_SPEED", 0, 1, 0.01, "after the lightning sign"),
        ("APPROACH_SPEED", 0, 1, 0.01, "while waiting for a junction to turn"),
        ("ROUNDABOUT_SPEED", 0, 1, 0.01, "inside the roundabout"),
        ("ACCEL", 0.2, 5, 0.1, "how fast the speed changes (duty per second)"),
    ]),
    ("Camera line following", [
        ("CAM_LINE", None, None, None, "use the camera (look-ahead: curves coming, line lost)"),
        ("CURVE_SLOWDOWN", 0, 0.9, 0.05, "curve coming -> slow down by this part before it"),
        ("CURVE_FULL", 0.1, 1, 0.05, "how bent the line ahead must be for the full slowdown"),
        ("CAM_FF", 0, 0.5, 0.01, "early steering into a coming curve (0 = off)"),
        ("IR_LOST_TRUST", 0, 3, 0.05, "s, IR lost the line -> steer by IR's last side this long before asking the camera"),
        ("CAM_BLEND", 0, 1, 0.05, "mix the camera into the position (keep 0 unless the camera sees the floor near the car)"),
        ("CAM_NEAR_W", 0, 1, 0.05, "look-ahead: weight of the bottom of the picture"),
        ("CAM_FAR_W", 0, 1, 0.05, "look-ahead: weight of the top of the picture (further)"),
        ("CAM_MAX_AGE", 0.1, 1, 0.05, "s, older camera results are ignored"),
        ("C.LINE_ROI_TOP", 0.2, 0.9, 0.01, "look for the line from this height down (part of the frame)"),
        ("C.LINE_DARK_REL", 0.3, 0.95, 0.01, "tape = darker than this part of the floor next to it"),
        ("C.LINE_DARK_MAX", 30, 255, 1, "tape is never brighter than this"),
        ("C.LINE_MAX_W", 0.02, 0.3, 0.005, "wider dark pieces are shadows / objects, not tape"),
        ("C.LINE_MAX_JUMP", 0.03, 0.4, 0.01, "how far the line may move between two bands"),
        ("C.CAM_X_OFFSET", -0.5, 0.5, 0.01, "camera not in the middle of the car: correct it here"),
    ]),
    ("Corners", [
        ("CORNER_PIVOT", None, None, None, "sharp corner = turn on the spot"),
        ("CORNER_ERROR", 1, 3, 0.1, "error from which a corner counts as sharp"),
        ("CORNER_OUTER", 0, 1, 0.01, "outer wheel in a sharp corner"),
        ("CORNER_INNER", -1, 0.5, 0.01, "inner wheel in a sharp corner (negative = backwards)"),
        ("TURN_SPEED", 0, 1, 0.01, "spin speed for turns at junctions"),
    ]),
    ("Line lost", [
        ("LINE_LOST_TIMEOUT", 0, 3, 0.05, "s without line before the search mode"),
        ("LOST_OUTER", 0, 1, 0.01, "outer wheel while searching"),
        ("LOST_INNER", -1, 0.5, 0.01, "inner wheel while searching"),
    ]),
    ("Junctions", [
        ("TURN_APPROACH_TIME", 0, 1, 0.01, "s forward before turning (axle over the junction)"),
        ("TURN_MIN_TIME", 0, 1, 0.01, "s spinning before looking for the new line"),
        ("JUNCTION_DEBOUNCE", 0, 3, 0.05, "s, ignore new junctions right after one"),
        ("PENDING_TURN_TIMEOUT", 5, 120, 1, "s, a turn sign is used at the next junction; forgotten after this"),
    ]),
    ("Obstacle", [
        ("OBSTACLE_DIST", 0.05, 0.6, 0.01, "m, start avoiding at this distance"),
        ("AVOID_BACK_SPEED", 0, 1, 0.01, "speed backing up"),
        ("AVOID_BACK_TIME", 0, 3, 0.05, "s backing up"),
        ("AVOID_SPIN_TIME", 0, 2, 0.05, "s turning away from the line"),
        ("AVOID_ARC_OUTER", 0, 1, 0.01, "outer wheel going around"),
        ("AVOID_ARC_INNER", 0, 1, 0.01, "inner wheel going around"),
    ]),
    ("Roundabout", [
        ("JUNCTIONS_PER_LAP", 1, 6, 1, "branches passed in one full round"),
        ("FIRST_EXIT", 1, 6, 1, "the way out is the Nth branch after the way in (2 rounds = 6 junctions with the way in)"),
        ("ROUNDABOUT_ENTRY_TIMEOUT", 1, 60, 1, "s after the sign to find the way in"),
    ]),
    ("Sign finding (camera)", [
        ("P.BLUE_H_MIN", 70, 120, 1, "blue colour: lowest hue (OpenCV 0-179)"),
        ("P.BLUE_H_MAX", 100, 160, 1, "blue colour: highest hue"),
        ("P.BLUE_S_MIN", 0, 255, 1, "blue colour: min saturation - lower it if the signs look greyish"),
        ("P.BLUE_V_MIN", 0, 255, 1, "blue colour: min brightness - lower it for signs in shadow"),
        ("P.MIN_RADIUS_FRAC", 0.005, 0.06, 0.001, "smallest blue disc looked at (part of frame width)"),
        ("P.MIN_READ_RADIUS", 4, 40, 1, "px in the full frame, smaller signs are not read"),
        ("P.MIN_CONTRAST", 5, 100, 1, "white symbol must be this much brighter than the blue"),
    ]),
    ("Vision", [
        ("MIN_CONF", 0.3, 1, 0.01, "how sure the net must be about a sign"),
        ("DEFAULT_MIN_AREA", 0.0005, 0.05, 0.0005, "how big (close) a sign must be"),
        ("CONFIRM_FRAMES", 1, 10, 1, "votes (frames) a sign needs inside the vote window"),
        ("VOTE_WINDOW", 0.3, 5, 0.1, "s, the vote window - missed frames in between don't matter"),
        ("FORGET_TIME", 0.5, 10, 0.5, "s out of view before the same sign can fire again"),
        ("LIGHT_CONFIRM_FRAMES", 1, 15, 1, "votes a light colour needs inside the vote window"),
        ("YELLOW_STOPS", None, None, None, "yellow also stops the car"),
        ("WAIT_FOR_GREEN", None, None, None, "wait for green at the start"),
    ]),
    ("Motors", [
        ("INVERT_LEFT", None, None, None, "left wheel turns the other way"),
        ("INVERT_RIGHT", None, None, None, "right wheel turns the other way"),
    ]),
]
PARAM_NAMES = [p[0] for _, group in PARAMS for p in group]
LOG_LINES = deque(maxlen=300)   # line_navigator.log() writes here too
_log_id = [0]


def add_log(line):
    _log_id[0] += 1
    LOG_LINES.append((_log_id[0], line))


_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def capture_terminal():
    """Everything written to the terminal (our prints, Python errors, camera messages)
    still shows in the terminal AND goes to the log on the page."""
    sys.stdout.flush()
    sys.stderr.flush()
    term = os.dup(1)                    # the real terminal
    r, w = os.pipe()
    os.dup2(w, 1)
    os.dup2(w, 2)
    os.close(w)
    for f in (sys.stdout, sys.stderr):
        try:
            f.reconfigure(line_buffering=True)
        except (AttributeError, ValueError):
            pass

    def pump():
        buf = b""
        while True:
            try:
                chunk = os.read(r, 4096)
            except OSError:
                return
            if not chunk:
                return
            try:
                os.write(term, chunk)   # terminal closed (ssh dropped) -> page still works
            except OSError:
                pass
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = _ANSI.sub("", line.decode(errors="replace")).rstrip("\r")
                if text.strip():
                    add_log(text)

    threading.Thread(target=pump, daemon=True).start()


class Dashboard:
    def __init__(self, robot, mod, port=8080):
        self.robot, self.mod, self.port = robot, mod, port
        try:
            import preprocessing            # the sign_model module, for the camera settings
        except ImportError:
            preprocessing = None
        try:
            import line_camera
        except ImportError:
            line_camera = None
        self.P = preprocessing
        self.C = line_camera
        self.defaults = {n: getattr(self._mod(n), self._attr(n)) for n in PARAM_NAMES
                         if self._mod(n) is not None and hasattr(self._mod(n), self._attr(n))}
        self.view = "normal"            # or "mask" = what the blue filter sees
        self.snap = False
        self.recording = False
        self.saved = 0
        self.last_save = 0.0
        self.cam_fps = 0.0
        self.last_frame_t = time.monotonic()
        self.jpeg = None
        self.frame_id = 0
        self.cond = threading.Condition()
        self.last_encode = 0.0
        self.sees = []

    # ---------- params ----------
    def _mod(self, name):
        return {"P.": self.P, "C.": self.C}.get(name[:2], self.mod)

    @staticmethod
    def _attr(name):
        return name[2:] if name[:2] in ("P.", "C.") else name

    def get_params(self):
        return {n: getattr(self._mod(n), self._attr(n)) for n in self.defaults}

    def set_param(self, name, value):
        if name not in self.defaults:
            return False
        old = self.defaults[name]
        if isinstance(old, bool):
            value = bool(value)
        elif isinstance(old, int):
            value = int(round(float(value)))
        else:
            value = float(value)
        setattr(self._mod(name), self._attr(name), value)
        # a few values are copied into objects when the program starts -> update those too
        r = self.robot
        if name == "KP":
            r.pid.kp = value
        elif name == "KI":
            r.pid.ki = value
        elif name == "KD":
            r.pid.kd = value
        elif name == "INVERT_LEFT":
            r.drive.left.invert = value
        elif name == "INVERT_RIGHT":
            r.drive.right.invert = value
        return True

    def load_file(self):
        if os.path.exists(PARAMS_FILE):
            try:
                for k, v in json.load(open(PARAMS_FILE)).items():
                    self.set_param(k, v)
                self.mod.log(f"tuning loaded from {os.path.basename(PARAMS_FILE)}")
            except (ValueError, OSError) as e:
                self.mod.log(f"params.json not read: {e}")

    def save_file(self):
        with open(PARAMS_FILE, "w") as f:
            json.dump(self.get_params(), f, indent=2)

    # ---------- video ----------
    def new_frame(self, frame, signs, light, full=None):
        """Called by the camera thread. Circles everything the camera found, writes what it
        sees + the main telemetry on the picture, keeps it as jpeg (~12 fps).
        full = the raw full-resolution frame, saved by "Save frame" / "Record"."""
        self.sees = describe(signs, light, self.mod.MIN_CONF)
        now = time.monotonic()
        self.cam_fps = 0.9 * self.cam_fps + 0.1 / max(now - self.last_frame_t, 1e-3)
        self.last_frame_t = now
        if self.snap or (self.recording and now - self.last_save > 0.5):
            self.save_raw(full if full is not None else frame)
            self.snap = False
            self.last_save = now
        if now - self.last_encode < 0.08:
            return
        self.last_encode = now
        if self.view == "mask" and self.P is not None:
            img = cv2.cvtColor(self.P.blue_mask(frame), cv2.COLOR_GRAY2BGR)
        elif self.view == "line" and self.robot.vf.cam_mask is not None:
            img = frame.copy() // 3
            img[self.robot.vf.cam_mask > 0] = (0, 0, 255)
        else:
            img = frame.copy()
        # the line the camera follows: points from near to far
        cam = self.robot.vf.cam_line
        if cam is not None and self.C is not None:
            hh, ww = img.shape[:2]
            cv2.line(img, (0, int(hh * self.C.LINE_ROI_TOP)), (ww, int(hh * self.C.LINE_ROI_TOP)), (255, 255, 0), 1)
            pts = [(int(x), int(y)) for x, y in cam[4]]
            if cam[3]:
                for a, b in zip(pts, pts[1:]):
                    cv2.line(img, a, b, (255, 255, 0), 3)
                for p in pts:
                    cv2.circle(img, p, 6, (255, 255, 0), -1)
                text(img, f"LINE AHEAD near {cam[1]:+.2f} far {cam[2]:+.2f}  curve {self.robot.curve_ahead * 100:.0f}%",
                     (8, hh - 40), (255, 255, 0), 0.55)
            else:
                text(img, "LINE: camera doesn't see it", (8, hh - 40), (0, 140, 255), 0.55)
        for ellipse, name, prob in signs:
            col, label = sign_style(name, prob, self.mod.MIN_CONF)
            cv2.ellipse(img, ellipse, col, 3)
            (cx, cy), (ew, eh), _ = ellipse
            text(img, label, (int(cx - max(ew, eh) / 2), int(cy - max(ew, eh) / 2) - 8), col)
        if light:
            color, (x, y, w, h) = light
            c = LIGHT_BGR[color]
            cv2.rectangle(img, (x, y), (x + w, y + h), c, 4)
            text(img, f"TRAFFIC LIGHT {color}", (x + 6, y + h - 14), c, 0.8)
        # what it sees, top left
        for i, line in enumerate(["SEES: " + (self.sees[0] if self.sees else "nothing")] + self.sees[1:]):
            text(img, line, (8, 24 + i * 24), (255, 255, 255), 0.6)
        # telemetry, bottom
        r = self.robot
        try:
            live = r.line.read()          # live, also when the car is stopped
        except Exception:
            live = r.last_sensors
        sens = " ".join(k if v else "." for k, v in zip("LMR", live))
        dist = "-" if r.last_dist is None else f"{r.last_dist * 100:.0f}cm"
        state = "PAUSED" if r.paused else r.state
        tele = (f"{state}  line [{sens}]  err {r.last_error_now:+.0f}  "
                f"motors {r.drive.cmd[0]:+.2f} {r.drive.cmd[1]:+.2f}  sonar {dist}  {r.speed_mode}")
        text(img, tele, (8, img.shape[0] - 12), (255, 255, 255), 0.55)
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 70])
        if ok:
            with self.cond:
                self.jpeg = buf.tobytes()
                self.frame_id += 1
                self.cond.notify_all()

    def save_raw(self, frame):
        os.makedirs(FRAMES_DIR, exist_ok=True)
        name = time.strftime("pi_%Y%m%d_%H%M%S_") + f"{int(time.time() * 10) % 10}.jpg"
        cv2.imwrite(os.path.join(FRAMES_DIR, name), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
        self.saved += 1

    # ---------- telemetry ----------
    def telemetry(self, since_log):
        r = self.robot
        # read the sensors directly, so they show live even when the car is stopped
        try:
            sensors = r.line.read()
        except Exception:
            sensors = r.last_sensors
        try:
            dist = r.sonar.distance
        except Exception:
            dist = r.last_dist
        t = {
            "state": "PAUSED" if r.paused else r.state,
            "sensors": [bool(x) for x in sensors],
            "error": round(r.last_error_now, 2),
            "ir_error": r.ir_error,
            "cam_error": None if r.cam_error is None else round(r.cam_error, 2),
            "curve_ahead": round(r.curve_ahead, 2),
            "votes": r.vf.votes(),
            "line_lost": r.line_lost,
            "speed": round(r.speed, 3),
            "motors": [round(x, 3) for x in r.drive.cmd],
            "distance_cm": None if dist is None else round(dist * 100, 1),
            "light": r.vf.current_light(time.monotonic()),
            "speed_mode": r.speed_mode,
            "pending_turn": r.pending_turn,
            "roundabout": r.roundabout,
            "sees": self.sees,
            "loop_hz": round(r.loop_hz, 1),
            "camera": self.jpeg is not None,
            "cam_fps": round(self.cam_fps, 1),
            "recording": self.recording,
            "saved": self.saved,
            "view": self.view,
            "log": [(i, l) for i, l in LOG_LINES if i > since_log],
        }
        return t

    # ---------- buttons ----------
    def control(self, action):
        r = self.robot
        if action == "stop":
            r.paused = True
            r.drive.stop()
            self.mod.log("web: STOP")
        elif action == "run":
            r.paused = False
            r.pid.reset()
            self.mod.log("web: RUN")
        elif action == "go":                 # skip waiting for the green light
            r.paused = False
            r.state = "FOLLOW"
            r.green_until = time.monotonic() + 3.0
            r.pid.reset()
            self.mod.log("web: GO (light skipped)")
        elif action == "snap":
            self.snap = True
        elif action == "rec":
            self.recording = not self.recording
            self.mod.log(f"web: recording frames {'ON' if self.recording else 'OFF'} -> {FRAMES_DIR}")
        elif action in ("view_normal", "view_mask", "view_line"):
            self.view = action[5:]
        elif action == "save":
            self.save_file()
            self.mod.log("web: tuning saved to params.json")
        elif action == "defaults":
            for k, v in self.defaults.items():
                self.set_param(k, v)
            self.mod.log("web: tuning back to the values in the code")
        else:
            return False
        return True

    # ---------- server ----------
    def start(self):
        dash = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):        # no spam in the terminal
                pass

            def _send(self, code, body, ctype="application/json"):
                if isinstance(body, (dict, list)):
                    body = json.dumps(body).encode()
                elif isinstance(body, str):
                    body = body.encode()
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/":
                    self._send(200, PAGE, "text/html; charset=utf-8")
                elif self.path.startswith("/api/telemetry"):
                    since = int(self.path.split("since=")[1]) if "since=" in self.path else 0
                    self._send(200, dash.telemetry(since))
                elif self.path == "/api/params":
                    spec = [{"group": g, "items": [dict(name=n, min=a, max=b, step=s, help=h)
                                                   for n, a, b, s, h in items if n in dash.defaults]}
                            for g, items in PARAMS]
                    self._send(200, {"spec": spec, "values": dash.get_params(), "defaults": dash.defaults})
                elif self.path == "/stream":
                    self.stream()
                else:
                    self._send(404, {"error": "not found"})

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                try:
                    data = json.loads(self.rfile.read(n) or b"{}")
                except ValueError:
                    return self._send(400, {"error": "bad json"})
                if self.path == "/api/params":
                    ok = all(dash.set_param(k, v) for k, v in data.items())
                    for k, v in data.items():
                        if k in dash.defaults:
                            dash.mod.log(f"web: {k} = {getattr(dash._mod(k), dash._attr(k))}")
                    self._send(200 if ok else 400, {"ok": ok, "values": dash.get_params()})
                elif self.path == "/api/control":
                    self._send(200, {"ok": dash.control(data.get("action"))})
                else:
                    self._send(404, {"error": "not found"})

            def stream(self):
                # MJPEG: the browser shows it as a normal <img>
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                last = -1
                try:
                    while True:
                        with dash.cond:
                            dash.cond.wait_for(lambda: dash.frame_id != last, timeout=2.0)
                            if dash.frame_id == last:
                                continue
                            last, jpg = dash.frame_id, dash.jpeg
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\n"
                                         + f"Content-Length: {len(jpg)}\r\n\r\n".encode() + jpg + b"\r\n")
                except (BrokenPipeError, ConnectionResetError):
                    pass

        srv = ThreadingHTTPServer(("0.0.0.0", self.port), Handler)
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.mod.log(f"dashboard: http://{local_ip()}:{self.port}  (or http://{socket.gethostname()}.local:{self.port})")


LIGHT_BGR = {"RED": (0, 0, 255), "YELLOW": (0, 220, 255), "GREEN": (0, 200, 0)}


def sign_style(name, prob, min_conf):
    """Colour + label for one blue disc on the picture."""
    if prob == 0.0:                                        # found a blue disc, couldn't read it
        return (0, 200, 255), f"blue disc: {name}"
    if name == "ROUNDABOUT_?":
        return (0, 140, 255), f"ROUNDABOUT, number? {prob:.2f}"
    if name == "NONE" or prob < min_conf:
        return (0, 0, 255), f"{name} {prob:.2f} (not sure)"
    return (0, 220, 0), f"{name} {prob:.2f}"


def describe(signs, light, min_conf):
    """What the camera sees, as short text lines (for the page and the picture)."""
    out = []
    for _, name, prob in signs:
        _, label = sign_style(name, prob, min_conf)
        out.append(label)
    if light:
        out.append(f"traffic light {light[0]}")
    return out


def text(img, s, org, col, scale=0.6):
    """Text with a dark box behind it, readable on any background."""
    (tw, th), base = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
    x, y = max(0, org[0]), max(th + 4, org[1])
    cv2.rectangle(img, (x - 3, y - th - 5), (x + tw + 3, y + base + 2), (0, 0, 0), -1)
    cv2.putText(img, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, col, 2, cv2.LINE_AA)


def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.168.1.1", 9))      # nothing is sent, it just picks the WiFi interface
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "<pi-ip>"


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LineNavigator</title>
<style>
:root{--bg:#111418;--card:#1b2027;--line:#2a313a;--txt:#e6e9ee;--dim:#8b95a3;--ok:#3ecf6e;--bad:#ff5c5c;--warn:#ffc34d;--acc:#4da3ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.4 system-ui,sans-serif}
header{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);flex-wrap:wrap}
header h1{font-size:16px;margin:0 8px 0 0}
button{border:0;border-radius:8px;padding:9px 16px;font-weight:600;font-size:14px;cursor:pointer;color:#fff}
.stop{background:var(--bad)}.run{background:var(--ok);color:#06210f}.go{background:var(--acc)}.sec{background:#2c3440}
#state{margin-left:auto;font-weight:700;padding:6px 10px;border-radius:6px;background:#2c3440}
main{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:12px;padding:12px}
@media(max-width:900px){main{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
.card h2{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--dim);margin:0 0 10px}
#video{width:100%;border-radius:6px;background:#000;aspect-ratio:4/3;object-fit:contain;display:block}
#novideo{color:var(--dim);padding:40px;text-align:center}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px}
.kv{background:#151a20;border-radius:6px;padding:8px}.kv b{display:block;color:var(--dim);font-size:11px;font-weight:500}
.kv span{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums}
.sensors{display:flex;gap:8px}.sensor{flex:1;text-align:center;padding:14px 0;border-radius:6px;background:#2c3440;font-weight:700}
.sensor.on{background:#e6e9ee;color:#111}
.bar{height:16px;background:#151a20;border-radius:4px;position:relative;overflow:hidden}
.bar i{position:absolute;top:0;bottom:0;background:var(--acc)}.bar:after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--dim)}
.mrow{display:grid;grid-template-columns:50px 1fr 50px;gap:8px;align-items:center;margin:6px 0}
canvas{width:100%;height:120px;background:#151a20;border-radius:6px}
#log{height:260px;overflow:auto;font:12px/1.5 ui-monospace,monospace;background:#151a20;border-radius:6px;padding:6px 8px;white-space:pre-wrap}
details{border-top:1px solid var(--line);padding:6px 0}summary{cursor:pointer;font-weight:600;padding:4px 0}
.p{display:grid;grid-template-columns:150px 1fr 70px;gap:8px;align-items:center;margin:6px 0}
.p label{font:12px ui-monospace,monospace}.p small{grid-column:1/-1;color:var(--dim);margin-top:-4px}
.p input[type=number]{width:70px;background:#151a20;color:var(--txt);border:1px solid var(--line);border-radius:4px;padding:3px}
.p.changed label{color:var(--warn)}input[type=range]{width:100%}
.sees{margin-top:8px;font-size:15px;line-height:1.9}.sees span{display:inline-block;background:#151a20;border:1px solid var(--line);border-radius:6px;padding:0 8px;margin:0 6px 4px 0}
.light{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:middle;background:#444}
</style></head><body>
<header><h1>LineNavigator</h1>
<button class="stop" onclick="ctl('stop')">STOP</button>
<button class="run" onclick="ctl('run')">RUN</button>
<button class="go" onclick="ctl('go')" title="skip waiting for the green light">GO</button>
<span id="state">...</span></header>
<main>
<div>
  <div class="card"><h2>Camera <span id="fps" style="float:right;text-transform:none"></span></h2>
    <div style="display:flex;gap:6px;margin-bottom:8px;flex-wrap:wrap">
      <button class="sec" id="vN" onclick="ctl('view_normal')">Normal</button>
      <button class="sec" id="vM" onclick="ctl('view_mask')">Blue mask</button>
      <button class="sec" id="vL" onclick="ctl('view_line')">Line mask</button>
      <span style="flex:1"></span>
      <button class="sec" onclick="ctl('snap')">Save frame</button>
      <button class="sec" id="rec" onclick="ctl('rec')">Record</button></div>
    <img id="video" src="/stream" alt="">
    <div id="novideo" hidden>no camera (started with --no-camera)</div>
    <div id="sees" class="sees">-</div></div>
  <div class="card" style="margin-top:12px"><h2>Error &amp; motors (last 20 s)</h2><canvas id="chart"></canvas>
    <div style="color:var(--dim);font-size:12px;margin-top:4px"><span style="color:#ffc34d">&#9632;</span> error
    <span style="color:#4da3ff">&#9632;</span> left motor <span style="color:#3ecf6e">&#9632;</span> right motor</div></div>
  <div class="card" style="margin-top:12px"><h2>Terminal (everything the program prints)</h2><div id="log"></div></div>
</div>
<div>
  <div class="card"><h2>Line sensors</h2>
    <div class="sensors"><div class="sensor" id="sL">L</div><div class="sensor" id="sM">M</div><div class="sensor" id="sR">R</div></div>
    <h2 style="margin-top:12px">Motors</h2>
    <div class="mrow"><span>left</span><div class="bar"><i id="mL"></i></div><span id="mLv">0</span></div>
    <div class="mrow"><span>right</span><div class="bar"><i id="mR"></i></div><span id="mRv">0</span></div></div>
  <div class="card" style="margin-top:12px"><h2>Telemetry</h2><div class="grid">
    <div class="kv"><b>error (used)</b><span id="err">-</span></div>
    <div class="kv"><b>IR / camera error</b><span id="errs" style="font-size:15px">-</span></div>
    <div class="kv"><b>curve ahead</b><span id="curve">-</span></div>
    <div class="kv"><b>ultrasonic</b><span id="dist">-</span></div>
    <div class="kv"><b>light</b><span id="light">-</span></div>
    <div class="kv"><b>speed / mode</b><span id="spd">-</span></div>
    <div class="kv"><b>pending turn</b><span id="pend">-</span></div>
    <div class="kv"><b>roundabout</b><span id="rb">-</span></div>
    <div class="kv"><b>control loop</b><span id="hz">-</span></div></div></div>
  <div class="card" style="margin-top:12px"><h2>Tuning (applied live)</h2><div id="params"></div>
    <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap">
      <button class="sec" onclick="ctl('save')">Save (stays after restart)</button>
      <button class="sec" onclick="if(confirm('Back to the values in the code?'))ctl('defaults').then(loadParams)">Defaults</button></div></div>
</div></main>
<script>
const $=id=>document.getElementById(id);let since=0,hist=[],defaults={};
async function ctl(a){return fetch('/api/control',{method:'POST',body:JSON.stringify({action:a})})}
function fmt(v){return typeof v==='number'?(Math.abs(v)<10?v.toFixed(3).replace(/0+$/,'').replace(/\.$/,''):v):v}
async function loadParams(){
  const r=await (await fetch('/api/params')).json();defaults=r.defaults;const box=$('params');box.innerHTML='';
  r.spec.forEach((g,gi)=>{const d=document.createElement('details');if(gi<3)d.open=true;
    d.innerHTML='<summary>'+g.group+'</summary>';
    g.items.forEach(p=>{const v=r.values[p.name],row=document.createElement('div');row.className='p';row.id='p_'+p.name;
      if(p.min===null){row.innerHTML=`<label>${p.name}</label><input type=checkbox ${v?'checked':''}><span></span><small>${p.help}</small>`;
        row.querySelector('input').onchange=e=>send(p.name,e.target.checked);}
      else{row.innerHTML=`<label>${p.name}</label><input type=range min=${p.min} max=${p.max} step=${p.step} value=${v}><input type=number min=${p.min} max=${p.max} step=${p.step} value=${v}><small>${p.help}</small>`;
        const [rg,nb]=row.querySelectorAll('input');rg.oninput=()=>{nb.value=rg.value};rg.onchange=()=>send(p.name,+rg.value);
        nb.onchange=()=>{rg.value=nb.value;send(p.name,+nb.value)};}
      mark(row,p.name,v);d.appendChild(row)});box.appendChild(d)})}
function mark(row,n,v){row.classList.toggle('changed',defaults[n]!==v)}
async function send(n,v){const r=await (await fetch('/api/params',{method:'POST',body:JSON.stringify({[n]:v})})).json();mark($('p_'+n),n,r.values[n])}
function bar(el,v){const w=Math.min(1,Math.abs(v))*50;el.style.width=w+'%';el.style.left=(v>=0?50:50-w)+'%';el.style.background=v>=0?'#4da3ff':'#ff8a4d'}
function chart(){const c=$('chart'),x=c.getContext('2d'),W=c.width=c.clientWidth*devicePixelRatio,H=c.height=c.clientHeight*devicePixelRatio;
  x.clearRect(0,0,W,H);x.strokeStyle='#2a313a';x.beginPath();x.moveTo(0,H/2);x.lineTo(W,H/2);x.stroke();
  [['e','#ffc34d',1/3],['l','#4da3ff',1],['r','#3ecf6e',1]].forEach(([k,col,sc])=>{x.strokeStyle=col;x.lineWidth=2*devicePixelRatio;x.beginPath();
    hist.forEach((h,i)=>{const px=i/(100-1)*W,py=H/2-h[k]*sc*(H/2-4);i?x.lineTo(px,py):x.moveTo(px,py)});x.stroke()})}
async function tick(){
  try{const t=await (await fetch('/api/telemetry?since='+since)).json();
    $('state').textContent=t.state;$('state').style.background=t.state==='FOLLOW'?'#1f6b3a':t.state==='PAUSED'?'#7a2626':'#6b5a1f';
    ['L','M','R'].forEach((k,i)=>$('s'+k).classList.toggle('on',t.sensors[i]));
    bar($('mL'),t.motors[0]);bar($('mR'),t.motors[1]);$('mLv').textContent=t.motors[0].toFixed(2);$('mRv').textContent=t.motors[1].toFixed(2);
    $('err').textContent=t.line_lost?'lost':t.error;
    $('errs').textContent=(t.ir_error===null?'-':t.ir_error)+' / '+(t.cam_error===null?'-':t.cam_error);
    $('curve').textContent=Math.round(t.curve_ahead*100)+' %';$('dist').textContent=t.distance_cm===null?'-':t.distance_cm+' cm';
    const lc={red:'#ff5c5c',yellow:'#ffc34d',green:'#3ecf6e'}[t.light]||'#444';
    $('light').innerHTML=`<i class=light style="background:${lc}"></i>${t.light||'-'}`;
    $('spd').textContent=t.speed.toFixed(2)+' / '+t.speed_mode;$('pend').textContent=t.pending_turn||'-';
    $('rb').textContent=t.roundabout?`${t.roundabout.rounds} rounds, ${t.roundabout.inside?'junction '+t.roundabout.count+'/'+t.roundabout.exit_at:'not in yet'}`:'-';
    $('sees').innerHTML='<b>Camera sees:</b> '+(t.sees.length?t.sees.map(x=>'<span>'+x.replace(/</g,'&lt;')+'</span>').join(''):'nothing')
      +'<br><b>Votes:</b> '+(Object.keys(t.votes).length?Object.entries(t.votes).map(([k,v])=>'<span>'+k+' '+v[0]+(v[1]?' ✓ done':'')+'</span>').join(''):'-');
    $('hz').textContent=t.loop_hz+' Hz';
    $('fps').textContent=t.camera?('camera '+t.cam_fps+' fps · saved '+t.saved):'';
    $('rec').style.background=t.recording?'#ff5c5c':'';$('rec').textContent=t.recording?'Recording...':'Record';
    $('vN').style.outline=t.view==='normal'?'2px solid #4da3ff':'';$('vM').style.outline=t.view==='mask'?'2px solid #4da3ff':'';$('vL').style.outline=t.view==='line'?'2px solid #4da3ff':'';
    if(!t.camera){$('video').hidden=true;$('novideo').hidden=false}
    hist.push({e:t.line_lost?0:t.error,l:t.motors[0],r:t.motors[1]});if(hist.length>100)hist.shift();chart();
    if(t.log.length){const L=$('log'),end=L.scrollTop+L.clientHeight>=L.scrollHeight-5;
      t.log.forEach(([i,l])=>{L.textContent+=l+'\n';since=i});if(end)L.scrollTop=L.scrollHeight}
  }catch(e){$('state').textContent='no connection';$('state').style.background='#7a2626'}
  setTimeout(tick,200)}
loadParams();tick();
</script></body></html>"""
