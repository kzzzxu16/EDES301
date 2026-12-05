"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: test_distance.py

Description:
    Test the VL53L0X on I2C bus 2 using the PocketBeagle compatibility class.

Operation:
    sudo python3 test_distance.py
    Press Ctrl+C to stop a running test or controller.
"""

import time
import adafruit_vl53l0x
from adafruit_blinka.microcontroller.generic_linux.i2c import I2C

class PocketBeagleI2C(I2C):
    def __init__(self, bus_number):
        super().__init__(bus_number)
        self._locked = False

    def try_lock(self):
        if self._locked:
            return False
        self._locked = True
        return True

    def unlock(self):
        self._locked = False

i2c = PocketBeagleI2C(2)
sensor = adafruit_vl53l0x.VL53L0X(i2c)
print("Distance sensor initialized!")
try:
    while True:
        print("Distance: {:.1f} cm".format(sensor.range / 10.0))
        time.sleep(0.5)
except KeyboardInterrupt:
    print("Program stopped")
