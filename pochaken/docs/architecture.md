# Architecture and interfaces

## Data flow

```mermaid
flowchart TD
 C[USB camera] --> P[YOLOv5s BPU / person mode]
 C --> F[YuNet and SFace CPU / owner mode]
 P -->|/person_detected Bool| B[behavior_node]
 F -->|/face_state String| G[guard_behavior_node]
 B -->|/tail_command Bool| S[serial_bridge_node]
 G -->|/tail_command Bool| S
 B -->|/tail_command Bool| E[expression_node]
 G -->|/expression_command String| H[guard_expression_node]
 S -->|WAG / STOP 9600| U[Arduino UNO / servo D10]
 E -->|HAPPY / IDLE 115200| M[StopWatch face and sound]
 H -->|HAPPY / ANGRY / IDLE 115200| M
```

Use one mode at a time. Both modes use CPU for ROS 2, decisions and serial I/O; person mode uses the BPU for the compiled YOLO model. The sensor is one USB camera; no multi-sensor fusion is claimed. Independent actuator/display MCU processes run alongside the perception and decision workload. The startup service is owner mode only.

| ROS 2 topic | Message | Producer | Consumer | Timing / semantics |
|---|---|---|---|---|
| `/person_detected` | `std_msgs/Bool` | person_detection_node | behavior_node | Once per processed frame; class 0 = person; observed 5.871 Hz |
| `/face_state` | `std_msgs/String` | face_identity_node | guard_behavior_node | Processing plus 0.5 s sleep; OWNER / UNKNOWN / IDLE |
| `/tail_command` | `std_msgs/Bool` | either behavior node | serial_bridge_node; normal expression_node | 0.2 s timer (nominal 5 Hz) |
| `/expression_command` | `std_msgs/String` | guard_behavior_node | guard_expression_node | 0.2 s timer (nominal 5 Hz); HAPPY / ANGRY / IDLE |

All topics use queue depth 1. Serial bridge evaluates commands every 0.1 s and refreshes WAG at least about every 0.5 s while active (subject to scheduling). Expression nodes send every 0.5 s. No custom ROS services/actions are implemented.

| State (owner mode) | Tail | Face | Sound |
|---|---|---|---|
| OWNER confirmed | WAG | HAPPY | Two-tone greeting on transition |
| UNKNOWN confirmed | STOP | ANGRY | Synthesized bark on transition |
| IDLE / uncertain / no face | STOP | IDLE | Stop previous audio on transition |

The normal mode uses only HAPPY and IDLE; both MCU sketches also support local behavior described in the code (StopWatch A button cycles all three expressions).

## Calibration and limits

- YOLO uses score threshold 0.25, NMS threshold 0.45, input 672 x 672 NV12. Camera auto-discovery and class 0 person detection; default BPU core 0.
- Face detector confidence threshold 0.9; frames reduced to maximum width 640; only one face with minimum box side 90 pixels is evaluated. Enrollment stores 12 features. Maximum cosine similarity over stored samples >=0.45 means OWNER; <0.30 means UNKNOWN; otherwise IDLE in operational node. Two consecutive matching face states required for guard behavior. These are empirical prototype thresholds, not validated identity-security thresholds.
- Tail signal pin D10; angles alternate 60 and 120 degrees every 500 ms. Verify linkage clearance at both extremes before attaching the servo; actual mechanical range and torque limits are not calibrated. STOP detaches the servo (not a holding brake).
- Normal behavior freshness <1.5 s; guard resets after >2 s; serial bridge and expression command freshness about 1 s; each MCU has a nominal 2 s communication timeout. Actual physical stop latency has not been measured.
- `pochaken_yolo.py` is a legacy GUI/direct-tail experiment; do not run with ROS 2 modes.
