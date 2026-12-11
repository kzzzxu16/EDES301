# EDES 301 Project 02 — Etch-a-Sketch carrier

Kathy Xu · Rev 1A · December 7, 2026

This carrier connects an original PocketBeagle to the Adafruit #1770 2.8-inch SPI display. Two knobs set the cursor axes. Reset and Color are active-low buttons, and three GPIO-driven LEDs indicate red, green, and blue. A side-facing USB-A receptacle provides host expansion.

## Project files

- Open `hardware/EtchASketch.kicad_pro` in KiCad 10. The project-local symbol and footprint tables use relative paths.
- `EtchASketch-schematic.pdf` is the printable A4 schematic.
- `docs/` includes the mechanical drawing and top and mirrored bottom PCB views.
- `BOM.csv` lists the designators and proposed manufacturer parts. The through-hole controls, connectors, and modules can be fitted by hand.
- `MFG/` contains the four copper, solder mask, paste, silkscreen, and outline Gerbers, separate plated and nonplated Excellon drill files, and the surface-mount positions in millimeters.

## Electrical design

| Function | PocketBeagle connection |
| --- | --- |
| Display SPI | CS P1.06, CLK P1.08, MISO P1.10, MOSI P1.12, D/C P1.04 |
| Display power | P1.24 VOUT, shared digital ground |
| Knobs | X P1.19 and Y P1.21, reference P1.18 and analog return P1.17 |
| Buttons | Reset P2.10 and Color P2.17, with 10 kΩ pull-ups to 3.3 V |
| Indicators | Red P2.19, green P2.20, and blue P2.22, each with a 1 kΩ series resistor |
| USB host | D− P1.09, D+ P1.11, ID P1.13 tied low, VBUS sense P1.05 |

P1.03 enables the TPS2051C current-limited USB power switch, powered from the PocketBeagle USB input rail on P1.07. The USB branch has an input bypass capacitor and a local 150 µF output capacitor. Configure the display jumpers for SPI and use the breakout’s onboard display reset. Touch and microSD are outside the supplied design.

The PowerPoint retains the course system diagram. Rev 1A powers the Adafruit breakout from the PocketBeagle's 5 V output, uses 10 kΩ button pull-ups, and adds series resistors for the LEDs.

## Mechanical and layout

The board is 101.60 × 95.25 mm (4.00 × 3.75 in). The display, knobs, switches, and LEDs face forward. The PocketBeagle and USB receptacle are on the rear. The layout includes four carrier mounting holes and three non-collinear fiducials on each side. The display's header and standoffs attach the raised module. Check actual standoff height, pin-tail clearance, and mating connector access before assembly.

Signal routing uses 10 mil trace and clearance. Power uses 15 mil trace and clearance. Through vias use a 12 mil drill and a 24 mil outer diameter. The stack is F.Cu, In1.Cu ground, In2.Cu routing, and B.Cu. The USB data pair stays on F.Cu above the internal ground reference. Confirm the fabricator's stackup and the pair impedance before ordering a high-speed USB build. The board has undergone CAD checks. Hardware bring-up and fit checks remain to be done.

## Project library devices

- `Adafruit_1770_SPI` — custom SPI breakout symbol and carrier footprint with JP2 pads and four mounting holes, based on the vendor board geometry.
- `PocketBeagle_Carrier` — course-specific symbol for the used P1/P2 connections, paired with the project-local copy of KiCad's PocketBeagle footprint.
- `TPS2051C` — USB power switch symbol and project-local SOT-23-5 footprint with 0.55 mm lands.

## References

- [BeagleBoard PocketBeagle connectors](https://docs.beagleboard.org/boards/pocketbeagle/ch07.html)
- [Adafruit 2.8-inch TFT breakout Eagle CAD](https://github.com/adafruit/2.8-TFT-Breakout-PCB)
- [Adafruit TFT breakout SPI pinout](https://learn.adafruit.com/adafruit-2-8-and-3-2-color-tft-touchscreen-breakout-v2/pinouts)
- [Texas Instruments TPS2051C datasheet](https://www.ti.com/product/TPS2051C)
- [KiCad library license](https://www.kicad.org/libraries/license/)
