# RFID Hardware Setup Guide
## ISTTS - Taylor Made Surgical

This guide covers the setup and configuration of the RFID hardware for the ISTTS prototype.

---

## Equipment

### RFID Reader: GoToTags E310 Desktop USB Reader

| Specification | Details |
|---------------|---------|
| **Model** | E310 Desktop USB Reader |
| **Frequency** | UHF RFID (860-960 MHz) |
| **Interface** | USB 2.0 |
| **Read Range** | Up to 30 cm (12 inches) |
| **Tag Protocols** | EPC Gen2, ISO 18000-6C |
| **Power** | USB powered (5V) |
| **Order Number** | O-2021627 |

### RFID Tags: Alien Higgs-9 Ceramic Mini

| Specification | Details |
|---------------|---------|
| **Model** | Higgs-9 Ceramic Mini |
| **Chip** | Alien Higgs-9 |
| **EPC Memory** | 96-496 bits (programmable) |
| **User Memory** | 688 bits |
| **TID Memory** | 48 bits (factory locked) |
| **Form Factor** | Ceramic encapsulated |
| **Order** | RFIDHY Order #36256 |

---

## Software Requirements

### GoToTags Desktop App

The GoToTags Desktop application provides a GUI for reading and writing RFID tags.

**Download:** https://www.gototags.com/downloads/

**Features:**
- Read single or multiple tags
- Write EPC and user memory
- Export scan data (CSV, JSON)
- Configure reader settings

### Python Integration

For programmatic control, use the Python SDK:

```bash
pip install pyserial
```

---

## Initial Setup

### Step 1: Connect the Reader

1. Remove the E310 reader from packaging
2. Connect the USB cable to your computer
3. Wait for drivers to install (automatic on most systems)
4. Verify connection in Device Manager (Windows) or System Information (Mac/Linux)

### Step 2: Install GoToTags Desktop

1. Download from https://www.gototags.com/downloads/
2. Run the installer
3. Launch the application
4. The reader should be detected automatically

### Step 3: Test Tag Reading

1. Place an RFID tag on or near the reader
2. Click "Read" in GoToTags Desktop
3. You should see the EPC and TID displayed
4. Try with multiple tags to verify multi-tag reading

---

## Tag Encoding

### EPC Memory Structure (Recommended)

```
┌──────────────────────────────────────────────────────────┐
│                    EPC MEMORY (96 bits)                  │
├─────────────┬───────────────┬────────────────────────────┤
│   Header    │  Company      │  Instrument                │
│   (8 bits)  │  Prefix       │  Serial Number             │
│             │  (variable)   │  (variable)                │
└─────────────┴───────────────┴────────────────────────────┘
```

### Example EPC Encoding

For internal testing (without GS1):
```
Hex: 30 00 00 00 00 00 00 00 00 00 01
Decoded:
- Header: 30 (SGTIN-96 indicator)
- Filter: 00
- Partition: 00
- Company: 000000
- Serial: 000001
```

### User Memory Structure

```
┌──────────────────────────────────────────────────────────┐
│                  USER MEMORY (688 bits)                  │
├───────────────┬──────────────────────────────────────────┤
│  Instrument   │  Additional Data                         │
│  ID (32 bits) │  (656 bits)                              │
│               │  - Name (128 bits)                       │
│               │  - Category (64 bits)                    │
│               │  - Status (16 bits)                      │
│               │  - Reserved (448 bits)                   │
└───────────────┴──────────────────────────────────────────┘
```

---

## Python Integration

### Basic Reader Control

```python
import serial
import time

class RFIDReader:
    def __init__(self, port='COM3', baudrate=115200):
        self.port = port
        self.baudrate = baudrate
        self.serial = None
    
    def connect(self):
        """Connect to the RFID reader."""
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )
            print(f"Connected to reader on {self.port}")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    def read_single(self):
        """Read a single tag."""
        if not self.serial:
            return None
        
        # Send read command (depends on reader protocol)
        # GoToTags E310 uses specific commands
        # This is a placeholder - actual commands will be documented
        # after testing with the physical device
        pass
    
    def disconnect(self):
        """Disconnect from the reader."""
        if self.serial:
            self.serial.close()
            print("Reader disconnected")


# Usage
if __name__ == "__main__":
    reader = RFIDReader(port='COM3')  # Adjust port as needed
    if reader.connect():
        # Read tags
        pass
        reader.disconnect()
```

---

## Troubleshooting

### Reader Not Detected

1. Try a different USB port
2. Check Device Manager for unknown devices
3. Restart the computer
4. Reinstall GoToTags Desktop

### Tags Not Reading

1. Ensure tags are within read range (30 cm max)
2. Check tag orientation (some tags have directional sensitivity)
3. Reduce interference from metal surfaces
4. Try reading tags one at a time

### Intermittent Reads

1. Check USB cable connection
2. Ensure adequate power (use powered USB hub if needed)
3. Reduce the number of tags in read field
4. Check for RF interference from other devices

---

## Next Steps

After successful hardware testing:

1. [ ] Test reading single tags
2. [ ] Test reading multiple tags simultaneously
3. [ ] Write test EPC to a tag
4. [ ] Read user memory
5. [ ] Write user memory
6. [ ] Integrate with Python backend
7. [ ] Test with surgical instruments

---

*Document will be updated after equipment arrival and testing.*

*Order Status: In Transit*