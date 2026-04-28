import requests
import json

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def fetch_live_hospitals():
    # Bounding box for Bengaluru roughly [12.85, 77.45, 13.10, 77.75]
    query = """
    [out:json][timeout:25];
    (
      node["amenity"="hospital"](12.85, 77.45, 13.10, 77.75);
      way["amenity"="hospital"](12.85, 77.45, 13.10, 77.75);
    );
    out body;
    >;
    out skel qt;
    """
    try:
        response = requests.post(OVERPASS_URL, data={'data': query})
        if response.status_code == 200:
            data = response.json()
            hospitals = []
            for element in data.get('elements', []):
                if element.get('type') == 'node':
                    name = element.get('tags', {}).get('name', 'General Hospital')
                    lat = element.get('lat')
                    lon = element.get('lon')
                    hospitals.append({
                        "name": name,
                        "lat": lat,
                        "lon": lon,
                        "zone": "Bengaluru Central",
                        "beds_available": 25,
                        "icu_available": 5,
                        "speciality": "General",
                        "phone": "+91 80 2222 2222"
                    })
            return hospitals[:10] # Top 10
    except Exception as e:
        print(f"Live API Error: {e}")
    return []
