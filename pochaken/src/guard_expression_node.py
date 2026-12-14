# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import time
import serial
import rclpy

from rclpy.node import Node
from std_msgs.msg import String

class GuardExpression(Node):

    def __init__(self):
        super().__init__("guard_expression_node")

        self.command = "IDLE"
        self.last_received = 0.0
        self.last_output = None
        self.ser = None

        self.create_subscription(
            String,
            "/expression_command",
            self.on_command,
            1
        )

        self.create_timer(0.5, self.update)

    def on_command(self, msg):
        if msg.data in ("HAPPY", "ANGRY", "IDLE"):
            self.command = msg.data
            self.last_received = time.monotonic()

    def update(self):
        command = self.command

        if time.monotonic() - self.last_received > 1.0:
            command = "IDLE"

        try:
            if self.ser is None:
                self.ser = serial.Serial(
                    "/dev/ttyACM0",
                    115200,
                    timeout=0,
                    write_timeout=0.5
                )

                self.get_logger().info(
                    "STOPWATCH CONNECTED"
                )

            self.ser.write(
                (command + "\n").encode()
            )

            if command != self.last_output:
                self.get_logger().info(command)
                self.last_output = command

        except (serial.SerialException, OSError) as e:
            self.get_logger().warning(str(e))

            if self.ser is not None:
                self.ser.close()
                self.ser = None

    def close(self):
        if self.ser is not None:
            try:
                self.ser.write(b"IDLE\n")
            except (serial.SerialException, OSError):
                pass
            finally:
                self.ser.close()

rclpy.init()
node = GuardExpression()

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.close()
    node.destroy_node()
    rclpy.try_shutdown()
