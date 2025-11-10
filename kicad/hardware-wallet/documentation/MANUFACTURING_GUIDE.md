# Manufacturing & Assembly Guide

## Overview

This document provides guidance for PCB manufacturing, assembly, testing, and quality assurance of the Hardware Wallet device.

## PCB Manufacturing Specifications

### Layer Stackup

```
Layer 1:    Top Copper (Signal)               35µm
Prepreg:    Dielectric #1                     0.23mm (FR-4)
Layer 2:    Inner Copper (Ground Plane)      35µm
Prepreg:    Dielectric #2                     0.09mm (FR-4)
Layer 3:    Inner Copper (Power Plane)       35µm
Core:       Dielectric #3                     0.23mm (FR-4)
Layer 4:    Bottom Copper (Signal)            35µm

Total Thickness: 1.6mm ± 0.1mm
```

### Copper Weight & Impedance

- **Copper Weight**: 1 oz/ft² = 35µm (standard)
- **USB Differential Pair Impedance**: 90Ω ±10%
  - Trace width: 0.15mm (6mil)
  - Trace spacing: 0.15mm (6mil)
  - Distance to reference plane: ~0.2mm (8mil)

### Trace Width & Clearance

| Signal Type | Min Width | Min Clearance | Purpose |
|------------|-----------|---------------|---------|
| Signal | 0.15mm | 0.15mm | General routing |
| USB Diff Pair | 0.15mm | 0.15mm | Impedance controlled |
| Power (VDD) | 0.25mm | 0.20mm | Current distribution |
| Ground | 0.25mm | 0.20mm | Return path |
| Test Points | Via 0.3mm | — | Manufacturing test |

### Via Specifications

| Via Type | Hole Dia | Pad Dia | Aspect Ratio | Usage |
|----------|----------|---------|-------------|-------|
| Signal Via | 0.3mm | 0.6mm | 1:2 | Interconnect layers |
| Thermal Via | 0.25mm | 0.5mm | 1:3 | MCU thermal management |
| Via-in-Pad | Via-fill | 1.27mm | Custom | Test points |

### Via Array Under BGA (MCU)

**Recommended configuration:**
- 8×8 array of thermal vias
- 0.25mm hole diameter
- Connected to ground plane (Layer 2)
- Improves thermal dissipation and return path

### Surface Finish

- **Type**: HASL (Hot Air Solder Leveling) or ENIG
- **HASL**: Cost-effective, standard
- **ENIG**: Better for fine-pitch components (if BGA used)
- **Thickness**: 0.5-25µm (follows IPC-A-610 Class 2)

### Solder Mask

- **Color**: Green (standard)
- **Type**: Liquid Photopolymer (LPI)
- **Thickness**: 10-25µm
- **Test Point Openings**: +0.05mm larger than pad
- **Via Plugging**: Not required for this design

### Silkscreen

- **Color**: White (opposite to mask color)
- **Font Size**: Minimum 0.5mm height for legibility
- **Content**:
  - Component designators (R1, U1, etc.)
  - Polarity markers (+ for capacitors)
  - Test point labels (TP1, TP2, etc.)
  - Version number
  - Manufacturer mark

### Edge Connector / Castellations

- **None used in this design** (simple rectangular edge)
- **Edge cutout**: 0.5mm minimum from traces
- **Fiducials**: Add 3x corner fiducials (Ø1mm) for assembly

### Fiducial Marks

**Recommendation: Add 3 fiducials**

- **Location**: One corner of board + opposite two corners
- **Diameter**: 1mm pad (no solder mask opening)
- **Purpose**: Automatic optical inspection (AOI) alignment

## Component Assembly

### PCB Assembly Flow

```
1. Solder Paste Application (stencil printing)
   ↓
2. Component Pick-and-Place (automated)
   ↓
3. Visual Inspection (optical)
   ↓
4. Reflow Soldering (oven profile)
   ↓
5. Cleaning (optional, water-based)
   ↓
6. Underfill/Potting (optional for robustness)
   ↓
7. Functional Test (electrical)
   ↓
8. Programming (firmware & security provisioning)
```

### Reflow Profile

**Recommended Profile (Lead-Free, SAC305):**

```
Temperature (°C)
    260 │     ┌─────┐
        │    ╱       ╲
    240 │   ╱         ╲      Thermal Soak Zone
        │  ╱           ╲    (150-200°C, 45-90s)
    220 │ ╱             ╲
        │╱               ╲
    200 │                 ╲   Reflow Zone
        │                  ╲ (>245°C for 10-30s)
    180 │                   ╲
        │                    ╱  Cooling
    150 │                   ╱   Zone
        │                  ╱
        └──────────────────────────── Time (s)
        0     60    120   180   240
```

**Key Parameters:**
- Preheat: 150-200°C for 60-90 seconds
- Thermal soak: 180-200°C for 45-90 seconds
- Peak temperature: >245°C for 10-30 seconds (not exceeding 260°C)
- Cooling rate: <6°C/second (natural cooling acceptable)

### Paste Application

- **Stencil Thickness**: 0.125mm (5mil) for 0603 components
- **Solder Paste Type**: SAC305 (tin-silver-copper), no-clean
- **Paste Volume**: ~0.1mm³ per 0603 pad
- **Print Speed**: 25-50mm/second (adjust for paste consistency)

### BGA Component Handling (if BGA selected)

**MCU Package Options:**
1. **LQFP176**: Better for prototyping, easier hand assembly
2. **BGA208**: Better for mass production, faster assembly

**If BGA selected:**
- Ball diameter: 0.76mm (30mil)
- Ball composition: SAC305
- Underfill required for mechanical robustness
- X-ray inspection recommended (hidden solder joints)

### Hand Assembly Alternative (Prototyping)

For initial prototypes, all 0603 passives can be hand-soldered:

**Equipment needed:**
- Soldering iron (25-40W, 1mm tip)
- Desoldering braid or pump
- Magnifying glass (2-3x)
- Steady hand! (optional: helping hands/PCB holder)

**Assembly sequence:**
1. Solder decoupling capacitors first (small, less critical)
2. Solder resistors (similar to capacitors)
3. Solder crystals and test points
4. Solder connectors (USB, Debug)
5. Solder MCU (if LQFP package)
6. Solder SE050 (24-pin LQFP)
7. Solder LDO and display connector

**Estimated time:** 2-3 hours for one prototype board

## Electrical Testing & Validation

### Pre-Functional Tests

1. **Continuity Test** (Ohmmeter)
   - Check VBUS to VDD_3V3 through LDO
   - Check GND connections (all should be <1Ω)
   - Verify no shorts between power planes

2. **Leakage Test** (Continuity with 5V/1A limit)
   - Apply 5V to VBUS, measure leakage current
   - Should be <100mA idle (before firmware load)
   - Check for short-circuit indication

3. **Power Supply Test**
   - Apply 5V to USB connector
   - Measure VDD_3V3 voltage: Should be 3.3V ± 0.1V
   - Load test: Supply 100mA load, re-measure (should stay within spec)

### Functional Tests (with Firmware)

1. **Bootloader Verification**
   - Connect SWD debugger (ST-Link or similar)
   - Read memory: Should show bootloader signature
   - Verify flash erased or contains valid code

2. **MCU Clock Verification**
   - Internal oscillator: 8MHz (check with frequency counter on MCLK)
   - LSE crystal: 32.768kHz (can't easily measure without test point)

3. **I2C SE050 Detection**
   - Scan I2C bus: Should detect SE050 at 0x48
   - Read ID register: Should return valid SE050 signature (0xC0...)

4. **SPI Display Test**
   - Toggle SPI_DC line at 1kHz
   - Display should respond (blank or show test pattern)

5. **GPIO Button Test**
   - Press Button S1, read GPIO state (should go from high to low)
   - Release button, state returns to high
   - Repeat for Button S2

6. **Tamper Switch Test**
   - Open/close shell switch
   - MCU interrupt should fire
   - Firmware should log event or change status LED

### Debug Interface Verification

```
Using ST-Link V2 or similar:

1. Connect 10-pin SWD connector to debugger
2. In STM32CubeProgrammer:
   - Connect → Should detect STM32U5 device
   - Read MCU info → Verify part number and revision
   - Read flash → Should show bootloader or application code
   
3. Optional: Test SWO (printf debugging)
   - Connect to UART terminal at 115200 baud
   - Should see debug messages from firmware
```

## Manufacturing Test Points

### Recommended Test Pad Locations

| TP | Signal | Voltage | Purpose | Location |
|----|--------|---------|---------|----------|
| TP1 | VBUS_5V | 5.0V | Raw USB input | Near connector |
| TP2 | VDD_3V3 | 3.3V | Main power | Near LDO output |
| TP3 | GND | 0V | Ground reference | Near connector |
| TP4 | USB_DP | ~0.5V | USB data+ line | Near ESD |
| TP5 | SWDIO | 0-3.3V | Debug data | Near MCU |
| TP6 | SWDCLK | 0-3.3V | Debug clock | Near MCU |

### Via-in-Pad Design

- **Pad Size**: 1.27mm × 1.27mm square
- **Via**: 0.3mm hole (0.6mm pad diameter, filled)
- **Solder Mask**: Removed (pad exposed for soldering)
- **Finish**: HASL compatible (no special treatment needed)

## Quality Assurance Checklist

### Pre-Assembly Inspection

- [ ] PCB dimensions verified (measure with calipers)
- [ ] All layers present (visual inspection for 4-layer stackup)
- [ ] No missing vias under MCU (visual or via scanner)
- [ ] Silkscreen readable and correct
- [ ] Fiducials present and aligned

### Post-Reflow Inspection

- [ ] No solder bridges between pads
- [ ] All solder joints smooth and shiny
- [ ] No tombstoning (0603 components standing on end)
- [ ] No missing components (visual check)
- [ ] No visible cracks or defects

### Functional Testing

- [ ] Power supply voltage stable
- [ ] MCU responds to debugger
- [ ] SE050 I2C communication verified
- [ ] Display SPI interface responds
- [ ] All GPIO pins toggle correctly
- [ ] Tamper detection functional
- [ ] USB enumeration successful (if firmware loaded)

## Failure Analysis

### Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| No power output from LDO | Input disconnected or shorted | Check USB connector pin alignment |
| MCU not detected by debugger | NRST held low or no power | Verify 100nF cap on NRST, check VDD_3V3 |
| I2C SE050 not found | Pull-up resistor missing/failed | Verify 4.7kΩ resistors, check continuity |
| Display doesn't respond | SPI wiring incorrect | Verify CLK/MOSI/DC connections |
| Button presses not detected | Debounce cap missing | Check 100nF capacitors, verify pull-ups |
| Tamper switch always triggered | Switch wired backwards | Reverse wiring or debounce cap |

## Post-Manufacturing Firmware Provisioning

### Secure Element Programming

**For NXP SE050:**
```
1. Connect to MCU via I2C
2. Run SE050 initialization script
3. Generate and inject initial key pairs (ED25519, P-256, etc.)
4. Set up tamper detection thresholds
5. Lock configuration (make read-only)
```

**Tool:** NXP SE050 configuration utility (provided with SDK)

### Firmware Burn & Verification

```
Using ST-Link:

1. stm32programmer.py --connect SWD --erase BANK1
2. stm32programmer.py --connect SWD --program bootloader.bin --address 0x0
3. stm32programmer.py --connect SWD --verify --address 0x0
4. Reset MCU and observe bootloader status LED
```

### Test Report Generation

For each manufactured unit, generate:
- Electrical test report (continuity, leakage, voltage)
- Firmware version hash
- SE050 key generation log
- Functional test results
- Serial number (for tracking)

## Batch Production Scaling

### Volume-Specific Recommendations

| Volume | Assembly | Cost/Unit | Notes |
|--------|----------|-----------|-------|
| 1-10 units | Hand assembly | $26.50 | Prototyping, R&D |
| 10-100 units | Small CM (pick-and-place + manual reflow) | $18.00 | Initial production |
| 100-1k units | Mid-tier CM (full automation) | $12.00 | Volume production |
| 1k+ units | Large CM (high-speed) | $8.00 | Mass production |

### Contract Manufacturer Selection

**Recommended CMs (with KiCad/Gerber support):**
- JLCPCB (low-cost, fast turnaround, China)
- PCBWay (good quality, worldwide shipping)
- Elecrow (reliable, small batch friendly)
- LocalCMs (fastest lead time, higher cost)

**Due diligence checklist:**
- [ ] Confirm 4-layer capability
- [ ] Verify lead-free SAC305 support
- [ ] Ask about BGA capability (if applicable)
- [ ] Confirm DFM (Design for Manufacturing) check included
- [ ] Request sample before full production run

---

## References

- IPC-A-610 (Acceptability of Electronic Assemblies)
- IPC-J-STD-001 (Soldering)
- ANSI/EIA-481 (Component Part Orientation Standards)

---

**Last Updated:** 2024-01-15
**Status:** Manufacturing Specification v1.0
