"""
Emergency Response Agent
Handles ambulance dispatch and hospital bed allocation.
"""
import math
from utils.data_loader import get_available_ambulances, get_available_hospitals

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two lat/lon points."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def find_nearest_ambulance(user_lat=12.9279, user_lon=77.5972):
    available = get_available_ambulances()
    if not available:
        return None
    return min(available, key=lambda a: haversine_distance(user_lat, user_lon, a["lat"], a["lon"]))

def find_nearest_hospital(user_lat=12.9279, user_lon=77.5972, min_beds=1):
    hospitals = [h for h in get_available_hospitals() if h["beds_available"] >= min_beds]
    if not hospitals:
        return None
    return min(hospitals, key=lambda h: haversine_distance(user_lat, user_lon, h["lat"], h["lon"]))

def estimate_eta(distance_km, speed_kmph=30):
    minutes = (distance_km / speed_kmph) * 60
    return round(minutes)

def handle_emergency(query, user_lat=12.9279, user_lon=77.5972):
    ambulance = find_nearest_ambulance(user_lat, user_lon)
    hospital = find_nearest_hospital(user_lat, user_lon)

    if not ambulance:
        return {
            "status": "error",
            "message": "⚠️ No ambulances available currently. Please call 108 directly.",
            "ambulance": None,
            "hospital": None
        }

    amb_dist = haversine_distance(user_lat, user_lon, ambulance["lat"], ambulance["lon"])
    eta = estimate_eta(amb_dist)

    return {
        "status": "success",
        "ambulance": ambulance,
        "hospital": hospital,
        "eta_minutes": eta,
        "ambulance_distance_km": round(amb_dist, 2),
        "message": (
            f"🚑 **Ambulance Dispatched:** {ambulance['id']} ({ambulance['zone']})\n"
            f"👤 Driver: {ambulance['driver']} | 📞 {ambulance['phone']}\n"
            f"⏱️ ETA: **{eta} minutes** ({amb_dist:.1f} km away)\n\n"
            f"🏥 **Recommended Hospital:** {hospital['name']}\n"
            f"🛏️ Beds Available: {hospital['beds_available']} | ICU: {hospital['icu_available']}\n"
            f"📞 Hospital: {hospital['phone']}"
        )
    }
