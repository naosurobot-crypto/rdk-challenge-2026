# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import time
import serial
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool


class ExpressionNode(Node):
    def __init__(self):
        super().__init__("expression_node")

        self.happy = False
        self.last_received = float("-inf")
        self.last_state = None

        self.ser = serial.Serial(
            "/dev/ttyACM0",
            115200,
            timeout=0,
            write_timeout=0.5
        )

        time.sleep(2)
        self.ser.write(b"IDLE\n")

        print("STOPWATCH CONNECTED", flush=True)

        self.sub = self.create_subscription(
            Bool,
            "/tail_command",
            self.receive,
            1
        )

        self.timer = self.create_timer(
            0.5, self.send_expression
        )

    def receive(self, msg):
        self.happy = msg.data
        self.last_received = time.monotonic()

    def send_expression(self):
        fresh = (
            time.monotonic() - self.last_received < 1.0
        )

        state = self.happy and fresh

        if state:
            self.ser.write(b"HAPPY\n")
        else:
            self.ser.write(b"IDLE\n")

        if state != self.last_state:
            print(
                "HAPPY" if state else "IDLE",
                flush=True
            )
            self.last_state = state

    def close(self):
        if self.ser.is_open:
            try:
                self.ser.write(b"IDLE\n")
            finally:
                self.ser.close()


rclpy.init()
node = ExpressionNode()

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    try:
        node.close()
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
