"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: test_light.py

Description:
    Test the BH1750 at 0x23 on I2C bus 2; report lux.

Operation:
    sudo python3 test_light.py
    Press Ctrl+C to stop a running test or controller.
"""

import os
import fcntl
import time

class LightSensor:
    def __init__(self):
        self.fd = os.open("/dev/i2c-2", os.O_RDWR)
        fcntl.ioctl(self.fd, 0x0703, 0x23)
        os.write(self.fd, bytes([0x01]))
        os.write(self.fd, bytes([0x10]))
        time.sleep(0.2)

    def read_lux(self):
        data = os.read(self.fd, 2)
        return ((data[0] << 8) | data[1]) / 1.2

    def close(self):
        os.close(self.fd)

sensor = LightSensor()
try:
    while True:
        print("Ambient light: {:.2f} lux".format(sensor.read_lux()))
        time.sleep(1)
except KeyboardInterrupt:
    print("Program stopped")
finally:
    sensor.close()
