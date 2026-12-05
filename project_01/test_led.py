"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: test_led.py

Description:
    Cycle red, green, blue, white and off using 3.2 MHz SPI and duplicate frames.

Operation:
    sudo config-pin P1_12 spi
    sudo python3 test_led.py
    Press Ctrl+C to stop a running test or controller.
"""

from Adafruit_BBIO.SPI import SPI
import time

NUM_LEDS = 30
BRIGHTNESS = 0.1
spi = SPI(0, 0)
spi.mode = 0
spi.msh = 3200000

def encode_byte(value):
    # Encode a WS2812B bit as four SPI bits.
    encoded = 0
    for bit in range(7, -1, -1):
        encoded <<= 4
        encoded |= 0b1100 if value & (1 << bit) else 0b1000
    return [(encoded >> shift) & 0xFF for shift in (24, 16, 8, 0)]

def set_color(red, green, blue):
    pixel = []
    for channel in (green, red, blue):
        pixel += encode_byte(int(channel * BRIGHTNESS))
    data = [0] * 300 + pixel * NUM_LEDS + [0] * 300
    for _ in range(2):
        spi.xfer2(data)
        time.sleep(0.002)

try:
    while True:
        for name, rgb, duration in [("Red", (255,0,0),2),
                ("Green",(0,255,0),2), ("Blue",(0,0,255),2),
                ("White",(255,255,255),2), ("OFF",(0,0,0),5)]:
            print(name)
            set_color(*rgb)
            time.sleep(duration)
except KeyboardInterrupt:
    print("Turning off LEDs")
finally:
    try:
        for _ in range(3):
            set_color(0,0,0)
            time.sleep(0.1)
    finally:
        spi.close()
