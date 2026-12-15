# POCHAKEN | A small AI companion on RDK X5

POCHAKEN is a stationary dog-inspired companion robot with a soft handmade cover, a servo-driven tail, a round expressive display and sound. It began as a quadruped-following proposal; the current prototype prioritizes on-device perception and interaction rather than walking. Developed for the Robotics Dream Keeper Challenge 2026 Winter.

## What it does

- **Person mode:** YOLOv5s on the RDK X5 BPU detects a person, triggering tail wagging, a happy face and a greeting sound. Loss of detection requests idle and tail stop.
- **Owner mode:** OpenCV YuNet/SFace on the CPU compares a single face with locally enrolled owner features. Owner: happy and wag; unknown: angry expression and warning bark; absent, ambiguous or unsuitable face: idle. This is not a validated security system.
- **Standalone startup:** systemd launches owner mode without a development computer. Both perception modes are separate alternatives, not simultaneously running models.

## Hardware

RDK X5 (RDK OS 3.5.0 Desktop, Ubuntu 22.04, ROS 2 Humble), USB camera (Logitech C270n), Arduino UNO R3, hobby servo (signal D10), M5Stack StopWatch, stationary Tamiya quadruped frame, fabric cover and power supply. Exact servo electrical ratings and supply headroom must be checked on the actual hardware.

## Measured performance (2026-12-14)

| Measurement | Result |
|---|---:|
| YOLOv5s 672 x 672 NV12, BPU model-only throughput | 51.375555 FPS |
| Model-only average latency (200 frames, one thread) | 19.451763 ms |
| Person-mode ROS 2 output rate | 5.871 Hz (last reported mean; 651-message window) |
| BPU utilization during person-mode detection | 6–11%, mean 7.2% (35 samples) |

See [benchmark details and caveats](docs/benchmark.md). These are not end-to-end reaction latency or owner recognition accuracy. The ROS 2 rate is a proxy for processed frames because the node publishes once per successfully processed frame. Hardware interaction was observed during development; logs record repeated WAG/STOP and HAPPY/IDLE transitions.

## Quick start

Use a compatible RDK X5 installation with the vendor USB camera example and its shared utilities. This source package is an overlay for the original RDK sample directory, not a standalone ROS 2 colcon package. Install the MCU sketches, prepare the models and local enrollment, then choose one operating mode. See the complete [setup, launch, stop and recovery guide](docs/quick-start.md).

## Documentation

- [Architecture, ROS 2 interfaces and calibration](docs/architecture.md)
- [Installation, firmware, launch and recovery](docs/quick-start.md)
- [Benchmark and evidence](docs/benchmark.md)
- [Safety, limitations and troubleshooting](docs/safety-and-recovery.md)
- [Third-party attribution and license review](docs/licenses.md)
- [Raw measurement logs](logs/)

The `src/` directory contains the RDK Python scripts; `firmware/` contains both microcontroller sketches; `config/` contains the tested startup files and the original environment snapshot. Model binaries and personal face embeddings are intentionally excluded. Never publish enrollment data.

## Demo and showcase

- Stage 2 revision: https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge-Winter/pull/32
- Public demo video: [GitHub Release v1.0.0](https://github.com/naosurobot-crypto/rdk-challenge-2026/releases/tag/v1.0.0). [Download the demo with Japanese narration](https://github.com/naosurobot-crypto/rdk-challenge-2026/releases/download/v1.0.0/POCHAKEN_Stage3_v6_JP.mov) (MOV, 4 min 51 sec, 150 MB).
- Final Stage 3 showcase (submitted for review): https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge-Winter/pull/34

## License

Original POCHAKEN source contributions are licensed under [Apache License 2.0](LICENSE). The two adapted D-Robotics scripts retain their original copyright and license notices; changes are identified in their headers. Vendor SDKs, models, class labels and external libraries are not distributed and retain their own terms. See [third-party notices](docs/licenses.md). No license is granted for third-party materials, personal biometric data or the historical media in the parent repository by this notice.
