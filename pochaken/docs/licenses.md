# License and third-party notices

The author selected Apache License 2.0 for original POCHAKEN code on 2026-12-14. Copyright (c) 2026 naosurobot-crypto (Mayu). See [LICENSE](../LICENSE). This does not change the terms of third-party components.

| Component | License / publication treatment |
|---|---|
| Original Python glue, MCU sketches, startup configuration | Apache-2.0; SPDX notices included. |
| `src/person_detection_headless.py` and `src/pochaken_yolo.py` | Adaptations of the RDK X5 USB camera sample. Original copyright (c) 2025 D-Robotics Corporation, Apache-2.0 notices retained; modifications identified. See [vendor sample documentation](https://d-robotics.github.io/rdk_doc/en/Basic_Application/pydev_demo_sample/RDK_X5/usb_camera_sample/). Exact installed upstream revision and presence of a separate upstream NOTICE were not independently established; check the original RDK package and retain any applicable additional notices. |
| Vendor SDK/runtime, shared `utils/`, COCO label list | Not redistributed; use the installed RDK sample and vendor terms. |
| YOLOv5s compiled model | Not redistributed; exact compiled model provenance/license not established. [Ultralytics upstream](https://github.com/ultralytics/yolov5) currently offers AGPL-3.0 and enterprise terms; the exact vendor model/version must be checked separately. |
| YuNet | Not redistributed. [Model directory MIT license](https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/LICENSE). |
| SFace | Not redistributed. [Model directory Apache-2.0 license](https://github.com/opencv/opencv_zoo/blob/main/models/face_recognition_sface/LICENSE). |
| Arduino Servo | Separately installed, [LGPL-2.1](https://github.com/arduino-libraries/Servo). No compiled firmware binaries distributed. |
| M5Unified / M5GFX | Separately installed. [M5Unified MIT](https://github.com/m5stack/M5Unified), [M5GFX upstream and component notices](https://github.com/m5stack/M5GFX). |
| `dog_bark.h` | The source declares original synthesized PCM, no external samples. The embedded WAV bytes match the supplied `pochaken_wanwan.wav` exactly; independent creation provenance was not audited. Included as original project audio under the project terms; no third-party recording is intentionally included. |

No third-party SDK, library, model binaries or training data are bundled. Users must obtain and use them under their respective terms. The review does not determine the license of the exact compiled YOLO model, nor establish that no additional upstream notices exist. No claim is made to relicensing historical screenshots or third-party materials. No face embedding, raw face image, video, token, password or private key is included. The logs contain technical outputs, not enrollment data.
