"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: test_temperature.py

Description:
    Test the AHT10 at 0x38 on I2C bus 2; report degrees Celsius.

Operation:
    sudo python3 test_temperature.py
    Press Ctrl+C to stop a running test or controller.
"""

import os
import fcntl
import time

class TemperatureSensor:
    def __init__(self):
        self.fd = os.open("/dev/i2c-2", os.O_RDWR)
        fcntl.ioctl(self.fd, 0x0703, 0x38)
        time.sleep(0.1)
        os.write(self.fd, bytes([0xE1, 0x08, 0x00]))
        time.sleep(0.1)

    def read_temperature(self):
        os.write(self.fd, bytes([0xAC, 0x33, 0x00]))
        time.sleep(0.1)
        data = list(os.read(self.fd, 6))
        if data[0] & 0x80:
            return None
        raw = ((data[3] & 0x0F) << 16) | (data[4] << 8) | data[5]
        return raw * 200.0 / (2**20) - 50

    def close(self):
        os.close(self.fd)

sensor = TemperatureSensor()
try:
    while True:
        value = sensor.read_temperature()
        if value is not None:
            print("Temperature: {:.2f} C".format(value))
        time.sleep(2)
except KeyboardInterrupt:
    print("Program stopped")
finally:
    sensor.close()
