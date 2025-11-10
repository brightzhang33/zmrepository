# Design Notes & Technical Decisions

## Overview

This document outlines the key technical decisions, rationale, and considerations for the Hardware Wallet KiCad design.

## Component Selection Rationale

### 1. Microcontroller: STM32U5 Series

**Why STM32U5?**
- Ultra-low power: 70µA in stop mode (industry-leading)
- Hardware security features built-in
- 8-16MHz on-chip oscillator (no HSE required initially)
- Full USB 2.0 Full-Speed device support
- Cortex-M33 with optional M4 co-processor
- Rich GPIO/peripheral support
- Excellent debugger support (SWD only)

**Alternatives Considered:**
- STM32L5: Slightly lower power, less security features
- STM32H735: Higher performance, higher power draw
- RISC-V (ESP32-C6): Wireless capable, more power-hungry

**Decision:** STM32U5 balances power, security, and feature set

### 2. Secure Element: NXP SE050 vs. ATECC608B

| Feature | SE050 | ATECC608B |
|---------|-------|-----------|
| Algorithm Support | ECC, AES, RSA | ECC only |
| Tamper Detection | GPIO outputs | No |
| Interface | I2C, SPI | I2C, SPI |
| Size | 24-pin LQFP | 8-pin SOIC |
| Cost | ~$8-12 | ~$1-2 |
| Supply: | ST/NXP Direct | Microchip |
| Use Case | Full-featured wallet | Cost-optimized |

**Decision:** SE050 for primary design (more features), ATECC608B as cost alternative

**Justification:**
- Tamper GPIO on SE050 provides built-in security monitoring
- RSA support future-proofs for larger key sizes
- Widely adopted in modern secure applications
- ATECC608B footprint can be adapted if needed later

### 3. Display: 1.3" SPI OLED

**Why OLED?**
- Superior contrast and response time
- Low power consumption
- Excellent for showing private keys / confirmation screens
- Many display modules available at <$2 cost
- Simple 4-wire SPI interface

**Alternatives Considered:**
- E-Ink Display: Lower power but slow refresh rate (not suitable for wallet interaction)
- LCD with ILI9341: Higher power, more complex interface
- Segmented LCD: Too limited resolution

**Decision:** 1.3" SPI OLED is best balance of power, cost, and functionality

### 4. Battery Charging: Optional Components (U5, U6)

**MCP73831 Charging IC vs. BQ24074:**

| Feature | MCP73831 | BQ24074 |
|---------|----------|---------|
| Topology | Linear | Linear |
| Max Current | 500mA | 1.5A |
| Power-Path | No | Yes |
| Complexity | Simple | More complex |
| Use Case | Light charging | Fast charging |

**Decision:** MCP73831 for initial design (simpler), upgrade to BQ24074 if fast charging needed

**Note:** Battery support is optional; USB-only design is fully functional

## Power Supply Architecture

### Single LDO vs. Multiple Regulators

**Decision: Single LDO (MCP1703 or LP5912)**

**Rationale:**
- Simplifies power sequencing
- All VDD pins rise simultaneously → no race conditions
- Reduces component count and BOM cost
- Sufficient current capacity (>300mA) for all components
- Low quiescent current in sleep mode

**Alternative Rejected:** Separate LDOs for analog/digital
- MCU has internal VDDA filter, external filtering via ferrite bead sufficient
- Adds complexity without significant benefit for this application

### Decoupling Strategy

All ICs follow standard practice:
- 100nF ceramic (X7R) at power pins (self-resonant ~1MHz)
- 10µF ceramic (X5R) at supply input/output (bulk storage)
- Ferrite bead (optional) on analog supply for isolation

**Thermal consideration:** At 300mA output, LDO dissipates ~0.5W (negligible)

## USB Interface Design

### UFP (Device Mode) Only

**Decision: UFP-only, no USB Host capability**

**Rationale:**
- Wallet is always a peripheral device
- Host mode adds complexity and power draw
- UFP mode requires only 5.1kΩ CC pull-downs (no power negotiation)
- Simplifies firmware significantly

**Note:** No USB Power Delivery (PD) support needed

### ESD Protection Strategy

```
USB_DP → [ESD Diode Array] → MCU USB_DP
USB_DM → [USBLC6-2SC6]   → MCU USB_DM
VBUS   → [TVS Diode]      → (optional secondary protection)
```

**Why USBLC6-2SC6?**
- Integrated 6-channel diode array
- Common pin ties all grounds together
- Clamp voltage ~5.5V
- <5pF capacitance (minimal signal degradation)
- Cost-effective (~$0.40)

**EMI Mitigation:**
- Common-mode choke on D+/D- reduces edge rate
- Ferrite bead on VBUS filtering high-frequency noise

## I2C Bus Design for Secure Element

### Pull-up Resistor Selection

**4.7kΩ chosen for SE050**

**Calculation:**
- MCU IOH (output low): ~0V
- IOL (output high): VDD (3.3V via pull-up)
- I2C rise time: τ = R × C
- With 4.7kΩ and ~100pF line cap: τ ≈ 0.47µs (acceptable for 400kHz)

**Alternative:**
- 10kΩ: Slower rise time, but acceptable
- 2.2kΩ: Faster rise time, higher current draw (unnecessary)

**Decision:** 4.7kΩ is industry standard, provides margin

### Trace Length Constraint

**<20cm recommended** for I2C bus
- Reduces capacitance
- Minimizes reflections
- Improves noise immunity

*In practice, this is easy to meet on a small wallet PCB*

## SPI Display Interface

### Clock Speed

**1-10MHz typical**, depends on display driver

**Factors considered:**
- STM32U5 SPI speed: Up to 50MHz capability
- OLED display refresh: 60Hz typical
- Data volume: 128×64 pixels × 8 bits = 65,536 bits per refresh
- Bandwidth needed: 65K × 60Hz = 3.9Mbps
- **Recommended: 5MHz** (1.3x headroom)

### DC (Data/Command) Line

**Separate GPIO output required**
- Toggles between command and data modes
- Not a strict SPI line; purely GPIO
- Can be any GPIO port

### Display Reset

**Two options implemented:**
1. Connect to MCU GPIO (easier to toggle reset in firmware)
2. Connect to VDD (auto-reset on power-up)

**Decision:** Option 1 (GPIO reset) for flexibility

## Button Debouncing

### Hardware vs. Software

**Hardware debouncing used:**
- 100nF capacitor in parallel with switch
- 10kΩ pull-up resistor forms RC filter
- τ = 10kΩ × 100nF = 1ms time constant
- Contact bounce settled within 5ms

**Software debouncing on top:**
- Read GPIO multiple times with 20ms delay
- Confirm stable state → register press

**Rationale:** Hardware debouncing reduces firmware overhead

### Button Circuit

```
        VDD_3V3
            │
          10kΩ
            │
Button ─┬───┤ MCU GPIO
        │
       100nF
        │
       GND
```

This is standard smartphone button design.

## Tamper Detection Implementation

### Primary: Shell Switch

**Normally open contact:**
- Closed when case is sealed
- Opens when case removed
- Triggers MCU interrupt

**Why not guard traces?**
- Guard traces are complex to implement
- Shell switch is simpler, more reliable
- Provides immediate feedback

**Interrupt Response (Firmware):**
1. Disable all cryptographic operations
2. Clear key material from RAM (optional)
3. Set error flag
4. Trigger watchdog reset or safe mode

### Secondary: SE050 Built-in Tamper (Optional)

SE050 GPIO1 can be configured to output tamper alert
- Temperature overshoot detection
- Voltage glitch detection
- Clock glitch detection

**Not primary defense**, but adds another layer

## Debug Interface: 10-pin vs. Tag-Connect

### Standard 10-pin Cortex-M

**Advantages:**
- Industry standard
- Compatible with all debuggers (ST-Link, J-Link, Segger, etc.)
- Easy to use for prototyping

**Disadvantages:**
- Takes up PCB space
- Connector cost (~$0.80)

### Tag-Connect (TC2050)

**Advantages:**
- Very compact pogo connector
- No socket component needed
- Lower overall cost

**Disadvantages:**
- Requires pogo adapter (one-time investment)
- Less convenient for frequent debugging

**Decision:** Include 10-pin connector for initial design
- Tag-Connect can be added in production variant
- Both can coexist on PCB (parallel connection)

## PCB Layer Stack

### Proposed 4-Layer Stack

```
Layer 1: Signal (top) - Components, traces
Layer 2: Ground Plane (full coverage)
Layer 3: Power Plane (VDD_3V3)
Layer 4: Signal (bottom) - Traces
```

**Why 4-layer?**
- Ground plane (Layer 2) provides return path for all signals
- Power plane (Layer 3) minimizes voltage drop
- EMI/EMC performance
- Thermal management (MCU vias to ground plane)
- Cost effective (< $0.50 per board at scale)

**Alternative 2-layer rejected:**
- Difficult to maintain impedance
- Crosstalk and EMI issues
- Poor thermal performance

## Manufacturing Considerations

### Test Points

**Recommended test points:**
1. SWDIO, SWDCLK, NRST (debug interface)
2. VBUS_5V (before regulator)
3. VDD_3V3 (after regulator)
4. USB_DP, USB_DM (after ESD)
5. GND (multiple locations)

**Via-in-pad design:**
- 1.27mm × 1.27mm pads
- Allows solder-able points without extra holes
- Reduces PCB real estate

### Solder Mask Considerations

- All test points: Mask opening slightly larger than pad
- BGD ball pads: Avoid mask completely (solder directly)
- Small traces: 0.15mm clearance minimum

### Assembly Notes

- MCU (U2): BGA or LQFP - decide based on volume
  - BGA: Faster placement, reflow-friendly
  - LQFP: Easier hand assembly, better for prototypes
- All passives: 0603 package (hand-solderable)
- No 0402 or smaller (difficult for manual assembly)

## Future Expansion Capability

### Wireless Support (Not Implemented)

If BLE/WiFi needed later:
- Reserve PCB area (minimum 15mm × 15mm)
- Design separate antenna (external or PCB-integrated)
- Dedicated RF power supply with heavy filtering
- Consider integrated module (nRF5340, DA14695, etc.)

### External Flash Storage (Not Implemented)

QSPI Flash options:
- Winbond W25Q64 (8MB)
- GigaDevice GD25Q64 (8MB)
- Quad-SPI interface (4-bit data + clock)

**Not included in initial design:**
- Firmware fits in MCU flash
- External flash adds cost without benefit initially
- Can be added in future revision

### Additional Sensors (Not Implemented)

Possible future additions:
- Accelerometer (tamper detection via motion)
- Temperature sensor (power budget monitoring)
- Light sensor (display backlight control)

## Cost Estimation (100-unit production)

| Component | Qty | Unit Cost | Total |
|-----------|-----|-----------|-------|
| MCU (STM32U5) | 1 | $10 | $10 |
| SE050 | 1 | $9 | $9 |
| Display | 1 | $2 | $2 |
| LDO Regulator | 1 | $0.50 | $0.50 |
| USB Connector | 1 | $0.30 | $0.30 |
| ESD Diodes | 2 | $0.40 | $0.80 |
| Crystals | 1 | $0.50 | $0.50 |
| Buttons (2x) | 2 | $0.10 | $0.20 |
| Passives (R/C) | 30 | $0.01 | $0.30 |
| PCB (4-layer) | 1 | $2 | $2 |
| Assembly | 1 | $1 | $1 |
| **Total** | | | **$26.50** |

---

## References

- STM32U5 Series Datasheet: https://www.st.com/en/microcontrollers-microprocessors/stm32u5-series.html
- NXP SE050 Reference Manual: https://www.nxp.com/products/security-and-connectivity/secure-authentication-and-encryption/secure-element/se050
- USB Type-C Specification: https://www.usb.org/document-library/usb-type-c
- KiCad PCB Design Guide: https://docs.kicad.org/

---

**Last Updated:** 2024-01-15
**Status:** Initial Design Phase
