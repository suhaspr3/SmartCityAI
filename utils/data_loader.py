import os
from utils.db import (
    fetch_ambulances, fetch_hospitals, fetch_traffic,
    fetch_complaints, fetch_traffic_simulated,
    add_complaint, update_complaint_status
)

def get_ambulances():
    return fetch_ambulances()

def get_hospitals():
    # Try live OpenStreetMap data first, fall back to DB
    try:
        from utils.live_api import fetch_live_hospitals
        live_data = fetch_live_hospitals()
        if live_data:
            return live_data
    except Exception:
        pass
    return fetch_hospitals()

def get_traffic():
    return fetch_traffic()

def get_traffic_live():
    """Returns traffic with simulated live fluctuations."""
    return fetch_traffic_simulated()

def get_complaints():
    return fetch_complaints()

def get_available_ambulances():
    return [a for a in get_ambulances() if a['status'] == 'available']

def get_available_hospitals():
    return sorted(get_hospitals(), key=lambda h: h['beds_available'], reverse=True)

def get_high_traffic_zones():
    return [t for t in get_traffic() if t['congestion'] == 'high']

def get_pending_complaints():
    return [c for c in get_complaints() if c['status'] == 'pending']
