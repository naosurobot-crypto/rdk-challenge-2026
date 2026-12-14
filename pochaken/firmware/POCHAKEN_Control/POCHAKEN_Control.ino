// Copyright (c) 2026 naosurobot-crypto (Mayu)
// SPDX-License-Identifier: Apache-2.0


#include <Servo.h>

Servo tail;

bool wagging = false;
int angle = 60;

unsigned long lastMove = 0;
unsigned long lastCommand = 0;

void stopTail() {
  wagging = false;
  tail.detach();
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("STOPPED");
}

void setup() {
  Serial.begin(9600);
  Serial.setTimeout(50);

  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  Serial.println("POCHAKEN READY");
}

void loop() {
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "PING") {
      Serial.println("PONG");
    }

    else if (command == "WAG") {
      lastCommand = millis();

      if (!wagging) {
        tail.attach(10);
        wagging = true;
        angle = 60;
        tail.write(angle);
        lastMove = millis();

        digitalWrite(LED_BUILTIN, HIGH);
        Serial.println("WAG START");
      }
    }

    else if (command == "STOP") {
      stopTail();
    }
  }

  // 通信が2秒間途絶えたら停止
  if (wagging && millis() - lastCommand >= 2000) {
    stopTail();
  }

  // 500ミリ秒ごとに尻尾の向きを変える
  if (wagging && millis() - lastMove >= 500) {
    lastMove = millis();

    angle = (angle == 60) ? 120 : 60;
    tail.write(angle);
  }
}
