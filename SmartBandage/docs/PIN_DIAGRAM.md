# Smart Bandage - ESP32 Pin Diagram

## Board Information

- **Microcontroller**: ESP32 DevKit V1 (38-pin)
- **Framework**: Arduino (PlatformIO)
- **I2C LCD Address**: `0x27`
- **Sampling Interval**: Every 15 seconds

---

## Pin Mapping Table

| ESP32 Pin | Connected To | Type | Purpose |
|-----------|--------------|------|---------|
| **GPIO 4** | DS18B20 Temperature Sensor (DATA) | Digital (OneWire) | Reads wound temperature (°C) |
| **GPIO 34** | Moisture Sensor (AO - Analog Out) | Analog Input (ADC, 12-bit) | Reads wound moisture level (0-100%) |
| **GPIO 21** | 16x2 I2C LCD (SDA) | I2C Data | LCD I2C data line |
| **GPIO 22** | 16x2 I2C LCD (SCL) | I2C Clock | LCD I2C clock line |
| **3.3V** | DS18B20 VCC, Moisture Sensor VCC, LCD VCC | Power | 3.3V supply to all sensors |
| **GND** | DS18B20 GND, Moisture Sensor GND, LCD GND | Ground | Common ground plane |

---

## ESP32 DevKit V1 (38-Pin) Visual Pinout

```
                    ESP32 DevKit V1 (38-Pin)
                ┌─────────────────────────────┐
                │                             │
            EN  │[ ]                       [ ]│  D23
         VP(36) │[ ]                       [ ]│  D22 ────► LCD SCL
         VN(39) │[ ]                       [ ]│  TX0(D1)
         D34 ───┤[●] MOISTURE SENSOR (ADC)[ ]│  RX0(D3)
         D35    │[ ]                       [ ]│  D21 ────► LCD SDA
         D32    │[ ]                       [ ]│  D19
         D33    │[ ]                       [ ]│  D18
         D25    │[ ]                       [ ]│  D5
         D26    │[ ]                       [ ]│  D17
         D27    │[ ]                       [ ]│  D16
         D14    │[ ]                       [ ]│  D4  ────► DS18B20 DATA
         D12    │[ ]                       [ ]│  D0
         D13    │[ ]                       [ ]│  D2
      GND ─────┤[●]                       [●]│  5V
      VIN ─────┤[●]                       [●]│  3.3V ────► Sensor VCCs
                └─────────────────────────────┘
```

---

## Detailed Wiring Schematic

### 1. DS18B20 Temperature Sensor (GPIO 4)

```
                   ┌──────────────────────────┐
                   │       DS18B20 (TO-92)     │
                   │         ┌──────┐          │
                   │         │1 2 3│          │
                   │         └──┼──┼──┼──┘     │
                   │            │  │  │         │
                   │        GND │  │  VCC      │
                   │            │  │           │
                   │            │  │  3.3V ────┤
                   │            │  │           │
                   │            │  └──┐        │
                   │            │     │        │
                   │            │  4.7kΩ       │
                   │            │     │        │
                   │            │     │        │
                   │            │  ┌──┘        │
                   │            │  │           │
                   │            └──┼───────────┘
                   │               │
                   │            GPIO 4
                   └──────────────────────────┘

        Pin Layout (Flat side facing you):
             ┌──┐
             │  │
             └──┘
         ┌──┼──┼──┼──┐
         │ 1│ 2│ 3│  │
         └──┴──┴──┴──┘
         1: GND
         2: DATA (GPIO 4)
         3: VCC (3.3V)
```

### 2. Moisture Sensor (GPIO 34 - ADC)

```
                   ┌──────────────────────────┐
                   │   Soil Moisture Sensor   │
                   │     (LM393 Based)        │
                   │                          │
                   │  ┌────────────────────┐  │
                   │  │  VCC  GND  AO  DO  │  │
                   │  └──┬────┬────┬───┬───┘  │
                   │     │    │    │   │       │
                   │     │    │    │   └─── (Not Used - Digital Out)
                   │     │    │    │           │
                   │     │    │    └── GPIO 34 │
                   │     │    │                │
                   │     │    └─── GND         │
                   │     │                     │
                   │     └─── 3.3V             │
                   └──────────────────────────┘

        Analog Reading:
          - ADC Resolution: 12-bit (0-4095)
          - Dry soil: ~3000+
          - Wet soil: ~1000-
          - Mapped to 0-100% (inverted)
```

### 3. 16x2 I2C LCD Display (GPIO 21 - SDA, GPIO 22 - SCL)

```
                   ┌──────────────────────────┐
                   │   16x2 I2C LCD Module     │
                   │      (I2C Address: 0x27)  │
                   │                          │
                   │  ┌────────────────────┐  │
                   │  │  GND  VCC  SDA SCL │  │
                   │  └──┬────┬────┬───┬───┘  │
                   │     │    │    │   │       │
                   │     │    │    │   └── GPIO 22 (SCL)
                   │     │    │    │           │
                   │     │    │    └── GPIO 21 (SDA)
                   │     │    │                │
                   │     │    └─── 3.3V        │
                   │     │                     │
                   │     └─── GND              │
                   └──────────────────────────┘

        Display Layout:
          ┌────────────────────────────────┐
          │  Temp:37.8C     Moist:65%     │  ← Screen 1 (3s)
          │  pH:7.0         Negative      │  ← Screen 2 (3s)
          └────────────────────────────────┘
```

---

## Complete Wiring Summary

| Component | ESP32 Pin | Wire Color (Suggested) |
|-----------|-----------|------------------------|
| **DS18B20 VCC** | 3.3V | Red |
| **DS18B20 GND** | GND | Black |
| **DS18B20 DATA** | GPIO 4 | Yellow |
| **DS18B20 Pull-up Resistor** | 4.7kΩ between DATA and 3.3V | - |
| **Moisture Sensor VCC** | 3.3V | Red |
| **Moisture Sensor GND** | GND | Black |
| **Moisture Sensor AO** | GPIO 34 | Blue |
| **Moisture Sensor DO** | Not Connected | - |
| **LCD VCC** | 3.3V | Red |
| **LCD GND** | GND | Black |
| **LCD SDA** | GPIO 21 | Green |
| **LCD SCL** | GPIO 22 | Yellow |

---

## Code Pin Definitions (from `main.cpp`)

```cpp
// ============================================================
// Pin Definitions
// ============================================================
#define TEMP_SENSOR_PIN 4      // DS18B20 Data pin
#define MOISTURE_SENSOR_PIN 34 // Moisture sensor (ADC)
#define SDA_PIN 21             // I2C SDA
#define SCL_PIN 22             // I2C SCL
```

---

## PlatformIO Configuration

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = arduino
monitor_speed = 115200

lib_deps =
    paulstoffregen/OneWire@^2.3.7
    milesburton/DallasTemperature@^3.11.0
    marcoschwartz/LiquidCrystal_I2C@^1.1.4
    mobizt/Firebase Arduino Client Library for ESP8266 and ESP32
```

---

## Power Requirements

| Component | Voltage | Current (Typical) |
|-----------|---------|-------------------|
| ESP32 DevKit V1 | 3.3V / 5V (USB) | ~80mA (WiFi off), ~260mA (WiFi on) |
| DS18B20 | 3.0V - 5.5V | ~1mA |
| Moisture Sensor | 3.3V - 5V | ~5mA |
| 16x2 I2C LCD | 3.3V - 5V | ~1mA (backlight off) ~50mA (backlight on) |

**Total Estimated Current**: ~300-350mA (with WiFi active)

---

## Notes

1. **DS18B20 Pull-up Resistor**: A 4.7kΩ resistor is **required** between the DATA pin (GPIO 4) and 3.3V for proper OneWire communication.
2. **Moisture Sensor DO**: The digital output pin of the moisture sensor is **not used** in this project. Only the analog output (AO) is connected.
3. **pH Sensor**: Currently set to a fixed value of 7.0 in firmware. The architecture supports adding a real pH sensor in the future.
4. **I2C Address**: The LCD must be at address `0x27`. If using a different address, update it in the firmware.
5. **ADC Range**: ESP32 ADC is 12-bit (0-4095). The moisture reading is mapped inversely (dry = high value, wet = low value).

