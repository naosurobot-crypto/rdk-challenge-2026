#!/bin/bash
# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

source /opt/ros/humble/setup.bash || exit 1
cd /app/pydev_demo/07_usb_camera_sample || exit 1

# USB機器の準備を待つ
for i in {1..30}; do
    if [[ -c /dev/video0 && -c /dev/ttyUSB0 && -c /dev/ttyACM0 ]]; then
        break
    fi
    sleep 1
done

for dev in /dev/video0 /dev/ttyUSB0 /dev/ttyACM0; do
    if [[ ! -c "$dev" ]]; then
        echo "DEVICE NOT FOUND: $dev"
        exit 1
    fi
done

echo "POCHAKEN START"

python3 -u guard_behavior_node.py &

POCHAKEN_DRY_RUN=0 python3 -u serial_bridge_node.py &

python3 -u guard_expression_node.py &

python3 -u face_identity_node.py /dev/video0 &

wait -n
exit 1
