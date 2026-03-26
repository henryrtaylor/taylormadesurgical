# ISTTS Architecture Overview

## System Design

The Intelligent Surgical Tool Tracking System (ISTTS) is designed with a modular, scalable architecture that can grow from a single-facility prototype to multi-hospital deployment.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              ISTTS SYSTEM                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│    ┌──────────────┐                              ┌──────────────┐       │
│    │   RFID       │                              │   Web        │       │
│    │   Reader     │                              │   Dashboard  │       │
│    │   (E310)     │                              │   (Browser)  │       │
│    └──────┬───────┘                              └──────┬───────┘       │
│           │                                             │               │
│           │ USB/Serial                                  │ HTTP/WS       │
│           ▼                                             ▼               │
│    ┌──────────────────────────────────────────────────────────┐        │
│    │                     API SERVER                            │        │
│    │                   (FastAPI/Python)                        │        │
│    │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │        │
│    │  │   RFID      │  │   Business  │  │   REST      │      │        │
│    │  │   Module    │  │   Logic     │  │   Endpoints │      │        │
│    │  └─────────────┘  └─────────────┘  └─────────────┘      │        │
│    └──────────────────────────┬───────────────────────────────┘        │
│                               │                                          │
│                               │ SQL                                      │
│                               ▼                                          │
│    ┌──────────────────────────────────────────────────────────┐        │
│    │                      DATABASE                             │        │
│    │                    (SQLite/PostgreSQL)                    │        │
│    │  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐│        │
│    │  │instruments│ │  scans    │ │  cases    │ │  users    ││        │
│    │  └───────────┘ └───────────┘ └───────────┘ └───────────┘│        │
│    └──────────────────────────────────────────────────────────┘        │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. RFID Reader Module (`rfid_reader.py`)

Handles communication with the GoToTags E310 reader.

```python
# Pseudocode structure
class RFIDReader:
    def __init__(self, port: str)
    def connect(self) -> bool
    def read_single(self) -> TagData
    def read_continuous(self) -> Generator[TagData]
    def disconnect(self) -> None

class TagData:
    epc: str              # Electronic Product Code
    tid: str              # Tag Identifier (unique)
    user_memory: str      # User-defined data
    rssi: int             # Signal strength
    timestamp: datetime   # Read time
```

### 2. Database Schema

```sql
-- Core tables
CREATE TABLE instruments (
    id INTEGER PRIMARY KEY,
    epc VARCHAR(24) UNIQUE NOT NULL,      -- RFID EPC code
    name VARCHAR(100) NOT NULL,            -- Instrument name
    category VARCHAR(50),                  -- Type (clamp, scissors, etc.)
    manufacturer VARCHAR(100),             -- Manufacturer name
    serial_number VARCHAR(50),             -- Manufacturer serial
    status VARCHAR(20) DEFAULT 'available',-- available, in_use, cleaning, missing
    location VARCHAR(50),                  -- Current location
    tray_id INTEGER,                       -- Associated tray
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE scans (
    id INTEGER PRIMARY KEY,
    instrument_id INTEGER REFERENCES instruments(id),
    location VARCHAR(50) NOT NULL,         -- Where scanned
    action VARCHAR(50),                    -- check_in, check_out, inventory
    user_id INTEGER REFERENCES users(id),  -- Who scanned
    rssi INTEGER,                          -- Signal strength
    scanned_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE cases (
    id INTEGER PRIMARY KEY,
    case_number VARCHAR(50) NOT NULL,
    patient_id VARCHAR(50),                -- Anonymized
    surgeon VARCHAR(100),
    procedure_type VARCHAR(100),
    room_number VARCHAR(20),
    scheduled_time TIMESTAMP,
    status VARCHAR(20) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE case_instruments (
    id INTEGER PRIMARY KEY,
    case_id INTEGER REFERENCES cases(id),
    instrument_id INTEGER REFERENCES instruments(id),
    checked_out_at TIMESTAMP,
    returned_at TIMESTAMP,
    status VARCHAR(20)                    -- assigned, used, returned, missing
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    role VARCHAR(20) NOT NULL,            -- admin, tech, viewer
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE locations (
    id INTEGER PRIMARY KEY,
    name VARCHAR(50) NOT NULL,            -- SPD, OR1, OR2, etc.
    type VARCHAR(20),                     -- or, spd, storage
    reader_id VARCHAR(50)                 -- Assigned reader
);
```

### 3. API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/instruments` | List all instruments |
| GET | `/api/instruments/{epc}` | Get instrument by EPC |
| POST | `/api/instruments` | Add new instrument |
| PUT | `/api/instruments/{epc}` | Update instrument |
| GET | `/api/scans` | Get scan history |
| POST | `/api/scans` | Record new scan |
| GET | `/api/cases` | List cases |
| POST | `/api/cases` | Create case |
| GET | `/api/cases/{id}/instruments` | Get case instruments |
| POST | `/api/read/start` | Start RFID reading |
| POST | `/api/read/stop` | Stop RFID reading |
| GET | `/api/status` | System status |

### 4. Frontend Components

```
Dashboard
├── Instrument Inventory View
│   ├── Search/Filter
│   ├── Instrument Cards (name, location, status)
│   └── Quick Actions (assign, locate)
├── Scan Interface
│   ├── Live Tag Reading
│   ├── Scan Results List
│   └── Manual Entry Option
├── Case Management
│   ├── Active Cases
│   ├── Case Detail View
│   └── Instrument Assignment
├── Reports
│   ├── Inventory Reports
│   ├── Usage Analytics
│   └── Missing Items Log
└── Settings
    ├── User Management
    ├── Location Setup
    └── Reader Configuration
```

## Data Flow Examples

### Example 1: Checking Out Instruments for a Case

```
1. User selects case on dashboard
2. User brings instrument tray to scanner
3. RFID reader scans all tags in range
4. System identifies instruments by EPC
5. System records: instrument → case assignment
6. System updates: instrument status → "in_use"
7. Dashboard shows: green checkmark for each scanned item
8. Count sheet auto-populated
```

### Example 2: SPD Return Process

```
1. SPD tech scans cleaned instruments
2. System matches EPC to instrument records
3. System updates: instrument status → "available"
4. System updates: location → "SPD"
5. System flags any instruments not returned (missing alert)
6. Report generated for case closeout
```

## Future Integrations

| System | Integration Method | Purpose |
|--------|-------------------|---------|
| EHR/EMR | HL7 FHIR API | Patient case linkage |
| Inventory Management | REST API | Purchase/replacement alerts |
| Smart OR Table | Serial/USB | Automated surface scanning |
| Mobile App | REST API | Portable scanning & alerts |

## Security Considerations

- No PHI stored in ISTTS (patient IDs anonymized)
- User authentication required for all actions
- Role-based access control (admin, tech, viewer)
- Audit logging for all transactions
- Data encryption at rest (future)

---

*Architecture Version 1.0 - March 2026*