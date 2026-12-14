# Quick start and recovery

## 1. Prepare the RDK X5

Use the same RDK OS 3.5.0 Desktop / ROS 2 Humble environment as the prototype. Keep the board on a ventilated surface and use a rated supply. The vendor USB camera sample supplies the shared `utils/` directory required by the YOLO scripts. Reference: [D-Robotics USB camera sample](https://d-robotics.github.io/rdk_doc/en/Basic_Application/pydev_demo_sample/RDK_X5/usb_camera_sample/).

Clone the public repository on the RDK:

```bash
git clone https://github.com/naosurobot-crypto/rdk-challenge-2026.git
cd rdk-challenge-2026/pochaken
```

Alternatively, use the unpacked release ZIP. The commands below assume the working directory is the unpacked release directory. Use root on the RDK as in the tested service setup. Do not overwrite a running installation: stop the service, back up the original sample directory and the service file first. On a fresh board confirm these directories exist before copying.

```bash
systemctl stop pochaken  # only if already installed
APP=/app/pydev_demo/07_usb_camera_sample
ls -d "$APP" /app/pydev_demo/utils
# Back up existing project files/config before overwriting them.
cp -a "$APP" "/root/pochaken_sample_backup_$(date +%Y%m%d_%H%M%S)"
if [ -f /etc/systemd/system/pochaken.service ]; then
  cp -a /etc/systemd/system/pochaken.service "/root/pochaken.service.backup_$(date +%Y%m%d_%H%M%S)"
fi
test -s "$APP/coco_classes.names"  # Use the label list supplied with the original RDK example.
cp src/*.py "$APP/"
cp config/start_pochaken.sh "$APP/"
chmod +x "$APP/start_pochaken.sh"
source /opt/ros/humble/setup.bash
python3 -c 'import cv2,numpy,serial,rclpy,hbm_runtime; print(cv2.__version__,numpy.__version__)'
ls -l /dev/video0 /dev/ttyUSB0 /dev/ttyACM0
```

The original Python snapshot records OpenCV 4.11.0.86, NumPy 1.26.4, pyserial 3.5, rclpy 3.3.17, hbm_runtime 3.0.9 (vendor wheel). Do not run `pip install -r config/requirements_snapshot.txt` blindly: it includes board-specific and OS-managed packages and local wheel paths. Reuse the vendor environment and resolve only missing dependencies. Arduino board/core and M5Unified/M5GFX library versions were not recorded.

## 2. Models

- YOLO: place the compatible RDK X5 `yolov5s_672x672_nv12.bin` at `/app/model/basic/yolov5s_672x672_nv12.bin`. Use the [official model guide](https://developer.d-robotics.cc/rdk_x_doc/en/Advanced_development/toolchain_development/intermediate/runtime_sample) or the preinstalled sample. The model used reports `yolov5s_v2_672x672_bayese_nv12`.
- Owner mode: create `$APP/face_models/`. Obtain compatible [YuNet 2023mar](https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx) and [SFace 2021dec](https://github.com/opencv/opencv_zoo/blob/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx) ONNX files (download the actual model, not a Git LFS pointer). Save them as `yunet.onnx` and `sface.onnx` respectively. These are candidate upstream versions compatible with the code; the exact originally used model hashes were not included in the archive. Check the respective model licenses before use or redistribution.

## 3. MCU firmware and wiring

Using Arduino IDE, open `firmware/POCHAKEN_Control/POCHAKEN_Control.ino` for Arduino UNO R3 with the Servo library. Open `firmware/PCHAKEN_Face/PCHAKEN_Face.ino` for M5Stack StopWatch with M5Unified/M5GFX and the adjacent `dog_bark.h`. Select the actual board and serial port. Compile and upload each sketch separately; the Python system has no colcon build step. The USB data connections on the RDK used `/dev/ttyUSB0` (UNO, 9600 baud) and `/dev/ttyACM0` (StopWatch, 115200 baud). Confirm device identities after reboot; names can change. Connect servo signal to UNO D10, common ground and power according to the servo's rated supply. Do not assume the UNO or RDK USB port can supply servo stall current. Keep the tail clear, and verify power and thermal headroom.

## 4. Enroll the owner locally (owner mode only)

With other camera users stopped, run as the same account as the service (root for the supplied unit):

```bash
cd /app/pydev_demo/07_usb_camera_sample
python3 register_owner.py /dev/video0
python3 test_owner.py /dev/video0
# Ctrl+C to stop the test before starting the robot.
```

Use one consenting face, sufficient light, and move close enough to meet the 90-pixel size limit after resizing. Enrollment collects 12 features and gives up after 60 seconds. It will not overwrite an existing file. For re-enrollment, stop all nodes, move the existing file to a private backup outside any repository or delete it if intended, and rerun enrollment. The private path is `~/.local/share/pochaken/owner_features.npy`; the enrollment script creates restricted permissions. Never upload this file or images of people without consent.

## 5. Launch owner mode (standalone)

From the unpacked release directory, after step 1 and local enrollment:

```bash
install -m 644 config/pochaken.service /etc/systemd/system/pochaken.service
systemctl daemon-reload
systemctl start pochaken
systemctl status pochaken --no-pager
journalctl -u pochaken -n 50 --no-pager
# Only after confirming safe behavior:
systemctl enable pochaken
```

The service starts four Python processes, waits up to 30 seconds for USB device nodes and stops the service group if any process exits. Automatic restart is disabled. Check a supervised reboot and a complete power cycle before relying on auto-start.

## 6. Launch person mode (manual, BPU)

Do not run this simultaneously with owner mode or the legacy GUI script. Stop the service and verify the tail stops. The shell remains open for the manual test.

```bash
systemctl stop pochaken
cd /app/pydev_demo/07_usb_camera_sample
source /opt/ros/humble/setup.bash
python3 -u person_detection_headless.py > /root/pochaken_detection.log 2>&1 &
DET=$!
python3 -u behavior_node.py > /root/pochaken_behavior.log 2>&1 &
BEH=$!
POCHAKEN_DRY_RUN=0 python3 -u serial_bridge_node.py > /root/pochaken_serial.log 2>&1 &
TAIL=$!
python3 -u expression_node.py > /root/pochaken_expression.log 2>&1 &
EXPR=$!
ros2 node list
```

For an initial tail-free test omit the serial bridge or use `POCHAKEN_DRY_RUN=1` (the expression node can still make sounds). The headless detection node automatically selects a USB camera and publishes `/person_detected`. It requests 1920 x 1080 MJPEG at 30 FPS; actual negotiated capture parameters were not recorded.

Stop manual mode from the same shell:

```bash
kill -TERM "$DET" "$BEH" "$TAIL" "$EXPR"
wait "$DET" "$BEH" "$TAIL" "$EXPR" 2>/dev/null || true
# Verify the tail is stopped before restarting owner mode.
systemctl start pochaken
```

If the shell is lost, inspect `ps -ef` and terminate only the identified manual processes; do not start the other mode until camera and serial ports are released.

## 7. Stop / recover

```bash
systemctl stop pochaken
journalctl -u pochaken -n 50 --no-pager
# After checking the cause and confirming a clear tail area:
systemctl restart pochaken
# To disable automatic startup:
systemctl disable --now pochaken
# To power down the RDK safely:
poweroff
```

Wait for shutdown before removing the supply. If motion is unsafe, isolate actuator power safely rather than relying only on software. See [safety and recovery](safety-and-recovery.md) for serial-device, camera and display troubleshooting. This clean-install guide was derived from the supplied tested code and prior observed operation; it has not been independently validated on a freshly flashed board.
