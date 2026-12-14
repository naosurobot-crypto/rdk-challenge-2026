# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
import pochaken_tail as tail


class SerialBridgeNode(Node):
    def __init__(self):
        super().__init__("serial_bridge_node")

        self.wag = False
        self.last_received = float("-inf")

        tail.update([])

        if tail.ser is not None:
            tail.ser.write(b"STOP\n")

        self.sub = self.create_subscription(
            Bool,
            "/tail_command",
            self.receive,
            1
        )

        self.timer = self.create_timer(
            0.1, self.control_tail
        )

    def receive(self, msg):
        self.wag = msg.data
        self.last_received = time.monotonic()

    def control_tail(self):
        fresh = (
            time.monotonic() - self.last_received < 1.0
        )

        if self.wag and fresh:
            tail.update([0])
        else:
            tail.update([])


rclpy.init()
node = SerialBridgeNode()

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    tail.close()
    node.destroy_node()
    rclpy.try_shutdown()
