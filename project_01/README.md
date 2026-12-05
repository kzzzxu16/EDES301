# Responsive Outdoor Circulation Lighting

**EDES 301 — Project 01 | Fall 2026**  
**Author:** Kathy Xu

## Overview

This project explores a responsive lighting module for architectural circulation paths. A PocketBeagle uses ambient light, temperature, and pedestrian proximity to adjust the brightness and color of a WS2812B addressable LED strip. The prototype implements a single lighting module that could be replicated along a path.

## Software build instructions

The prototype used the original PocketBeagle with the course's Debian Linux / Cloud9 environment and Python 3.7. No compilation of the project files is required. The temperature and light sensors use the Linux I2C device interface through Python's standard library. The distance sensor uses the bundled Adafruit VL53L0X and I2CDevice drivers, with a compatibility class for the PocketBeagle's Linux I2C interface. The LEDs use Adafruit_BBIO.SPI.

1. Copy this entire `project_01` directory to the PocketBeagle, preserving the subdirectory structure.
2. Ensure the course image provides Python 3, Adafruit_BBIO, Adafruit Blinka (including its generic Linux I2C implementation), Adafruit PureIO and the `micropython` compatibility module. These dependencies were available on the original course image. From inside the project directory, check them from a terminal:

   ```bash
   python3 -c "from Adafruit_BBIO.SPI import SPI; from adafruit_blinka.microcontroller.generic_linux.i2c import I2C; from micropython import const; import adafruit_vl53l0x; print('Ready')"
   ```

3. Confirm the I2C bus and SPI device are available:

   ```bash
   i2cdetect -l
   sudo i2cdetect -r -y 2 0x23 0x38
   ls /dev/spidev*
   sudo config-pin P1_12 spi
   ```

   Expected I2C addresses: BH1750 (`0x23`), VL53L0X (`0x29`), AHT10 (`0x38`). The prototype used I2C bus 2 and SPI device 0.0. Check these mappings if using a different OS image.

4. Verify the physical wiring and supply voltages before powering the LED strip. The sensors use 3.3 V. The LED strip requires a suitable separate 5 V supply and a common ground with the PocketBeagle. The prototype used an HW-221 logic level shifter. Keep the 3.3 V and 5 V positive rails separate. Do not increase the LED output limit without checking power capacity.

## Software operation instructions

Run the controller from the project directory:

```bash
sudo config-pin P1_12 spi
sudo python3 main.py
```

The terminal displays temperature, ambient light, distance, target and current brightness, RGB color, and system state. Press Ctrl+C to stop the controller and send the LED off command. Disconnect power before changing wiring.

### Lighting behavior

- **Ambient light:** Default brightness changes continuously from 40% at 0 lux to 10% at 100 lux or above.
- **Temperature:** Color interpolates between winter blue (15°C), cool white (20°C), golden amber (25°C), and summer orange (30°C), with endpoint clamping and temporal smoothing.
- **Proximity:** Within the 60 cm detection range, active brightness increases continuously from 40% at 60 cm toward 100% at zero distance. Zero or invalid readings are ignored. Active brightness never falls below the environmental default.
- **Inactivity:** After five seconds without a valid in-range detection, the light fades back to the current environmental default. Before that, it holds its last active brightness target.
- **Error handling:** Distance sensor I/O errors trigger up to three read attempts. A failed measurement is treated as unavailable instead of terminating the main loop. This does not repair persistent hardware faults.

| Distance | Active brightness target |
|---|---|
| 0–15 cm (valid positive readings) | 85–100% |
| 15–30 cm | 70–85% |
| 30–45 cm | 55–70% |
| 45–60 cm | 40–55% |
| Beyond 60 cm | Environmental default after five-second hold |

Configuration values are grouped near the top of `main.py`. The recovered configuration uses `NUM_LEDS = 30` (verify the physical count), `MAX_LED_OUTPUT = 0.1` (10% physical output cap), `FADE_SPEED = 40.0` percentage points per second, and `COLOR_TRANSITION_TIME = 1.0` second. The brightness percentages above are logical targets before the output cap. The supplied configuration sets `SIMULATION_MODE = False` and enables SPI output. Set it to `True` to disable SPI output while continuing to read the physical sensors.

## Individual component tests

Run each separately and press Ctrl+C to stop a continuous test before starting the next one.

| File | Command | Expected behavior |
|---|---|---|
| `test_temperature.py` | `sudo python3 test_temperature.py` | Temperature readings in Celsius |
| `test_light.py` | `sudo python3 test_light.py` | Ambient light readings in lux |
| `test_distance.py` | `sudo python3 test_distance.py` | Distance readings in centimeters |
| `test_spi.py` | `sudo python3 test_spi.py` | SPI software transmission test; exits automatically |
| `test_led.py` | `sudo python3 test_led.py` | Red, green, blue, white and off sequence |

Configure P1_12 in SPI mode before the two SPI tests. The LED driver uses 3.2 MHz SPI, four-bit encoding, GRB channel order, reset padding and duplicate frames. The LED test limits output to 10%.

## Software organization

`main.py` contains the `TemperatureSensor`, `LightSensor`, `DistanceSensor`, `PocketBeagleI2C` and `LEDController` classes, lighting interpolation functions, and the main control loop. Individual test scripts isolate component behavior. The bundled third-party driver files are preserved unchanged.

## Physical build and demonstration

Hackster project page: **[Insert published Hackster.io project URL here]**

The physical assembly instructions, component list, photographs, and demonstration video belong on the Hackster project page.

## Recovery note

The implementation and test scripts in this repository were reconstructed from the project development conversation after the PocketBeagle was returned. They preserve the documented final behavior and the distance sensor retry modification. The two Adafruit driver files are the original recovered copies. The reconstructed scripts have not been rerun on the physical prototype; the final LED count, any unrecorded local edits, and exact dependency versions could not be recovered. The demonstration video documents the original working prototype.

## Third-party software

- `adafruit_vl53l0x.py`: Tony DiCola for Adafruit Industries, MIT license. [Upstream repository](https://github.com/adafruit/Adafruit_CircuitPython_VL53L0X).
- `adafruit_bus_device/i2c_device.py`: Scott Shawcroft for Adafruit Industries, MIT license. [Upstream repository](https://github.com/adafruit/Adafruit_CircuitPython_BusDevice).

Original copyright notices are retained. See `THIRD_PARTY_LICENSES.txt`.
