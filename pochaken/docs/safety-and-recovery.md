# Safety, limitations and troubleshooting

POCHAKEN is a supervised stationary prototype, not a commercial toy, safety-rated machine, or security system. It does not walk or follow people. Keep fabric clear of the tail linkage and electrical/thermal parts. Keep ventilation unobstructed; check rated supply, current draw and mounting. Stop immediately if binding, unexpected motion, repeated USB resets, abnormal heat or smell occurs. Do not leave the prototype powered unattended. A software timeout is not a certified emergency stop; safely isolate actuator power for hazardous motion.

## Failure handling

- Loss of person input: normal behavior uses a 1.5 s freshness threshold. Guard behavior uses a 2 s threshold and resets ambiguous or absent faces to idle. Serial bridge and expression nodes use about 1 s command freshness. UNO detaches its servo after 2 s without WAG; StopWatch returns to idle after 2 s without a recognized remote command. Values are code settings, not measured worst-case response times.
- Missing USB device: startup script waits up to 30 s. Use `ls -l /dev/video* /dev/ttyUSB* /dev/ttyACM*` and inspect device identity. Stop all manual processes before starting systemd. Device indices are fixed in the current code and can change.
- Camera error: face node requests IDLE and exits; the service stops its process group. Check camera, USB power and device path. Manual normal mode uses the stale-message protections; inspect all processes after failure.
- Serial errors: guard expression retries opening the port; normal expression and tail bridge do not implement robust automatic reconnect. Stop, inspect and restart when safe. No auto-restart is configured for the service.
- Black StopWatch screen after cold power cycle: during development a standalone color test confirmed display capability. The firmware was revised to delay before/after `M5.begin()`, call `M5.Display.wakeup()` and draw IDLE; the participant reported recovery. Exact root cause and repeated cold starts are not established. If it recurs, stop the service, check MCU power and display independently, then restore the known firmware. Do not change multiple library versions before establishing a baseline.
- Shutdown exceptions: logs contain ROS 2 `ExternalShutdownException` and a publisher context invalid error after the manual stop procedure. Graceful SIGTERM cleanup is incomplete. The code is preserved as tested; inspect shutdown logs and verify actuator stop. The hardware watchdog is an additional fallback, not a safety guarantee.
- Runtime warning: YOLO model build HBRT differs from installed runtime; see benchmark. Validate compatibility before upgrading or making accuracy claims.

## Privacy and security

Enrollment uses local biometric features in `~/.local/share/pochaken/owner_features.npy`. Do not copy this into a repository or public video. Enroll only with consent and avoid recording third parties. No liveness/spoofing defense, non-owner validation or security performance claim. Model binaries are also excluded pending provenance/license review. The supplied service runs as root for the tested prototype; a production design should use a dedicated least-privilege account and stable device identifiers.

## Verification remaining

Repeated cold starts, full clean-install reproduction, physical emergency stop design, measured worst-case stop latency, thermal/power stress, non-owner classification accuracy, exact face model hashes and MCU library versions are not established by the supplied evidence. No claim of formal safety compliance is made.
