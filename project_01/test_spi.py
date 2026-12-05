"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: test_spi.py

Description:
    Verify SPI bus 0 can transmit sample data without software errors. Exits automatically.

Operation:
    sudo config-pin P1_12 spi
    sudo python3 test_spi.py
    Press Ctrl+C to stop a running test or controller.
"""

from Adafruit_BBIO.SPI import SPI
spi = SPI(0, 0)
spi.mode = 0
spi.msh = 2400000
try:
    print("SPI initialized successfully!")
    spi.xfer2([0] * 100)
    print("SPI data sent successfully!")
finally:
    spi.close()
