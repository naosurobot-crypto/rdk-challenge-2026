# Pochaken — revised Stage 2 design (2026-12-14)

This revision supersedes the original quadruped-following design for the current challenge prototype. The original proposal and its supporting documents are retained as design history. Walking and following remain longer-term goals, not implemented features.

## Concept and scope

Pochaken is a stationary dog-like AI companion intended to spend time near its owner. To deliver a working prototype within the available time and mechanical constraints, the design focuses on visual interaction rather than locomotion. The Tamiya quadruped frame is used as a stationary body; a servo moves the tail, and a round display and speaker express the robot's state. It is a companion prototype, not a security system.

In person-detection mode, the RDK X5 uses the existing YOLO model with BPU inference to detect a person and drive the tail and expression. In the separate owner-recognition mode, a registered owner's face is matched locally; a confirmed owner triggers a happy face, greeting sound and tail motion. An unknown-face classification requests an angry face and warning sound; uncertain/no face returns to idle. The two perception modes are alternatives, not claimed to run concurrently. The robot has been operated without a connected development computer using an automatic startup service.

## System architecture

```mermaid
flowchart TD
  C[USB camera] --> P[Person detection: YOLO / BPU]
  C --> F[Face detection and matching: OpenCV YuNet / SFace]
  P -->|person_detected Bool| B[Normal behavior]
  F -->|face_state String| G[Guard behavior]
  B -->|tail_command Bool| T[Serial bridge]
  G -->|tail_command Bool| T
  B -->|tail_command Bool| E[Normal expression node]
  G -->|expression_command String| H[Guard expression node]
  T -->|USB serial 9600| A[Arduino UNO and tail servo]
  E -->|USB serial 115200| M[M5Stack StopWatch: face and sound]
  H -->|USB serial 115200| M
```

Run only one perception/behavior/expression set at a time. ROS 2 Humble and Python execute on the RDK X5. The MCU programs handle local actuation and display; no cloud service is required for inference. Face inference is currently CPU/OpenCV based; BPU performance measurements for the separate YOLO mode are pending.

| Module | Input / output | Expected timing and failure handling |
|---|---|---|
| Person detection | Camera / `/person_detected` Bool | Per processed frame; benchmark pending |
| Face identity | Camera / `/face_state` String (OWNER, UNKNOWN, IDLE) | Processing loop with 0.5 s sleep; uncertain, small or multiple faces treated as idle |
| Behavior (mode-specific) | Perception topic / `/tail_command` Bool, guard also `/expression_command` String | Timer 0.2 s; stale input returns to idle; guard requires two consecutive matching classifications |
| Serial bridge | Tail command / WAG or STOP | Timer 0.1 s; stale command requests stop; Arduino watchdog is additional protection |
| Expression (mode-specific) | Tail or expression command / HAPPY, ANGRY or IDLE | Timer 0.5 s; stale command returns to idle; display MCU also has a command timeout |
| Startup | Linux systemd / four mode-specific processes | Guard mode configured for automatic startup; process exit stops the service group; manual recovery |

## Hardware / BOM

| Part | Qty | Interface / note |
|---|---:|---|
| D-Robotics RDK X5 | 1 | RDK OS 3.5.0 Desktop, ROS 2 Humble; external power |
| Logitech C270n USB camera | 1 | USB video |
| Arduino UNO R3 | 1 | USB serial, tail servo control |
| Hobby servo | 1 | PWM tail actuation; exact model and electrical limits to document |
| M5Stack StopWatch | 1 | USB serial, integrated display and speaker |
| Tamiya four-legged mechanical frame | 1 | Stationary chassis; walking not implemented |
| Fabric, stuffing and mounting materials | 1 set | Removable cover; keep ventilation and moving parts clear |
| USB cables and power supply | 1 set | Verify current capacity and cable routing before sustained operation |

## Proposed verification targets and current status

Targets below are proposed acceptance criteria, not measured results.

| Test | Target / current evidence |
|---|---|
| Owner interaction | 8 of 10 controlled owner presentations correctly trigger happy response; owner recognition and response observed, formal repeat test pending |
| Unknown / uncertain face | Verify safe tail stop and state handling; real non-owner accuracy not established |
| Loss of command | Verify tail stop on stale commands and MCU watchdog; measure elapsed time |
| Standalone startup | Three cold starts without a computer; independent operation and display recovery observed, repeated cold-start test pending |
| BPU mode | 30 s continuous YOLO operation with measured FPS or latency and runtime evidence; person-detection prototype tested, benchmark pending |

## Risks and mitigation

| Risk | Trigger | Mitigation / fallback |
|---|---|---|
| Tail catches fabric or an object | Binding or interference | Clear moving area; stop service and inspect; disable servo if necessary |
| USB power instability | Reset, disconnect or abnormal heat | Stop test, check rated supply and cabling; do not continue with unstable power |
| Camera or serial failure | Missing device or stale message | Idle/stop via timeout; inspect device names and logs before restarting |
| Incorrect face classification | Unexpected or ambiguous match | Treat uncertain cases as idle, validate under controlled conditions; no security use |
| Display fails on cold boot | Black display despite running MCU | Check power/display separately, use color test; revised initialization restored display in development; repeat test pending |

Face enrollment data is personal biometric information and is not intended for publication. The owner should be re-enrolled locally on a new installation. No autonomous locomotion is claimed. Keep the tail clear and supervise operation; stop the service, verify actuator stop and perform a clean RDK shutdown before disconnecting power.

## Roadmap and repository plan

- Completed development milestones: RDK bring-up, YOLO person detection, serial tail actuation, ROS 2 integration, owner recognition, expressive display and sound, fabric body, independent startup and initial display recovery.
- Before final submission: repeat cold-start and safety tests, capture BPU benchmark and continuous demo evidence, publish reviewed source with setup/launch/stop/recovery instructions and license information, and link public demo and community announcement.
- Planned repository organization: `src/` (ROS 2/Python), `firmware/` (Arduino and StopWatch sketches), `launch/` or startup scripts, `config/` (non-private configuration), `docs/`, and `tests/`. Models are referenced with their original licenses; private face embeddings are excluded.

## Links

- [Project repository](https://github.com/naosurobot-crypto/rdk-challenge-2026)
- [Original Stage 2 proposal (historical)](pochaken-proposal.md)
- [Original Stage 2 community thread](https://discord.com/channels/1300358874280230994/1566089489791590702/1575118227002892298) (Discord access required; revised announcement to follow).
