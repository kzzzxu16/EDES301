"""EDES 301 - Project 01
Responsive Outdoor Circulation Lighting
Fall 2026
Author: Kathy Xu
Date: December 3, 2026 (reconstructed December 5, 2026)
File: main.py

Description:
    Integrated temperature, ambient light and proximity responsive lighting controller.

Operation:
    sudo config-pin P1_12 spi
    sudo python3 main.py
    Press Ctrl+C to stop a running test or controller.
"""

import os
import fcntl
import time

import math
import adafruit_vl53l0x
from Adafruit_BBIO.SPI import SPI
from adafruit_blinka.microcontroller.generic_linux.i2c import I2C

# Configuration
NUM_LEDS = 30
I2C_BUS = 2
DETECTION_DISTANCE = 60
INACTIVITY_TIMEOUT = 5
MAX_LUX = 100
MIN_DEFAULT_BRIGHTNESS = 10
MAX_DEFAULT_BRIGHTNESS = 40
MIN_ACTIVE_BRIGHTNESS = 40
MAX_ACTIVE_BRIGHTNESS = 100
FADE_SPEED = 40.0
COLOR_TRANSITION_TIME = 1.0
LOOP_DELAY = 0.1
SIMULATION_MODE = False
MAX_LED_OUTPUT = 0.1
TEMPERATURE_COLORS = [
    (15, (30, 100, 255)),
    (20, (150, 200, 255)),
    (25, (255, 180, 60)),
    (30, (255, 80, 0))
]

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

class DistanceSensor:
    def __init__(self):
        self.i2c = PocketBeagleI2C(I2C_BUS)
        self.sensor = adafruit_vl53l0x.VL53L0X(self.i2c)

    def read_distance(self):
        # Retry intermittent I2C communication errors.
        for attempt in range(3):
            try:
                return self.sensor.range / 10.0
            except OSError:
                time.sleep(0.05)
        print("Warning: Distance sensor reading failed")
        return None

def encode_byte(value):
    # Encode a WS2812B bit as four SPI bits.
    encoded = 0
    for bit in range(7, -1, -1):
        encoded <<= 4
        encoded |= 0b1100 if value & (1 << bit) else 0b1000
    return [(encoded >> shift) & 0xFF for shift in (24, 16, 8, 0)]

class LEDController:
    def __init__(self):
        self.spi = None
        if not SIMULATION_MODE:
            self.spi = SPI(0, 0)
            self.spi.mode = 0
            self.spi.msh = 3200000
        self.current_brightness = 0.0
        self.current_color = None
        self.set_color((0, 0, 0), 0)

    def set_color(self, color, brightness):
        if SIMULATION_MODE:
            return
        scale = max(0, min(100, brightness)) / 100.0 * MAX_LED_OUTPUT
        red, green, blue = (int(c * scale) for c in color)
        pixel = encode_byte(green) + encode_byte(red) + encode_byte(blue)
        data = [0] * 300 + pixel * NUM_LEDS + [0] * 300
        for _ in range(2):
            self.spi.xfer2(data)
            time.sleep(0.002)

    def update_brightness(self, target, elapsed):
        step = FADE_SPEED * elapsed
        if self.current_brightness < target:
            self.current_brightness = min(self.current_brightness + step, target)
        elif self.current_brightness > target:
            self.current_brightness = max(self.current_brightness - step, target)
        return self.current_brightness

    def update_color(self, target_color, elapsed):
        if self.current_color is None:
            self.current_color = tuple(float(v) for v in target_color)
        else:
            factor = 1.0 - math.exp(-elapsed / COLOR_TRANSITION_TIME)
            self.current_color = tuple(c + (t-c)*factor for c,t in zip(self.current_color,target_color))
        return tuple(int(round(v)) for v in self.current_color)

    def close(self):
        if self.spi is not None:
            try:
                for _ in range(3):
                    self.set_color((0,0,0),0)
                    time.sleep(0.1)
            finally:
                self.spi.close()

# Lighting behavior rules

def get_default_brightness(lux):
    ratio = max(0, min(MAX_LUX, lux)) / MAX_LUX
    return MAX_DEFAULT_BRIGHTNESS - ratio * (MAX_DEFAULT_BRIGHTNESS - MIN_DEFAULT_BRIGHTNESS)


def interpolate_color(color1, color2, ratio):
    ratio = max(0.0, min(1.0, ratio))
    return tuple(a + (b-a)*ratio for a,b in zip(color1,color2))


def get_temperature_color(temperature):
    if temperature <= TEMPERATURE_COLORS[0][0]:
        return TEMPERATURE_COLORS[0][1]
    if temperature >= TEMPERATURE_COLORS[-1][0]:
        return TEMPERATURE_COLORS[-1][1]
    for (t1,c1),(t2,c2) in zip(TEMPERATURE_COLORS,TEMPERATURE_COLORS[1:]):
        if t1 <= temperature <= t2:
            return interpolate_color(c1,c2,(temperature-t1)/(t2-t1))
    return TEMPERATURE_COLORS[-1][1]


def get_distance_brightness(distance):
    if distance is None or distance <= 0 or distance > DETECTION_DISTANCE:
        return None
    ratio = 1.0 - distance / DETECTION_DISTANCE
    return MIN_ACTIVE_BRIGHTNESS + ratio * (MAX_ACTIVE_BRIGHTNESS - MIN_ACTIVE_BRIGHTNESS)


def main():
    temperature_sensor = light_sensor = distance_sensor = led = None
    try:
        print("Initializing lighting system...")
        temperature_sensor = TemperatureSensor()
        print("Temperature sensor ready")
        light_sensor = LightSensor()
        print("Light sensor ready")
        distance_sensor = DistanceSensor()
        print("Distance sensor ready")
        led = LEDController()
        print("LED controller ready")
        if SIMULATION_MODE:
            print("Running in SIMULATION MODE")
        temperature = temperature_sensor.read_temperature()
        if temperature is None:
            temperature = 23.0
        lux = light_sensor.read_lux()
        default_brightness = get_default_brightness(lux)
        last_detection = None
        last_active_brightness = 0
        last_temperature_read = last_light_read = previous_time = time.monotonic()
        last_print = 0
        print("Lighting system running")
        print("Detection range: {} cm".format(DETECTION_DISTANCE))
        print("Inactivity timeout: {} seconds".format(INACTIVITY_TIMEOUT))
        print("Press Ctrl+C to stop")
        while True:
            now = time.monotonic()
            # Sample environmental sensors on independent schedules.
            if now - last_temperature_read >= 2:
                reading = temperature_sensor.read_temperature()
                if reading is not None:
                    temperature = reading
                last_temperature_read = now
            if now - last_light_read >= 1:
                lux = light_sensor.read_lux()
                default_brightness = get_default_brightness(lux)
                last_light_read = now
            distance = distance_sensor.read_distance()
            now = time.monotonic()
            elapsed = now - previous_time
            previous_time = now
            active_brightness = get_distance_brightness(distance)
            # ACTIVE, HOLD, IDLE state logic.
            if active_brightness is not None:
                last_detection = now
                last_active_brightness = active_brightness
                target_brightness = max(default_brightness, active_brightness)
                status = "ACTIVE"
            elif last_detection is not None and now-last_detection < INACTIVITY_TIMEOUT:
                target_brightness = max(default_brightness, last_active_brightness)
                status = "HOLD {:.1f}s".format(INACTIVITY_TIMEOUT-(now-last_detection))
            else:
                target_brightness = default_brightness
                status = "IDLE"
            current_color = led.update_color(get_temperature_color(temperature), elapsed)
            current_brightness = led.update_brightness(target_brightness, elapsed)
            led.set_color(current_color, current_brightness)
            if now-last_print >= 1:
                distance_text = "Unavailable" if distance is None else "{:.1f} cm".format(distance)
                print("Temp: {:.1f} C | Light: {:.1f} lux | Distance: {}".format(temperature,lux,distance_text))
                print("Default: {:.1f}% | Target: {:.1f}% | Current: {:.1f}%".format(default_brightness,target_brightness,current_brightness))
                print("RGB: {} | Status: {}".format(current_color,status))
                print("-"*60)
                last_print = now
            time.sleep(LOOP_DELAY)
    except KeyboardInterrupt:
        print("Stopping lighting system...")
    finally:
        if led is not None:
            led.close()
        if temperature_sensor is not None:
            temperature_sensor.close()
        if light_sensor is not None:
            light_sensor.close()
        print("Lighting system stopped")


if __name__ == "__main__":
    main()
