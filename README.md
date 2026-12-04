# Line follower car - all the code

```
car/
  line_navigator.py      main program: line following (PID), signs, traffic light, obstacle avoidance
  test_sensors.py        hardware check: line sensors, ultrasonic, motors
  web_dashboard.py       web page served by the Pi: live video, telemetry, live tuning
  line_camera.py         the camera used as a line sensor (exact position + where the line goes)
  simple_line_follower.py  only the line follower, nothing else
  sign_model/
    preprocessing.py     image processing (blue disc -> white symbol -> edges, digit, traffic light)
    sign_classifier.py   the neural networks (numpy) + SignReader
    run_detector.py      test the camera / photos
    *_weights.npz        trained weights and biases (sign, digit, number)
    build_dataset.py, train.py, make_synthetic_digits.py, labels.json   training (on the laptop)
```

## On the Raspberry Pi
```bash
sudo apt install python3-opencv python3-numpy python3-picamera2 python3-gpiozero
cd car
python3 test_sensors.py                       # line sensors + ultrasonic, live
python3 test_sensors.py motors                # wheels (lift the car!)
python3 sign_model/run_detector.py --camera   # what the camera recognises
python3 line_navigator.py --no-camera         # line following only
python3 line_navigator.py                     # full run, starts on GREEN
```

Retraining needs the photos and the dataset folders, which are in `antrenare_masinuta/sign_model` on the laptop.

## Web dashboard
Starts automatically with `line_navigator.py`. The address is printed at start, e.g.
`dashboard: http://192.168.1.50:8080`. Open it from a phone / laptop on the same WiFi.
- STOP = motors off (the program keeps running), RUN = continue, GO = skip waiting for green
- "Line mask" shows the dark pixels the camera takes as tape; the cyan dots are the line it follows
- "Blue mask" shows what the blue filter catches (tune it in "Sign finding (camera)")
- "Save frame" / "Record" store raw camera frames in car/pi_frames (for retraining)
- every slider changes the value live; "Save" writes params.json (loaded at the next start),
  "Defaults" goes back to the values in the code
- `--no-web` to run without it, `--port 9000` for another port
- no password: only use it on your own network
