# Sign model for the line follower

## What's in here

| file | what it does |
|---|---|
| `preprocessing.py` | finds the blue discs, straightens them, keeps **only the white symbol**, edge map (Sobel), cuts out the roundabout digit (28x28). Also reads the monitor colour (traffic light) |
| `labels.json` | label of every photo, by file name |
| `build_dataset.py` | makes the train / val / test split, saves colour crops (`dataset/`), white-only images (`dataset_filtered/`), digits (`dataset_digits/`) |
| `make_synthetic_digits.py` | extra 2 / 3 / 4 digits drawn with computer fonts + "X" junk (already in `dataset_digits/synthetic/`) |
| `train.py` | trains the three nets, tries ReLU / tanh / sigmoid, keeps the best |
| `sign_classifier.py` | the network (numpy only) + `SignReader` that uses all three nets, this is what runs on the Pi |
| `sign_model_weights.npz` | sign net: W1..W3, b1..b3, activation, classes |
| `digit_model_weights.npz` | digit net (digit cut out of the ring) |
| `number_model_weights.npz` | number net (whole roundabout sign, the "old" way) |
| `weights_txt/sign/`, `weights_txt/digit/`, `weights_txt/number/` | the same weights and biases as text + `model.json` |
| `training_report.txt`, `training_curves.png` | results |
| `run_detector.py` | test the whole chain on photos or on the Pi camera |

## How the image is processed

1. HSV threshold on blue, then contours, then ellipse fit (a sign seen from the side is an ellipse). Signs cut off by the edge of the picture are skipped
2. affine warp of the ellipse to a 96x96 circle, which undoes the tilt
3. red channel + Otsu threshold inside the disc: the blue panel goes dark and the white symbol goes bright, so only the white is kept
4. sign net input = 32x32 white mask + 32x32 Sobel edges = **2048 inputs**
5. roundabout: the threshold from step 3 is set by the thick ring, and the thin grey digit falls apart. So the inside of the ring is thresholded again on its own (4x upscaled). Ring pieces touching the border of that area are removed (with a smaller search area tried if the blurry ring creeps in), and the grey digit is centred in 28x28 like MNIST = **784 inputs** for the digit net
6. the number net looks at the whole roundabout sign: mask + edges + grey zoom on the centre = **3072 inputs**. It's blurrier but works when the frame is too soft to cut the digit out
7. both are multiplied (they have to agree). On the car every frame votes for the number, bigger (closer) signs count more, and the exit number keeps being corrected until the car enters the roundabout

## The networks

| net | layers | output |
|---|---|---|
| sign | 2048 -> 128 -> 64 -> 6 | TURN_LEFT, TURN_RIGHT, ROUNDABOUT, LIGHTNING, FUEL, NONE |
| digit | 784 -> 128 -> 64 -> 4 | 2, 3, 4, X (X = not a digit / can't read) |
| number | 3072 -> 128 -> 64 -> 3 | 2, 3, 4 |

The output is softmax and the loss is cross-entropy; training uses Adam + L2 and early stopping on validation. For every net, ReLU, tanh and sigmoid were tried and the best on validation was kept (see `training_report.txt`).
Training images are also made "camera-like" (small, soft focus, noise, jpeg) so far-away Pi frames still work.
If the number isn't sure in a frame, the result is `ROUNDABOUT_?`; that frame still counts as "a roundabout is there", but it doesn't vote for a number.

Forward pass, if you want to rewrite it somewhere else (same for every net, `act` = the activation saved in its `model.json`):
```
h1 = act(x @ W1 + b1)
h2 = act(h1 @ W2 + b2)
p  = softmax(h2 @ W3 + b3)
```

## Adding photos
1. put them in the photos folder
2. add them to `labels.json` (`"name.jpg": "R3"`, or a list if there are several signs, biggest first)
3. `python build_dataset.py --photos <folder>` then `python train.py`

## Traffic light (monitor)
HSV thresholds (red / pale yellow / green) + a big flat-colour rectangle + a black frame around it, searched anywhere in the frame. The thresholds were measured on phone photos, so check them with the Pi camera (`run_detector.py --camera`).

## Commands
```
python build_dataset.py --photos "../antrenare_model_ai_ghidaj-20261204T171040Z-1-001/antrenare_model_ai_ghidaj"
python train.py
python run_detector.py --images "../antrenare_model_ai_ghidaj-20261204T171040Z-1-001/antrenare_model_ai_ghidaj/*"
```
On the Pi: copy `line_navigator.py` and this whole `sign_model/` folder next to each other, then `python3 line_navigator.py`.
Needs `numpy` and `opencv` (`sudo apt install python3-opencv python3-numpy python3-picamera2`).
