"""Live plot of attention / meditation from the headset and CSV logging.
Useful for choosing the attention threshold before driving the robot.

python eeg_monitor.py /dev/rfcomm0        (Linux, headset bound with rfcomm)
python eeg_monitor.py COM5                (Windows, headset's Bluetooth COM port)"""
import csv
import sys
import time
from collections import deque

import matplotlib.pyplot as plt
import serial

from thinkgear import ThinkGear

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/rfcomm0"
att, med = deque(maxlen=120), deque(maxlen=120)
plt.ion()
fig, ax = plt.subplots()
(la,) = ax.plot([], [], label="attention")
(lm,) = ax.plot([], [], label="meditation")
ax.set_ylim(0, 100)
ax.set_xlim(0, 120)
ax.legend(loc="upper left")
title = ax.set_title("waiting for signal...")

with serial.Serial(port, 57600, timeout=2) as ser, open("eeg_log.csv", "a", newline="") as f:
    tg, log, last = ThinkGear(ser), csv.writer(f), None
    while plt.fignum_exists(fig.number):
        if not tg.read_packet():
            continue
        state = (tg.attention, tg.meditation, tg.poor_signal)
        if state == last:
            continue
        last = state
        att.append(tg.attention)
        med.append(tg.meditation)
        log.writerow([time.time(), *state])
        la.set_data(range(len(att)), att)
        lm.set_data(range(len(med)), med)
        title.set_text("signal OK" if tg.poor_signal == 0 else f"poor signal ({tg.poor_signal})")
        fig.canvas.draw_idle()
        plt.pause(0.01)
