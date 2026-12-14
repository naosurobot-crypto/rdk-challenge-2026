# RDK X5 benchmark — 2026-12-14

## A. Model-only performance

```bash
hrt_model_exec perf --model_file=/app/model/basic/yolov5s_672x672_nv12.bin --frame_count=200 --thread_num=1
```

| Parameter | Measured / reported |
|---|---|
| SoC / BPU platform | X5 / 1.3.6 |
| Runtime model | yolov5s_v2_672x672_bayese_nv12 |
| Input | [1,3,672,672], NV12 |
| Runtime | DNN 1.24.5; HBRT 3.15.55.0 |
| Model builder | 1.23.5; model HBRT 3.15.47.0 |
| Frames / threads | 200 / 1 |
| Mean / minimum / maximum latency | 19.451763 / 17.983000 / 26.183001 ms |
| Overall frame rate | 51.375555 FPS (thread-reported 51.378353 FPS) |
| Program runtime | 3892.902 ms |
| Load to DDR | 274.869 ms |

The run completed. No real input file was supplied; the tool warned about input-dependent operators. A runtime/model build version mismatch warning was also emitted. These values measure the model-only perf workload, not recognition accuracy or end-to-end response. No claim is made that the warning has no effect on recognition results.

## B. Live person detection (camera + ROS 2)

The detection log identifies the same model and runtime. During person mode, the following commands recorded utilization and message frequency in successive measurements:

```bash
hrut_somstatus -n 35 -d 1
ros2 topic hz /person_detected
```

| Metric | Result |
|---|---|
| BPU utilization | 35 samples; 6–11%, arithmetic mean 7.2%; all nonzero |
| BPU clock | 1000 MHz in all samples |
| BPU temperature | 55.0–57.3 C |
| CPU temperature | 55.5–58.0 C |
| DDR temperature | 56.4–58.8 C |
| Last ROS 2 rate estimate | 5.871 Hz, window 651 |
| Message interval min/max | 0.163 / 0.186 s |
| Last interval standard deviation | 0.00361 s |
| Approximate observation span | about 111 s (650 intervals / 5.871 Hz) |

The node publishes once per processed frame, so the observed topic rate is a useful application-level FPS proxy, not a separately instrumented camera/inference FPS or end-to-end latency. Utilization is board-wide; no idle baseline was measured, so attribution to this node is supported by the inference runtime log and test context rather than isolated measurement. Temperature is a short-run observation, not thermal qualification.

## C. Concurrent workloads

Person-mode perception, ROS 2 behavior, servo serial control and display/sound control ran together in the integrated development test. Serial log shows WAG START and STOPPED, expression log shows repeated HAPPY/IDLE. The participant reported successful physical interaction. No separate simultaneous benchmark or timestamped full-system reaction latency was captured. The owner mode uses CPU-based face matching and is not benchmarked here. These modes are not simultaneous AI models.

## Raw evidence

- [Model performance](../logs/pochaken_bpu_benchmark.log)
- [BPU usage](../logs/pochaken_bpu_usage.log) / [parsed samples CSV](../logs/bpu_samples.csv)
- [ROS 2 topic frequency](../logs/pochaken_person_topic_hz.log) (console excerpt retained from the participant's pasted measurement)
- [Detection runtime](../logs/pochaken_detection.log)
- [Serial transitions](../logs/pochaken_serial.log) and [expression transitions](../logs/pochaken_expression.log)
- [Behavior log](../logs/pochaken_behavior.log)

The raw logs retain shutdown exceptions observed after the manual stop step. They do not establish a crash during continuous operation. See [known issues](safety-and-recovery.md).
