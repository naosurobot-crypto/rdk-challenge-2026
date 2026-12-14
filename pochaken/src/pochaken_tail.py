# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import serial
import time
import os
import atexit

DRY_RUN = os.getenv("POCHAKEN_DRY_RUN") == "1"

ser = None
active = False
last_wag = float("-inf")


def close():
    if ser is not None and ser.is_open:
        try:
            ser.write(b"STOP\n")
        finally:
            ser.close()


atexit.register(close)


def update(cls_ids):
    global ser, active, last_wag

    if ser is None and not DRY_RUN:
        ser = serial.Serial(
            "/dev/ttyUSB0",
            9600,
            timeout=0,
            write_timeout=0.5
        )
        time.sleep(2)
        ser.reset_input_buffer()
        print("POCHAKEN CONNECTED", flush=True)

    now = time.monotonic()

    person_detected = any(
        int(cls_id) == 0 for cls_id in cls_ids
    )

    if person_detected:
        if not active or now - last_wag >= 0.5:
            if not DRY_RUN:
                ser.write(b"WAG\n")

            print("PERSON DETECTED -> WAG", flush=True)

            last_wag = now
            active = True

    elif active:
        if not DRY_RUN:
            ser.write(b"STOP\n")

        print("NO PERSON -> STOP", flush=True)
        active = False

    if ser is not None and ser.in_waiting:
        print(
            ser.read(ser.in_waiting).decode(
                errors="replace"
            ),
            end="",
            flush=True
        )
