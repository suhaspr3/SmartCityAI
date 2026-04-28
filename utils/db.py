import sqlite3
import os
import json
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'smartcity.db')
MOCK_DIR = os.path.join(os.path.dirname(__file__), '..', 'mock_data')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create Tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ambulances (
        id TEXT PRIMARY KEY,
        driver TEXT,
        status TEXT,
        lat REAL,
        lon REAL,
        zone TEXT,
        phone TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hospitals (
        name TEXT PRIMARY KEY,
        lat REAL,
        lon REAL,
        zone TEXT,
        beds_available INTEGER,
        icu_available INTEGER,
        speciality TEXT,
        phone TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS traffic (
        id TEXT PRIMARY KEY,
        location TEXT,
        lat REAL,
        lon REAL,
        congestion TEXT,
        avg_speed_kmph INTEGER,
        incident TEXT,
        last_updated TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id TEXT PRIMARY KEY,
        type TEXT,
        lat REAL,
        lon REAL,
        location TEXT,
        status TEXT,
        priority TEXT,
        timestamp TEXT
    )
    """)
    
    conn.commit()
    
    # Seed initial data if empty
    cursor.execute("SELECT COUNT(*) FROM ambulances")
    if cursor.fetchone()[0] == 0:
        seed_data(cursor)
        conn.commit()
        
    conn.close()

def seed_data(cursor):
    # Load JSON files and insert
    try:
        with open(os.path.join(MOCK_DIR, 'ambulances.json'), 'r') as f:
            for a in json.load(f):
                cursor.execute("INSERT INTO ambulances VALUES (?,?,?,?,?,?,?)", 
                               (a['id'], a['driver'], a['status'], a['lat'], a['lon'], a['zone'], a['phone']))
        
        with open(os.path.join(MOCK_DIR, 'hospitals.json'), 'r') as f:
            for h in json.load(f):
                cursor.execute("INSERT INTO hospitals VALUES (?,?,?,?,?,?,?,?)", 
                               (h['name'], h['lat'], h['lon'], h['zone'], h['beds_available'], h['icu_available'], h['speciality'], h['phone']))
                               
        with open(os.path.join(MOCK_DIR, 'traffic.json'), 'r') as f:
            for t in json.load(f):
                cursor.execute("INSERT INTO traffic VALUES (?,?,?,?,?,?,?,?)", 
                               (t['id'], t['location'], t['lat'], t['lon'], t['congestion'], t['avg_speed_kmph'], t['incident'], t['last_updated']))
                               
        with open(os.path.join(MOCK_DIR, 'complaints.json'), 'r') as f:
            for c in json.load(f):
                cursor.execute("INSERT INTO complaints VALUES (?,?,?,?,?,?,?,?)", 
                               (c['id'], c['type'], c['lat'], c['lon'], c['location'], c['status'], c['priority'], c['timestamp']))
    except Exception as e:
        print(f"Seeding error: {e}")

# --- Database query helpers ---
def fetch_ambulances():
    import random
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ambulances")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    
    # Simulated Real-Time Telemetry Engine: 
    # Busy ambulances move incrementally towards standard coordinates
    for a in rows:
        if a['status'] == 'busy':
            a['lat'] += random.uniform(-0.001, 0.001)
            a['lon'] += random.uniform(-0.001, 0.001)
            
    return rows


def fetch_hospitals():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM hospitals")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def fetch_traffic():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM traffic")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def fetch_complaints():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def update_ambulance_location(amb_id, lat, lon):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE ambulances SET lat = ?, lon = ? WHERE id = ?", (lat, lon, amb_id))
    conn.commit()
    conn.close()

def add_complaint(c_id, c_type, lat, lon, location, status, priority, timestamp):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO complaints VALUES (?,?,?,?,?,?,?,?)", (c_id, c_type, lat, lon, location, status, priority, timestamp))
    conn.commit()
    conn.close()

def update_complaint_status(comp_id, new_status):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE complaints SET status = ? WHERE id = ?", (new_status, comp_id))
    conn.commit()
    conn.close()

def fetch_traffic_simulated():
    """Returns traffic data with small random speed/congestion variations to simulate live updates."""
    import random
    rows = fetch_traffic()
    for t in rows:
        # Randomly shift speed by ±5 kmph to simulate live telemetry
        t['avg_speed_kmph'] = max(5, t['avg_speed_kmph'] + random.randint(-5, 5))
        # Occasionally flip congestion level
        if random.random() < 0.1:
            levels = ["low", "medium", "high"]
            current = levels.index(t['congestion']) if t['congestion'] in levels else 1
            t['congestion'] = levels[max(0, min(2, current + random.choice([-1, 1])))]
        t['last_updated'] = datetime.now().strftime("%I:%M %p")
    return rows

# Initialize on first load
init_db()

