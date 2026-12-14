// Copyright (c) 2026 naosurobot-crypto (Mayu)
// SPDX-License-Identifier: Apache-2.0

#include "dog_bark.h"
#include <M5Unified.h>

enum class PochaMood {
  Idle,
  Happy,
  Angry
};

PochaMood mood = PochaMood::Idle;

const uint16_t POCHA_BG = 0xDF7F;
const uint16_t POCHA_FACE = 0x31CA;
const uint16_t POCHA_PINK = 0xF5D7;
const uint16_t POCHA_ANGRY_BG = 0xFEDB;
const uint16_t POCHA_RED = 0xD34C;

unsigned long lastCommand = 0;
bool remoteMode = false;
String command = "";

void drawFace() {
  auto &d = M5.Display;

  int w = d.width();
  int h = d.height();
  int s = min(w, h);

  int cx = w / 2;
  int cy = h / 2;

  int lx = cx - s * 0.145;
  int rx = cx + s * 0.145;
  int ey = cy - s * 0.055;
  int my = cy + s * 0.065;

  int eyeR = max(15, int(s * 0.021));
  int cheekW = s * 0.09;
  int cheekH = s * 0.045;
  int mouthW = s * 0.04;

  // 背景色
  d.fillScreen(
    mood == PochaMood::Angry
    ? POCHA_ANGRY_BG
    : POCHA_BG
  );

  if (mood == PochaMood::Happy) {

    // にっこりした目
    int ew = s * 0.045;
    int eh = s * 0.035;

    for (int i = 0; i < 4; i++) {
      d.drawLine(lx-ew, ey+i,
                 lx, ey-eh+i, POCHA_FACE);
      d.drawLine(lx, ey-eh+i,
                 lx+ew, ey+i, POCHA_FACE);

      d.drawLine(rx-ew, ey+i,
                 rx, ey-eh+i, POCHA_FACE);
      d.drawLine(rx, ey-eh+i,
                 rx+ew, ey+i, POCHA_FACE);
    }

    // 笑顔
    for (int i = 0; i < 3; i++) {
      d.drawLine(cx-mouthW, my+i,
                 cx, my+mouthW+i, POCHA_FACE);
      d.drawLine(cx, my+mouthW+i,
                 cx+mouthW, my+i, POCHA_FACE);
    }

    // ハート
    int hy = cy - s * 0.30;
    int r = s * 0.035;

    d.fillCircle(cx-r, hy, r, POCHA_PINK);
    d.fillCircle(cx+r, hy, r, POCHA_PINK);

    d.fillTriangle(
      cx-r*2, hy,
      cx+r*2, hy,
      cx, hy+r*3,
      POCHA_PINK
    );

  } else {

    // 通常・ぷんぷん共通の目
    d.fillCircle(lx, ey, eyeR, POCHA_FACE);
    d.fillCircle(rx, ey, eyeR, POCHA_FACE);

    // への字のお口
    for (int i = 0; i < 3; i++) {
      d.drawLine(cx-mouthW, my+mouthW/2+i,
                 cx, my+i, POCHA_FACE);

      d.drawLine(cx, my+i,
                 cx+mouthW, my+mouthW/2+i,
                 POCHA_FACE);
    }
  }

  // ぷんぷん専用の描画
  if (mood == PochaMood::Angry) {

    int bw = s * 0.06;
    int bh = s * 0.035;
    int by = ey - s * 0.065;

    // 怒った眉毛（太め）
    for (int i = 0; i < 10; i++) {
      d.drawLine(
        lx-bw, by+i,
        lx+bw, by+bh+i,
        POCHA_FACE
      );

      d.drawLine(
        rx-bw, by+bh+i,
        rx+bw, by+i,
        POCHA_FACE
      );
    }

    // 怒りマーク
    int ax = cx + s * 0.22;
    int ay = cy - s * 0.26;
    int a = s * 0.045;
    int g = max(2, int(s * 0.015));

    for (int i = 0; i < 3; i++) {
      d.drawLine(ax-g+i, ay-a,
                 ax-g+i, ay-g, POCHA_RED);
      d.drawLine(ax-a, ay-g+i,
                 ax-g, ay-g+i, POCHA_RED);

      d.drawLine(ax+g+i, ay-a,
                 ax+g+i, ay-g, POCHA_RED);
      d.drawLine(ax+g, ay-g+i,
                 ax+a, ay-g+i, POCHA_RED);

      d.drawLine(ax-g+i, ay+g,
                 ax-g+i, ay+a, POCHA_RED);
      d.drawLine(ax-a, ay+g+i,
                 ax-g, ay+g+i, POCHA_RED);

      d.drawLine(ax+g+i, ay+g,
                 ax+g+i, ay+a, POCHA_RED);
      d.drawLine(ax+g, ay+g+i,
                 ax+a, ay+g+i, POCHA_RED);
    }
  }

  // もちもちほっぺ
  int cheekY = ey + s * 0.08;
  int offset = s * 0.065;

  d.fillRoundRect(
    lx-offset-cheekW/2,
    cheekY,
    cheekW, cheekH,
    cheekH/2, POCHA_PINK
  );

  d.fillRoundRect(
    rx+offset-cheekW/2,
    cheekY,
    cheekW, cheekH,
    cheekH/2, POCHA_PINK
  );
}

// 歓迎音
void playHappySound() {
  M5.Speaker.tone(1000, 90);
  delay(110);
  M5.Speaker.tone(1500, 120);
}

// ぷんぷん番犬の警戒音
void playAngrySound() {
  M5.Speaker.setVolume(120);

  M5.Speaker.playWav(
    dog_bark_wav,
    sizeof(dog_bark_wav),
    1,
    0,
    true
  );
}

// 表情変更

void setMood(PochaMood nextMood) {

  if (mood == nextMood) return;

  // 前の音を停止
  M5.Speaker.stop();

  // 通常音量に戻す
  M5.Speaker.setVolume(50);

  mood = nextMood;

  // 画面描画
  M5.Display.setBrightness(100);
  drawFace();

  if (mood == PochaMood::Happy) {
    playHappySound();
  }

  if (mood == PochaMood::Angry) {
    playAngrySound();
  }
}



void setup() {

  // 電源投入直後の安定待ち
  delay(1000);

  auto cfg = M5.config();
  M5.begin(cfg);

  Serial.begin(115200);

  // 初期化完了を待つ
  delay(1000);

  // 画面を起こす
  M5.Display.wakeup();
  M5.Display.setRotation(0);
  M5.Display.setBrightness(100);

  // スピーカー設定
  M5.Speaker.setVolume(50);

  // 起動時は必ず通常顔
  mood = PochaMood::Idle;
  drawFace();

  Serial.println("POCHAKEN READY");
  Serial.printf(
    "DISPLAY: %d x %d\n",
    M5.Display.width(),
    M5.Display.height()
  );
}


void loop() {
  M5.update();

  // Aボタンで3種類の表情を切り替える
  if (M5.BtnA.wasPressed()) {
    remoteMode = false;

    if (mood == PochaMood::Idle) {
      setMood(PochaMood::Happy);
    } else if (mood == PochaMood::Happy) {
      setMood(PochaMood::Angry);
    } else {
      setMood(PochaMood::Idle);
    }
  }

  // RDKからの命令を受信
  while (Serial.available()) {
    char c = Serial.read();

    if (c == '\n') {
      command.trim();

      if (command == "HAPPY") {
        remoteMode = true;
        lastCommand = millis();
        setMood(PochaMood::Happy);
      }

      if (command == "ANGRY") {
        remoteMode = true;
        lastCommand = millis();
        setMood(PochaMood::Angry);
      }

      if (command == "IDLE") {
        remoteMode = true;
        lastCommand = millis();
        setMood(PochaMood::Idle);
      }

      command = "";

    } else if (command.length() < 32) {
      command += c;
    }
  }

  // 通信途絶時は通常顔に戻る
  if (remoteMode &&
      millis() - lastCommand > 2000) {
    remoteMode = false;
    setMood(PochaMood::Idle);
  }

  delay(10);
}
