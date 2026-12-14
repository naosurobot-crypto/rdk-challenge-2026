# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import cv2
import numpy as np
import time
import sys
from pathlib import Path

base = Path(__file__).resolve().parent

detector = cv2.FaceDetectorYN.create(
    str(base / "face_models/yunet.onnx"),
    "", (320, 320), 0.9
)

recognizer = cv2.FaceRecognizerSF.create(
    str(base / "face_models/sface.onnx"), ""
)

owner_path = (
    Path.home()
    / ".local/share/pochaken/owner_features.npy"
)

owners = np.load(owner_path, allow_pickle=False)

cap = cv2.VideoCapture(sys.argv[1])

if not cap.isOpened():
    sys.exit("CAMERA ERROR")

print("OWNER RECOGNITION START", flush=True)

try:
    while True:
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

        if faces is None:
            print("NO FACE", flush=True)

        elif len(faces) != 1:
            print("UNCERTAIN: MULTIPLE FACES")

        elif min(faces[0][2], faces[0][3]) < 90:
            print("UNCERTAIN: MOVE CLOSER")

        else:
            aligned = recognizer.alignCrop(
                frame, faces[0]
            )

            feature = recognizer.feature(aligned)

            scores = [
                recognizer.match(
                    feature,
                    owner.reshape(1, -1),
                    cv2.FaceRecognizerSF_FR_COSINE
                )
                for owner in owners
            ]

            score = max(scores)

            if score >= 0.45:
                state = "OWNER"
            elif score < 0.30:
                state = "UNKNOWN"
            else:
                state = "UNCERTAIN"

            print(
                f"{state} | score={score:.3f}",
                flush=True
            )

        time.sleep(0.5)

except KeyboardInterrupt:
    print("TEST FINISHED")

finally:
    cap.release()
