# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import cv2
import numpy as np
import time
import sys
import os
from pathlib import Path

os.umask(0o077)

base = Path(__file__).resolve().parent

detector = cv2.FaceDetectorYN.create(
    str(base / "face_models/yunet.onnx"),
    "", (320, 320), 0.9
)

recognizer = cv2.FaceRecognizerSF.create(
    str(base / "face_models/sface.onnx"), ""
)

save_dir = Path.home() / ".local/share/pochaken"
save_dir.mkdir(parents=True, exist_ok=True)
save_dir.chmod(0o700)

save_path = save_dir / "owner_features.npy"

if save_path.exists():
    sys.exit("OWNER ALREADY REGISTERED")

cap = cv2.VideoCapture(sys.argv[1])

if not cap.isOpened():
    sys.exit("CAMERA ERROR")

features = []
target = 12
deadline = time.monotonic() + 60
last_saved = 0
last_notice = 0

print("LOOK AT THE CAMERA", flush=True)

try:
    while len(features) < target:
        if time.monotonic() > deadline:
            break

        ret, frame = cap.read()

        if not ret:
            print("CAMERA READ ERROR")
            break

        h, w = frame.shape[:2]
        scale = min(1.0, 640 / w)

        frame = cv2.resize(
            frame, (int(w*scale), int(h*scale))
        )

        h, w = frame.shape[:2]
        detector.setInputSize((w, h))

        _, faces = detector.detect(frame)
        now = time.monotonic()

        if faces is None or len(faces) != 1:
            if now - last_notice > 2:
                print("SHOW ONE FACE", flush=True)
                last_notice = now
            continue

        face = faces[0]

        if min(face[2], face[3]) < 90:
            if now - last_notice > 2:
                print("MOVE CLOSER", flush=True)
                last_notice = now
            continue

        if now - last_saved < 1.0:
            continue

        aligned = recognizer.alignCrop(frame, face)
        feature = recognizer.feature(aligned)

        features.append(feature.flatten().copy())
        last_saved = now

        print(
            f"REGISTERED {len(features)}/{target}",
            flush=True
        )

finally:
    cap.release()

if len(features) == target:
    with save_path.open("xb") as f:
        np.save(f, np.array(features))

    print("OWNER REGISTRATION COMPLETE!")
else:
    print("REGISTRATION INCOMPLETE")
