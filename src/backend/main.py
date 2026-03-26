"""
Taylor Made Surgical - ISTTS Backend
Main FastAPI Application

This is the entry point for the ISTTS API server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import sqlite3
import os

# Initialize FastAPI app
app = FastAPI(
    title="ISTTS API",
    description="Intelligent Surgical Tool Tracking System API",
    version="0.1.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "istts.db")


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database with schema."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS instruments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            epc VARCHAR(24) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(50),
            manufacturer VARCHAR(100),
            serial_number VARCHAR(50),
            status VARCHAR(20) DEFAULT 'available',
            location VARCHAR(50),
            tray_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instrument_id INTEGER,
            epc VARCHAR(24),
            location VARCHAR(50),
            action VARCHAR(50),
            rssi INTEGER,
            scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (instrument_id) REFERENCES instruments(id)
        );
        
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'viewer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()


# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()


# Health check
@app.get("/")
async def root():
    return {
        "message": "ISTTS API is running",
        "version": "0.1.0",
        "timestamp": datetime.now().isoformat()
    }


# System status
@app.get("/api/status")
async def get_status():
    return {
        "status": "operational",
        "database": "connected" if os.path.exists(DB_PATH) else "not initialized",
        "reader": "not connected",  # Will update when RFID reader is connected
        "timestamp": datetime.now().isoformat()
    }


# Instruments endpoints
@app.get("/api/instruments")
async def list_instruments():
    conn = get_db()
    instruments = conn.execute(
        "SELECT * FROM instruments ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return {"instruments": [dict(i) for i in instruments]}


@app.get("/api/instruments/{epc}")
async def get_instrument(epc: str):
    conn = get_db()
    instrument = conn.execute(
        "SELECT * FROM instruments WHERE epc = ?", (epc,)
    ).fetchone()
    conn.close()
    if instrument:
        return dict(instrument)
    return {"error": "Instrument not found"}


@app.post("/api/instruments")
async def create_instrument(
    epc: str,
    name: str,
    category: str = None,
    manufacturer: str = None,
    serial_number: str = None
):
    conn = get_db()
    try:
        cursor = conn.execute(
            """INSERT INTO instruments (epc, name, category, manufacturer, serial_number)
               VALUES (?, ?, ?, ?, ?)""",
            (epc, name, category, manufacturer, serial_number)
        )
        conn.commit()
        instrument_id = cursor.lastrowid
        conn.close()
        return {"id": instrument_id, "epc": epc, "name": name, "status": "created"}
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Instrument with this EPC already exists"}


# Scans endpoints
@app.get("/api/scans")
async def list_scans(limit: int = 100):
    conn = get_db()
    scans = conn.execute(
        "SELECT * FROM scans ORDER BY scanned_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return {"scans": [dict(s) for s in scans]}


@app.post("/api/scans")
async def create_scan(epc: str, location: str, action: str = "inventory", rssi: int = None):
    conn = get_db()
    
    # Check if instrument exists
    instrument = conn.execute(
        "SELECT id FROM instruments WHERE epc = ?", (epc,)
    ).fetchone()
    
    instrument_id = instrument["id"] if instrument else None
    
    # Record the scan
    cursor = conn.execute(
        """INSERT INTO scans (instrument_id, epc, location, action, rssi)
           VALUES (?, ?, ?, ?, ?)""",
        (instrument_id, epc, location, action, rssi)
    )
    
    # Update instrument location if it exists
    if instrument_id:
        conn.execute(
            "UPDATE instruments SET location = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (location, instrument_id)
        )
    
    conn.commit()
    scan_id = cursor.lastrowid
    conn.close()
    
    return {"id": scan_id, "epc": epc, "location": location, "status": "recorded"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)