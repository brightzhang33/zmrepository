# Hardware Wallet KiCad Project

Ultra-low power hardware wallet device with secure element support, OLED display, and USB-C connectivity.

## Project Overview

This repository contains the complete KiCad 8.0 schematic and PCB design for a hardware wallet device. The design is manufacturing-oriented with comprehensive documentation and security-focused architecture.

### Key Specifications

- **Microcontroller**: STM32U5 series (ultra-low power, hardware security)
- **Secure Element**: NXP SE050 or Microchip ATECC608B (I2C)
- **Display**: 1.3" SPI OLED (128×64 pixels)
- **Power**: USB-C 5V or optional Li-Ion battery
- **Interface**: 2×user buttons, SWD debug connector, tamper detection
- **PCB**: 4-layer, manufacturing-ready design

## Directory Structure

```
.
├── README.md                                    (this file)
├── .gitignore                                   (git exclusions)
└── kicad/
    └── hardware-wallet/
        ├── hardware-wallet.kicad_pro           (main project file)
        ├── hardware-wallet.kicad_sch           (root schematic)
        ├── schematics/                          (layered schematic sheets)
        │   ├── Power_Supply.kicad_sch
        │   ├── USB_ESD.kicad_sch
        │   ├── MCU_Core.kicad_sch
        │   ├── Secure_Element.kicad_sch
        │   ├── Display_Input.kicad_sch
        │   ├── SWD_Debug.kicad_sch
        │   └── Tamper_Detection.kicad_sch
        ├── symbols/                             (custom symbol library)
        ├── footprints/                          (custom footprint library)
        ├── pcb/                                 (PCB layout)
        │   └── hardware-wallet.kicad_pcb
        └── documentation/
            ├── README.md                        (detailed project overview)
            ├── BOM.csv                          (bill of materials)
            ├── DESIGN_NOTES.md                  (technical decisions)
            └── MANUFACTURING_GUIDE.md           (production guide)
```

## Quick Start

### Opening the Project in KiCad

1. **Install KiCad 8.0 or later** from https://www.kicad.org/download/
2. **Open the project file**:
   ```bash
   cd kicad/hardware-wallet
   kicad hardware-wallet.kicad_pro
   ```
3. **View the schematics**:
   - Double-click `hardware-wallet.kicad_sch` to open root sheet
   - Click on sheet tabs to view subsystem schematics

### Viewing Documentation

- **Project Overview**: `kicad/hardware-wallet/README.md`
- **Bill of Materials**: `kicad/hardware-wallet/documentation/BOM.csv`
- **Design Rationale**: `kicad/hardware-wallet/documentation/DESIGN_NOTES.md`
- **Manufacturing Guide**: `kicad/hardware-wallet/documentation/MANUFACTURING_GUIDE.md`

## System Architecture

### Functional Block Diagram

```
┌─────────────────────────────────────────────────────────┐
│              HARDWARE WALLET SYSTEM                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  USB-C Connector   OLED Display      User Buttons      │
│       ↓                  ↓                ↓             │
│    [ESD]             [SPI]            [Debounce]       │
│       ↓                  ↓                ↓             │
│  ┌────────────────────────────────────────────────┐   │
│  │  3.3V LDO Regulator (>300mA, ultra-low noise) │   │
│  └────────────────────────────────────────────────┘   │
│       ↓                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   MCU        │  │  Secure      │  │  Debug &     │ │
│  │   STM32U5    │  │  Element     │  │  Tamper      │ │
│  │   - RTC      │  │  SE050       │  │  Detection   │ │
│  │   - USB      │  │  - I2C       │  │  - SWD       │ │
│  │   - Crypto   │  │  - ECC/AES   │  │  - Pogo Pads │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                                                         │
│  Optional: Battery Charging Circuit                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Component Selection

| Subsystem | Primary | Alternative | Notes |
|-----------|---------|-------------|-------|
| MCU | STM32U5xx | STM32L5, STM32H7 | Ultra-low power with hardware security |
| Secure Element | NXP SE050 | ATECC608B | Modern architecture vs. cost option |
| Display | 1.3" SPI OLED | 2.4" e-ink | High contrast, fast refresh |
| LDO | MCP1703 | LP5912 | >300mA, low noise |
| USB | UFP Type-C | Micro-USB | Modern connector, Device-only mode |
| Debug | 10-pin SWD | Tag-Connect | Standard Cortex-M interface |

See `documentation/DESIGN_NOTES.md` for detailed rationale.

## Schematic Organization

The design is organized into **7 functional layers**:

1. **Power Supply** (`Power_Supply.kicad_sch`)
   - USB 5V input
   - 3.3V LDO regulation
   - Optional battery charging circuit

2. **USB & ESD** (`USB_ESD.kicad_sch`)
   - USB-C UFP connector
   - ESD protection (diode array + TVS)
   - Common-mode choke filtering

3. **MCU & Core** (`MCU_Core.kicad_sch`)
   - STM32U5 microcontroller
   - LSE 32.768kHz crystal (RTC)
   - HSE 8MHz crystal (optional)
   - Reset and boot circuits

4. **Secure Element** (`Secure_Element.kicad_sch`)
   - NXP SE050 or ATECC608B
   - I2C interface with pull-ups
   - Power decoupling
   - Optional tamper GPIO

5. **Display & Input** (`Display_Input.kicad_sch`)
   - 1.3" SPI OLED display
   - 2× user buttons with debouncing
   - Optional piezo buzzer

6. **SWD & Debug** (`SWD_Debug.kicad_sch`)
   - 10-pin Cortex-M debug connector
   - Optional Tag-Connect pogo pads
   - Test points

7. **Tamper Detection** (`Tamper_Detection.kicad_sch`)
   - Shell/case switch detection
   - Optional SE050 GPIO monitoring
   - Interrupt handling

## Getting Started

### For Schematic Review

1. Open `hardware-wallet.kicad_sch` (root sheet)
2. Review each functional layer
3. Check network names and connectivity
4. Verify component datasheets in BOM

### For PCB Layout

1. Review PCB layout notes in `hardware-wallet.kicad_pcb`
2. Import netlist from completed schematic
3. Follow guidelines in `MANUFACTURING_GUIDE.md`
4. Pay special attention to:
   - USB differential pair impedance (90Ω)
   - Ground plane coverage (>80%)
   - Decoupling capacitor placement
   - Thermal vias under MCU (BGA)

### For Production

1. Generate manufacturing files (Gerber, drill, BOM)
2. Request quote from contract manufacturer
3. Provide `MANUFACTURING_GUIDE.md` to CM
4. Review DFM (Design for Manufacturing) feedback
5. Approve prototype before full production run

## Key Features

### Security
- **Hardware Secure Element**: Dedicated cryptographic processor
- **Tamper Detection**: Physical shell switch + optional SE050 GPIO
- **Secure Boot**: Optional bootloader verification
- **Cryptographic Hardware**: AES, ECC, RSA (SE050 capable)

### Power Management
- **Ultra-Low Power**: STM32U5 with <10µA in sleep mode
- **Multiple Power Modes**: Run, Sleep, Stop, Standby
- **Efficient Regulation**: >300mA 3.3V LDO from 5V USB
- **Optional Battery**: Charging IC + protection module

### User Interface
- **OLED Display**: 1.3" 128×64 high-contrast display
- **Debounced Buttons**: 2× tactile switches with RC filtering
- **Status Indication**: Optional piezo buzzer for feedback
- **Debug Access**: SWD interface for development/testing

### Connectivity
- **USB-C**: Modern connector, UFP (device) mode only
- **I2C**: Secure element communication at 400kHz
- **SPI**: Display interface at 1-10MHz
- **GPIO**: Button inputs, tamper detection, general I/O

## Bills of Materials

### Core Components (USD)

| Subsystem | Component | Qty | Cost | Supplier |
|-----------|-----------|-----|------|----------|
| MCU | STM32U575xx | 1 | $10.00 | ST/Digi-Key |
| Security | SE050 | 1 | $9.00 | NXP |
| Power | LDO (MCP1703) | 1 | $0.50 | Digi-Key |
| Display | 1.3" OLED SPI | 1 | $2.00 | Alibaba |
| USB | USB-C Receptacle | 1 | $0.30 | Digi-Key |
| Passives | R/C (0603) | 40 | $0.50 | Digi-Key |
| PCB | 4-layer Board | 1 | $2.00 | JLCPCB |
| Assembly | Labor + soldering | — | $1.00 | — |
| **Total** | | | **$25.30** | (100-unit run) |

See `documentation/BOM.csv` for complete details.

## Next Steps

### Design Phase
- [ ] Schematic peer review
- [ ] Component datasheet verification
- [ ] Symbol/footprint library completion
- [ ] Design Rule Check (DRC)

### PCB Layout Phase
- [ ] Board outline and edge cuts
- [ ] Component placement optimization
- [ ] Critical signal routing (USB, I2C, SPI)
- [ ] Power and ground distribution
- [ ] Thermal management (MCU vias)
- [ ] Manufacturing Design Rule Check

### Prototype Phase
- [ ] PCB fabrication (4-layer, lead-free)
- [ ] Component procurement
- [ ] Hand assembly and rework
- [ ] Electrical testing (continuity, leakage, voltage)
- [ ] Functional testing (MCU, SE050, Display, Buttons)
- [ ] Firmware loading and verification

### Production Phase
- [ ] Contract manufacturer selection
- [ ] Design for Manufacturing (DFM) review
- [ ] Production design package (Gerbers, etc.)
- [ ] First Article Inspection (FAI)
- [ ] Volume production
- [ ] Quality assurance testing

## Development Tools

### Required
- **KiCad 8.0+**: Open-source PCB design
- **Git**: Version control
- **Text Editor**: Documentation and notes

### Recommended for Firmware
- **STM32CubeMX**: MCU initialization
- **STM32CubeIDE**: Development environment
- **OpenOCD + GDB**: Debugging
- **ST-Link V2**: Hardware debugger

### For Manufacturing
- **FreeCAD**: 3D enclosure design (optional)
- **ImageMagick**: PCB visualization
- **LibreOffice Calc**: BOM management

## References & Standards

- **KiCad Documentation**: https://docs.kicad.org/
- **STM32U5 Reference**: https://www.st.com/en/microcontrollers-microprocessors/stm32u5-series.html
- **USB Specification**: https://www.usb.org/
- **IPC Standards**: IPC-A-610 (Assembly), IPC-J-STD-001 (Soldering)

## License

This design is provided as reference documentation. Adapt for your specific requirements.

## Contributing

Feedback and contributions are welcome:
- Report issues or improvements
- Suggest component alternatives
- Provide design optimizations
- Share manufacturing experience

---

**Project Status**: Initial Architecture Phase (v1.0)
**Last Updated**: 2024-01-15
**Hardware Wallet KiCad Design**
