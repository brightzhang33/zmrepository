# Hardware Wallet KiCad Project

## Overview

This is a KiCad 8.0 hardware design for an ultra-low-power hardware wallet device. The design is manufacturing-oriented with clear subsystem separation, comprehensive component documentation, and security-focused architecture.

### Key Features

- **Ultra-Low Power Architecture**: STM32U5 MCU with 32.768kHz RTC crystal
- **Secure Element**: NXP SE050 or Microchip ATECC608B for cryptographic operations
- **User Interface**: 1.3" SPI OLED display with 2x debounced user buttons
- **USB-C Connectivity**: UFP (device) mode with comprehensive ESD protection
- **Debug Support**: 10-pin Cortex-M SWD interface or Tag-Connect pogo connector
- **Physical Security**: Tamper detection via shell switch and optional SE050 GPIO
- **Modular Design**: Layered schematics for easy maintenance and review

## Project Structure

```
hardware-wallet/
├── hardware-wallet.kicad_pro        # Main KiCad project file
├── hardware-wallet.kicad_sch        # Root schematic (system overview)
├── schematics/                      # Layered schematic sheets
│   ├── Power_Supply.kicad_sch       # 5V→3.3V LDO + optional battery charging
│   ├── USB_ESD.kicad_sch            # USB-C UFP mode + ESD protection
│   ├── MCU_Core.kicad_sch           # STM32U5 MCU core circuit
│   ├── Secure_Element.kicad_sch     # NXP SE050 or ATECC608B I2C interface
│   ├── Display_Input.kicad_sch      # OLED + buttons + optional buzzer
│   ├── SWD_Debug.kicad_sch          # Debug connector + test points
│   └── Tamper_Detection.kicad_sch   # Shell switch tamper circuit
├── symbols/                         # Custom symbol library (placeholder)
├── footprints/                      # Custom footprint library (placeholder)
├── pcb/                             # PCB layout files (placeholder)
│   └── hardware-wallet.kicad_pcb    # PCB file (to be created)
└── documentation/
    ├── BOM.csv                      # Bill of Materials (detailed)
    └── README.md                    # This file

```

## System Architecture

### Block Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    HARDWARE WALLET DEVICE                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐  │
│  │   USB-C      │      │   Display    │      │   Buttons    │  │
│  │   Connector  │      │   OLED 1.3"  │      │   (2x SMD)   │  │
│  │   +ESD       │      │   SPI        │      │   Debounced  │  │
│  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘  │
│         │                     │                     │           │
│         ▼                     ▼                     ▼           │
│  ┌─────────────────────────────────────────────────────┐      │
│  │  3.3V Regulator (LDO)                             │      │
│  │  - Input: 5V USB or Battery                      │      │
│  │  - Output: 3.3V @ >300mA                         │      │
│  └─────────────────────────────────────────────────────┘      │
│         │                                            │         │
│         ├─────────────────┬───────────────────────┬──┤         │
│         │                 │                       │  │         │
│         ▼                 ▼                       ▼  ▼         │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │  MCU           │  │  Secure      │  │  Test Points │       │
│  │  STM32U5xx     │  │  Element     │  │  & Debug     │       │
│  │  - RTC/Timer   │  │  SE050 or    │  │  - SWD       │       │
│  │  - USB OTG     │  │  ATECC608B   │  │  - Pogo Pads │       │
│  │  - Crypto HW   │  │  - I2C       │  │  - Test Pads │       │
│  └────────────────┘  │  - ECC/AES   │  └──────────────┘       │
│                      │  - Tamper    │                         │
│                      │    GPIO      │                         │
│                      └──────────────┘                         │
│                                                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ OPTIONAL FEATURES (Battery Variant)                   │  │
│  │ - Li-Ion Battery Charger (MCP73831)                   │  │
│  │ - Battery Protection IC (DW01)                        │  │
│  │ - Power-Path Management                              │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                │
└─────────────────────────────────────────────────────────────────┘
```

## Component Selection

### Microcontroller (U2)

**Primary Choice: STM32U5 Series**

- **Model**: STM32U575xx or STM32U585xx
- **Key Features**:
  - Ultra-low power: ~70µA in stop mode
  - 8-16MHz on-chip oscillator
  - Hardware floating-point unit
  - Tamper detection pins
  - USB 2.0 Full-Speed device
  - 16+ GPIO pins available
- **Package**: LQFP176 (preferred) or BGA208
- **Alternatives**: STM32H735, STM32L562

### Secure Element (U3)

**Option 1: NXP SE050** (Recommended)
- I2C interface (400kHz standard)
- ECC P-256/P-384, AES-128/256, RSA support
- Built-in tamper detection GPIO
- Secure random number generator
- 24-pin LQFP package
- ~$8-12 per unit (volume pricing)

**Option 2: Microchip ATECC608B** (Cost Alternative)
- Simpler I2C/SPI interface
- ECC P-256 only
- Smaller footprint (8-pin SOIC)
- ~$1-2 per unit
- Less feature-rich but suitable for basic wallets

### Display (U4)

**Recommended: 1.3" SPI OLED**

- **Resolution**: 128×64 or 128×96 pixels
- **Interface**: 4-wire SPI (CLK, MOSI, DC, CS)
- **Driver Options**: SH1106, SSD1309, SSD1306
- **Power**: 3.3V, <50mA typical
- **Supply**: Aliexpress/Alibaba (cost-effective)

### USB Connector (J1)

**USB-C Receptacle (UFP Mode)**
- 16-pin SMD type-C connector
- UFP (device/peripheral) mode only
- No PD (Power Delivery) support required
- Examples: 10118194, UPD-0024-08-160A

### Crystals

**LSE (Low-Speed External) - Always Required**
- 32.768 kHz crystal
- Load capacitors: 20pF (matched pair)
- Used for RTC and low-power timers

**HSE (High-Speed External) - Optional**
- 8 MHz or 16 MHz crystal
- Leave unpopulated initially
- Reserve footprint for future upgrades

## Power Management

### USB-Only Variant (Primary)

```
VUSB (5V)
    ↓
[100nF + 10µF Decoupling]
    ↓
[LDO Regulator: MCP1703 or LP5912]
    ↓
VDD_3V3 (3.3V @ >300mA)
    ↓
[100nF + 10µF at each IC supply node]
    ↓
Components (MCU, SE050, Display, etc.)
```

### Optional Battery Variant

```
VUSB (5V) ─┬─ [Ideal Diode or P-FET] ─┬─ LDO → VDD_3V3
           │                            ↓
           │                        [Battery Charger]
           │                        (MCP73831)
           │                            │
           ├─ [Battery] ─ [Protection IC] ─┘
           │                 (DW01)
           │
           └─ [Status Indicator]
```

### Decoupling Strategy

- **At each IC VDD pin**: 100nF ceramic (X7R)
- **At power supply input**: 100nF + 10µF (tantalum or ceramic)
- **VDDA (analog): **100nF + optional ferrite isolation
- **Bulk capacitor**: 10µF ceramic at LDO output

## Interface Connections

### I2C Bus (Secure Element)

- **Master**: STM32U5 I2C1 or I2C2
- **Slave Address**: 0x48 (SE050), 0x60 (ATECC608B)
- **Speed**: 100kHz standard, up to 400kHz
- **Pull-ups**: 4.7kΩ resistors to VDD_3V3 (at MCU side)
- **Cable**: <20cm recommended

### SPI Bus (OLED Display)

- **Master**: STM32U5 SPI1 or SPI2
- **Clock**: PA5 (or alternate)
- **MOSI**: PA7 (or alternate)
- **DC Line**: GPIO output (e.g., PB5)
- **CS**: Optional (can tie to GND)
- **Speed**: 1-10MHz (check display datasheet)

### Buttons Input

- **Button 1 (Select)**: GPIO input (e.g., PC0) with 10kΩ pull-up
- **Button 2 (Back)**: GPIO input (e.g., PC1) with 10kΩ pull-up
- **Debounce**: 100nF capacitor at each button
- **Interrupt**: Falling edge detection on press

### Tamper Detection

- **Shell Switch**: Normally open, connected to GPIO (e.g., PC2)
- **Pull-up**: 10kΩ to VDD_3V3
- **Debounce**: 100nF capacitor
- **Interrupt**: Edge-triggered in firmware

### Debug Interface (SWD)

**Option A: 10-pin Cortex-M Connector (J2)**
```
Pin 1:  VDD (3.3V)
Pin 2:  SWDCLK
Pin 3:  GND
Pin 4:  SWDIO
Pin 5:  GND
Pin 6:  NRST
Pin 7:  —
Pin 8:  SWO (optional)
Pin 9:  —
Pin 10: GND (key)
```

**Option B: Tag-Connect Pogo Connector (TC2050)**
```
Pin 1: VDD (3.3V)
Pin 2: SWDIO
Pin 3: GND
Pin 4: SWDCLK
Pin 5: GND
Pin 6: NRST
```

## Network Naming Convention

| Network | Direction | Source | Destination | Purpose |
|---------|-----------|--------|-------------|---------|
| VUSB_5V | Supply | USB Connector | LDO Input | Raw USB power |
| VDD_3V3 | Supply | LDO Output | All ICs | Main 3.3V supply |
| GND | Return | Ground Plane | All ICs | Ground reference |
| USB_DP | Data | ESD Array | MCU USB | USB Data+ |
| USB_DM | Data | ESD Array | MCU USB | USB Data- |
| SCL_SE | I2C Clock | MCU I2C | SE050 | Secure Element clock |
| SDA_SE | I2C Data | MCU I2C | SE050 | Secure Element data |
| SPI_CLK | SPI Clock | MCU SPI | OLED | Display clock |
| SPI_MOSI | SPI Data | MCU SPI | OLED | Display data |
| SPI_DC | Control | MCU GPIO | OLED | Data/Command select |
| SPI_RST | Reset | MCU GPIO or VDD | OLED | Display reset |
| BTN_SEL | Input | Button S1 | MCU GPIO | Select button |
| BTN_BACK | Input | Button S2 | MCU GPIO | Back button |
| TAMPER_IN | Input | Shell Switch | MCU GPIO | Tamper detection |
| SWDIO | Debug | Debugger/MCU | Debug Header | Serial Wire Data |
| SWDCLK | Debug | Debugger | Debug Header | Serial Wire Clock |
| NRST | Reset | Debugger/MCU | Debug Header | Reset signal |

## ESD & EMC Considerations

### ESD Protection

1. **USB Data Lines**
   - USBLC6-2SC6 diode array (common pin to GND)
   - Clamps to ~5.5V
   - Placed <5mm from USB connector

2. **VBUS Line**
   - TVS diode (BZX55C5V1 or SMAJ5.0A)
   - Clamp voltage: ~5.5V
   - Optional if full ESD array covers VBUS

3. **Button Inputs**
   - Series 330Ω resistors (optional)
   - Debounce capacitors (100nF)
   - Pull-up resistors (10kΩ)

### EMC Recommendations

- **Ground Plane**: Solid ground plane on Layer 2/3
- **USB Traces**: Controlled impedance (90Ω differential for twisted pair)
- **No Via-Stitching**: Avoid vias under USB differential pairs
- **Star-Point**: Single-point ground connection for analog/power supplies
- **Ferrite Beads**: On USB power line (optional but recommended)
- **Common-Mode Choke**: On USB D+/D- pair (600Ω @ 100MHz)

## Firmware Architecture Notes

### Power Sequencing

1. Power-on: All voltages rise simultaneously (single LDO output)
2. MCU boot: ~10ms from power-up to NRST release
3. Clock stabilization: LSE crystal ~3-5 seconds (wait in firmware)
4. Device initialization: I2C SE050 probe, Display init

### Interrupt Handling

- **TAMPER_IN**: High priority, disable security operations
- **Button GPIO**: Standard GPIO interrupt with debounce
- **SE050 GPIO1**: Optional high-priority alert

### Low-Power Modes

- **Run**: Active MCU, all peripherals
- **Sleep**: MCU halted, peripherals active
- **Stop**: RTC only, <10µA
- **Standby**: NRST/Tamper only, <1µA

## PCB Layout Guidelines (Next Steps)

### Layer Stack Recommendation

```
Layer 1: Signal + Components (top)
Layer 2: Ground Plane
Layer 3: VDD_3V3 Power Plane
Layer 4: Signal (bottom)
```

### Critical Routing Priorities

1. **USB Traces**:
   - Differential pair (D+/D-)
   - 90Ω impedance
   - Ground return under traces
   - No vias on differential pair
   - Length matching ±5 mm

2. **Crystal Oscillator (LSE)**:
   - Short traces from crystal to MCU
   - Ground via near crystal for shielding
   - Separate from high-speed signals

3. **I2C Bus (SE050)**:
   - Pull-up resistors at MCU side
   - Minimize trace length
   - Ground return plane

4. **SPI Bus (Display)**:
   - MCU to display (one-way, not critical)
   - Can route under components if needed

### Copper Area Allocation

- **Ground Plane**: As much as possible (>80% copper density)
- **Power Plane**: VDD_3V3 coverage on dedicated layer
- **Signal Traces**: Remaining area, minimum 0.15mm width

### Thermal Management

- **MCU Package**: Ensure adequate thermal vias (8x8 array minimum)
- **LDO Regulator**: Check datasheet for thermal requirements
- **Bulk Capacitors**: Place near power entry for heat dissipation

## Next Steps / TODO

- [ ] **Specific Component Selection**: Finalize MCU variant (STM32U575 vs. STM32U585)
- [ ] **Display Model**: Select specific OLED module (confirm SPI pinout)
- [ ] **Battery Support**: Confirm if USB-only or battery charging required
- [ ] **Crystal Specification**: Select exact LSE crystal (e.g., Abracon ABS07)
- [ ] **Connector Sourcing**: Validate USB-C connector availability
- [ ] **Symbol Library**: Add custom symbols for non-standard parts
- [ ] **Footprint Library**: Create/import footprints for BGA/LQFP packages
- [ ] **PCB Schematic Review**: Engineering review of completed schematics
- [ ] **Design Rule Checks (DRC)**: Verify all electrical rules in KiCad
- [ ] **PCB Layout**: Create PCB with 4-layer design
- [ ] **Impedance Calculation**: Validate USB differential impedance (90Ω)
- [ ] **Manufacturing Documentation**: Generate Gerber + drilling files
- [ ] **Prototype Build**: Assemble and test first prototype
- [ ] **Firmware Integration**: Implement MCU initialization in bootloader
- [ ] **Factory Testing**: Define test points and measurement procedures

## Wireless Capability Note

**Current Design**: USB-only (no wireless)

If wireless capability (BLE/WiFi) is required in the future:
- Reserve PCB area for RF module footprint
- Add antenna connector (IPEX or similar)
- Include RF shielding can footprints
- Design dedicated RF power supply with strong filtering
- Consider dedicated wireless MCU or co-processor

For now, **all wireless-related components and traces are omitted** to reduce complexity and cost.

## References & Standards

- **USB Specification**: USB 2.0 Full-Speed (480Mbps) Device Mode
- **I2C Specification**: I2C Bus Specification v4.1 (2.86µA typical)
- **STM32U5 Datasheet**: ARM Cortex-M33, Ultra-Low Power
- **NXP SE050 Datasheet**: EdgeLock Secure Element
- **KiCad EDA**: Version 8.0 or later

## License & Usage

This design is provided as a reference implementation for educational and development purposes. Adapt as needed for your specific requirements.

---

**Last Updated**: 2024-01-15
**Design Status**: Initial Architecture Phase (v1.0)
**Next Review**: PCB Layout Complete
