# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool


class BehaviorNode(Node):
    def __init__(self):
        super().__init__("behavior_node")

        self.detected = False
        self.last_received = float("-inf")

        self.sub = self.create_subscription(
            Bool,
            "/person_detected",
            self.receive,
            1
        )

        self.pub = self.create_publisher(
            Bool, "/tail_command", 1
        )

        self.timer = self.create_timer(
            0.2, self.publish_command
        )

    def receive(self, msg):
        self.detected = msg.data
        self.last_received = time.monotonic()

    def publish_command(self):
        fresh = (
            time.monotonic() - self.last_received < 1.5
        )

        msg = Bool()
        msg.data = self.detected and fresh
        self.pub.publish(msg)


rclpy.init()
node = BehaviorNode()

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    rclpy.try_shutdown()
