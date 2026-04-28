"""
Complaint Management Agent
Registers and tracks civic complaints for BBMP.
"""
from datetime import datetime
from utils.data_loader import get_complaints, get_pending_complaints

COMPLAINT_KEYWORDS = {
    "pothole": ["pothole", "road damage", "crater", "broken road"],
    "garbage": ["garbage", "trash", "waste", "litter", "dump"],
    "water_leakage": ["water leak", "pipe burst", "water logging", "flooding", "waterlogging"],
    "streetlight": ["streetlight", "street light", "lamp", "no light", "dark road"],
    "power_outage": ["power cut", "no power", "electricity", "outage", "blackout"],
    "noise_pollution": ["noise", "loud", "sound pollution", "disturbance"],
    "tree_fallen": ["tree fallen", "fallen tree", "tree blocked"],
    "sewage": ["sewage", "drain", "sewer", "smell", "overflow"]
}

WARD_MAP = {
    "jayanagar": "Ward 172 - Jayanagar",
    "koramangala": "Ward 151 - Koramangala",
    "indiranagar": "Ward 83 - Indiranagar",
    "whitefield": "Ward 84 - Whitefield",
    "hebbal": "Ward 5 - Hebbal",
    "btm": "Ward 167 - BTM Layout",
    "yelahanka": "Ward 3 - Yelahanka",
    "majestic": "Ward 122 - City Market",
    "mg road": "Ward 96 - Shivajinagar",
    "marathahalli": "Ward 85 - Marathahalli"
}

RESOLUTION_TIMES = {
    "pothole": "24-48 hours",
    "garbage": "12-24 hours",
    "water_leakage": "4-8 hours",
    "streetlight": "48-72 hours",
    "power_outage": "2-6 hours",
    "noise_pollution": "2-4 hours",
    "tree_fallen": "4-8 hours",
    "sewage": "6-12 hours"
}

def detect_complaint_type(query):
    query_lower = query.lower()
    for comp_type, keywords in COMPLAINT_KEYWORDS.items():
        if any(kw in query_lower for kw in keywords):
            return comp_type
    return "general_complaint"

def detect_ward(query):
    query_lower = query.lower()
    for area, ward in WARD_MAP.items():
        if area in query_lower:
            return ward
    return "Ward Office (Area not specified)"

from utils.db import add_complaint

def register_complaint(query, c_type=None, c_zone=None, c_sub=None, lat=12.9716, lon=77.5946):
    comp_type = detect_complaint_type(query) if not c_type else c_type.lower().replace(' ', '_')
    ward = detect_ward(query) if not c_zone else c_zone
    comp_id = f"COMP-{datetime.now().strftime('%H%M%S')}"
    resolution_time = RESOLUTION_TIMES.get(comp_type, "24-48 hours")
    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")
    
    # Save to Database
    try:
        location_str = f"{ward}" + (f", {c_sub}" if c_sub else "")
        add_complaint(comp_id, comp_type, lat, lon, location_str, "pending", "high", timestamp)
    except Exception as e:
        print(f"Error saving complaint: {e}")

    return {

        "status": "registered",
        "comp_id": comp_id,
        "type": comp_type,
        "ward": ward,
        "resolution_time": resolution_time,
        "timestamp": timestamp,
        "message": (
            f"📢 **Complaint Registered Successfully**\n\n"
            f"🔖 Complaint ID: **{comp_id}**\n"
            f"🏷️ Type: {comp_type.replace('_', ' ').title()}\n"
            f"🏙️ Forwarded to: **{ward}**\n"
            f"⏳ Expected Resolution: **{resolution_time}**\n"
            f"🕐 Registered at: {timestamp}\n\n"
            f"You will be notified via SMS when action is taken."
        )
    }

def get_complaint_status_summary():
    complaints = get_complaints()
    pending = [c for c in complaints if c["status"] == "pending"]
    in_progress = [c for c in complaints if c["status"] == "in_progress"]
    resolved = [c for c in complaints if c["status"] == "resolved"]

    pending_str = "\n".join([f"  🔴 [{c['id']}] {c['type'].replace('_',' ').title()} — {c['location']}" for c in pending[:4]])
    in_progress_str = "\n".join([f"  🟡 [{c['id']}] {c['type'].replace('_',' ').title()} — {c['location']}" for c in in_progress[:3]])

    return {
        "status": "success",
        "message": (
            f"📋 **Complaint Dashboard — Bengaluru**\n\n"
            f"**🔴 Pending ({len(pending)}):**\n{pending_str or 'None'}\n\n"
            f"**🟡 In Progress ({len(in_progress)}):**\n{in_progress_str or 'None'}\n\n"
            f"**🟢 Resolved Today: {len(resolved)}**"
        )
    }

def handle_complaint(query):
    query_lower = query.lower()
    if "status" in query_lower or "update" in query_lower or "how many" in query_lower:
        return get_complaint_status_summary()
    return register_complaint(query)
