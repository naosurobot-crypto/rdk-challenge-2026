# Copyright (c) 2026 naosurobot-crypto (Mayu)
# SPDX-License-Identifier: Apache-2.0

import time
import rclpy

from rclpy.node import Node
from std_msgs.msg import String, Bool

class GuardBehavior(Node):

    def __init__(self):
        super().__init__("guard_behavior_node")

        self.state = "IDLE"
        self.candidate = "IDLE"
        self.count = 0
        self.last_received = 0.0
        self.last_output = None

        self.create_subscription(
            String,
            "/face_state",
            self.on_face,
            1
        )

        self.tail_pub = self.create_publisher(
            Bool, "/tail_command", 1
        )

        self.expression_pub = self.create_publisher(
            String, "/expression_command", 1
        )

        self.create_timer(0.2, self.update)

    def reset_state(self):
        self.state = "IDLE"
        self.candidate = "IDLE"
        self.count = 0

    def on_face(self, msg):
        now = time.monotonic()

        if now - self.last_received > 2.0:
            self.reset_state()

        self.last_received = now

        state = msg.data

        if state not in ("OWNER", "UNKNOWN"):
            self.reset_state()
            return

        if state == self.candidate:
            self.count += 1
        else:
            self.candidate = state
            self.count = 1
            self.state = "IDLE"

        if self.count >= 2:
            self.state = state

    def update(self):
        # 通信途絶時は待機
        if time.monotonic() - self.last_received > 2.0:
            self.reset_state()

        wag = self.state == "OWNER"

        expression = {
            "OWNER": "HAPPY",
            "UNKNOWN": "ANGRY",
            "IDLE": "IDLE"
        }[self.state]

        self.tail_pub.publish(
            Bool(data=wag)
        )

        self.expression_pub.publish(
            String(data=expression)
        )

        if expression != self.last_output:
            self.get_logger().info(
                f"MODE: {expression} | TAIL: {wag}"
            )

            self.last_output = expression

rclpy.init()
node = GuardBehavior()

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    rclpy.try_shutdown()
