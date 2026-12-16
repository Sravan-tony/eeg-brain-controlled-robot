import time

import serial
from gpiozero import Robot

from thinkgear import ThinkGear

ATTENTION_GO, BLINK_TURN = 60, 80
robot = Robot(left=(17, 18), right=(22, 23))

with serial.Serial("/dev/rfcomm0", 57600, timeout=2) as ser:
    tg = ThinkGear(ser)
    while True:
        if not tg.read_packet():
            continue
        if tg.poor_signal > 0:
            robot.stop()
            continue
        if tg.blink >= BLINK_TURN:
            tg.blink = 0
            robot.right(0.6)
            time.sleep(0.5)
        elif tg.attention >= ATTENTION_GO:
            robot.forward(0.5)
        else:
            robot.stop()
        print(f"att={tg.attention:3d} med={tg.meditation:3d}", end="\r")
