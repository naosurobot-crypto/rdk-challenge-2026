# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import cv2
import numpy as np
import time
import sys
import rclpy

from pathlib import Path
from std_msgs.msg import String

base = Path(__file__).resolve().parent

detector = cv2.FaceDetectorYN.create(
    str(base / "face_models/yunet.onnx"),
    "", (320, 320), 0.9
)

recognizer = cv2.FaceRecognizerSF.create(
    str(base / "face_models/sface.onnx"), ""
)

owners = np.load(
    Path.home() / ".local/share/pochaken/owner_features.npy",
    allow_pickle=False
)

cap = cv2.VideoCapture(sys.argv[1])

if not cap.isOpened():
    sys.exit("CAMERA ERROR")

rclpy.init(args=[])
node = rclpy.create_node("face_identity_node")

pub = node.create_publisher(
    String, "/face_state", 1
)

print("FACE IDENTITY START", flush=True)

try:
    while rclpy.ok():
        ret, frame = cap.read()

        if not ret:
            print("CAMERA ERROR", flush=True)
            pub.publish(String(data="IDLE"))
            break

        h, w = frame.shape[:2]
        scale = min(1.0, 640 / w)

        frame = cv2.resize(
            frame, (int(w*scale), int(h*scale))
        )

        h, w = frame.shape[:2]
        detector.setInputSize((w, h))

        _, faces = detector.detect(frame)

        state = "IDLE"
        score = None

        if faces is not None and len(faces) == 1:
            face = faces[0]

            if min(face[2], face[3]) >= 90:
                aligned = recognizer.alignCrop(
                    frame, face
                )

                feature = recognizer.feature(aligned)

                score = max(
                    recognizer.match(
                        feature,
                        owner.reshape(1, -1),
                        cv2.FaceRecognizerSF_FR_COSINE
                    )
                    for owner in owners
                )

                if score >= 0.45:
                    state = "OWNER"
                elif score < 0.30:
                    state = "UNKNOWN"

        pub.publish(String(data=state))

        if score is None:
            print(state, flush=True)
        else:
            print(
                f"{state} | score={score:.3f}",
                flush=True
            )

        time.sleep(0.5)

except KeyboardInterrupt:
    pass

finally:
    cap.release()

    if rclpy.ok():
        pub.publish(String(data="IDLE"))

    node.destroy_node()
    rclpy.try_shutdown()
