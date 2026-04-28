import folium
from utils.data_loader import get_ambulances, get_hospitals, get_traffic, get_complaints

BENGALURU_CENTER = [12.9716, 77.5946]

CONGESTION_COLORS = {
    "high": "red",
    "medium": "orange",
    "low": "green"
}

COMPLAINT_ICONS = {
    "pothole": "🕳️",
    "garbage": "🗑️",
    "streetlight": "💡",
    "water_leakage": "💧",
    "power_outage": "⚡",
    "noise_pollution": "🔊"
}

def generate_live_city_map():
    m = folium.Map(
        location=BENGALURU_CENTER,
        zoom_start=12,
        tiles="CartoDB dark_matter"
    )

    # Feature Groups for interactive toggling
    fg_amb = folium.FeatureGroup(name="🚑 Ambulances").add_to(m)
    fg_hosp = folium.FeatureGroup(name="🏥 Hospitals").add_to(m)
    fg_traffic = folium.FeatureGroup(name="🚦 Traffic Circles").add_to(m)
    fg_heatmap = folium.FeatureGroup(name="🔥 Heatmap Overlay", show=False).add_to(m)

    # --- Ambulances ---
    ambulances = get_ambulances()
    for amb in ambulances:
        color = "green" if amb["status"] == "available" else ("red" if amb["status"] == "busy" else "gray")
        icon_color = color
        folium.Marker(
            location=[amb["lat"], amb["lon"]],
            popup=folium.Popup(
                f"""<b>🚑 {amb['id']}</b><br>
                Driver: {amb['driver']}<br>
                Zone: {amb['zone']}<br>
                Status: <b>{amb['status'].upper()}</b><br>
                Phone: {amb['phone']}""",
                max_width=200
            ),
            tooltip=f"🚑 {amb['id']} — {amb['status']}",
            icon=folium.Icon(color=icon_color, icon="plus-sign", prefix="glyphicon")
        ).add_to(fg_amb)

    # --- Hospitals ---
    hospitals = get_hospitals()
    for hosp in hospitals:
        bed_color = "green" if hosp["beds_available"] > 20 else ("orange" if hosp["beds_available"] > 5 else "red")
        folium.Marker(
            location=[hosp["lat"], hosp["lon"]],
            popup=folium.Popup(
                f"""<b>🏥 {hosp['name']}</b><br>
                Zone: {hosp['zone']}<br>
                Beds Available: <b>{hosp['beds_available']}</b><br>
                ICU Available: <b>{hosp['icu_available']}</b><br>
                Speciality: {hosp['speciality']}<br>
                Phone: {hosp['phone']}""",
                max_width=220
            ),
            tooltip=f"🏥 {hosp['name']} — {hosp['beds_available']} beds",
            icon=folium.Icon(color=bed_color, icon="hospital-o", prefix="fa")
        ).add_to(fg_hosp)

    # --- Traffic Circles ---
    traffic = get_traffic()
    heat_data = []
    for t in traffic:
        color = CONGESTION_COLORS.get(t["congestion"], "blue")
        radius = 12 if t["congestion"] == "high" else (8 if t["congestion"] == "medium" else 5)
        folium.CircleMarker(
            location=[t["lat"], t["lon"]],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.6,
            popup=folium.Popup(
                f"""<b>🚦 {t['location']}</b><br>
                Congestion: <b>{t['congestion'].upper()}</b><br>
                Avg Speed: {t['avg_speed_kmph']} km/h<br>
                Incident: {t['incident']}<br>
                Updated: {t['last_updated']}""",
                max_width=200
            ),
            tooltip=f"🚦 {t['location']} ({t['congestion']})"
        ).add_to(fg_traffic)
        
        # Prep heatmap coords weighted by congestion severity
        weight = 1.0 if t["congestion"] == "high" else (0.5 if t["congestion"] == "medium" else 0.2)
        heat_data.append([t["lat"], t["lon"], weight])

    # --- Add Heatmap Overlay ---
    from folium.plugins import HeatMap
    HeatMap(heat_data, radius=25, blur=15, min_opacity=0.4).add_to(fg_heatmap)

    # Layer Control integration
    folium.LayerControl(collapsed=False).add_to(m)

    # --- Legend (Dark Mode Style) ---
    legend_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
                background-color: rgba(30, 41, 59, 0.85); backdrop-filter: blur(8px);
                color: #e2e8f0; padding: 15px; border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.1); font-size: 12px; 
                box-shadow: 0 8px 32px rgba(0,0,0,0.4);">
        <b style="color: #00bfff;">Live Analytics Legend</b><br><br>
        🚑 <span style="color:#00ff88">●</span> Available &nbsp;
        <span style="color:#ff4444">●</span> Busy<br>
        🏥 Hospital Bed Capacity<br>
        🚦 Congestion: <span style="color:#ff4444">●</span> High &nbsp;
        <span style="color:#ffa500">●</span> Medium &nbsp;
        <span style="color:#00ff88">●</span> Low
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    return m



def generate_emergency_response_map(user_lat=12.9279, user_lon=77.5972):
    m = folium.Map(location=[user_lat, user_lon], zoom_start=13, tiles="CartoDB dark_matter")

    # User location
    folium.Marker(
        location=[user_lat, user_lon],
        popup="📍 Your Location",
        tooltip="📍 Emergency Location",
        icon=folium.Icon(color="red", icon="exclamation-sign", prefix="glyphicon")
    ).add_to(m)

    # Nearest ambulance (AMB001 in Jayanagar)
    folium.Marker(
        location=[12.9279, 77.5972],
        popup="<b>🚑 AMB001</b><br>En route to you<br>ETA: 8-10 min",
        tooltip="🚑 AMB001 — Dispatched",
        icon=folium.Icon(color="green", icon="plus-sign", prefix="glyphicon")
    ).add_to(m)

    # Route line (Primary)
    folium.PolyLine(
        locations=[[12.9279, 77.5972], [user_lat, user_lon]],
        color="#00ff88", weight=5, opacity=0.9, tooltip="Optimal Route"
    ).add_to(m)

    # Alternative Route line (Secondary)
    folium.PolyLine(
        locations=[[12.9279, 77.5972], [12.9250, 77.5900], [user_lat, user_lon]],
        color="#ffa500", weight=3, opacity=0.6, dash_array="5", tooltip="Alternative Route"
    ).add_to(m)

    # Nearest hospital
    hosp_lat, hosp_lon = 12.9270, 77.5927
    folium.Marker(
        location=[hosp_lat, hosp_lon],
        popup="<b>🏥 Jayanagar General Hospital</b><br>14 beds available<br>ICU: 3",
        tooltip="🏥 Recommended Hospital",
        icon=folium.Icon(color="blue", icon="hospital-o", prefix="fa")
    ).add_to(m)

    # Geofence / Service Radius
    folium.Circle(
        location=[hosp_lat, hosp_lon],
        radius=1000,
        color="#00bfff",
        fill=True,
        fill_color="#00bfff",
        fill_opacity=0.1,
        tooltip="Hospital Service Zone"
    ).add_to(m)

    return m



def generate_traffic_map():
    m = folium.Map(location=BENGALURU_CENTER, zoom_start=12, tiles="CartoDB dark_matter")
    traffic = get_traffic()
    for t in traffic:
        color = CONGESTION_COLORS.get(t["congestion"], "blue")
        radius = 18 if t["congestion"] == "high" else (12 if t["congestion"] == "medium" else 8)
        folium.CircleMarker(
            location=[t["lat"], t["lon"]],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(
                f"""<b>🚦 {t['location']}</b><br>
                Congestion: <b>{t['congestion'].upper()}</b><br>
                Speed: {t['avg_speed_kmph']} km/h<br>
                Incident: {t['incident']}""",
                max_width=200
            ),
            tooltip=f"{t['location']} — {t['congestion']}"
        ).add_to(m)
        
    # --- Add Mock Alternative Paths for Traffic Relief ---
    # Path 1: Silk Board to Majestic (Heavy Traffic)
    silk_board = [12.9175, 77.6229]
    majestic = [12.9766, 77.5713]
    
    # Primary Route (Congested)
    folium.PolyLine(
        locations=[silk_board, [12.9350, 77.6100], [12.9500, 77.5900], majestic],
        color="#ff4444", weight=5, opacity=0.8,
        tooltip="Standard Route via Hosur Rd (ETA: 45 mins)"
    ).add_to(m)
    
    # Alternative Route (Faster)
    folium.PolyLine(
        locations=[silk_board, [12.9150, 77.5800], [12.9400, 77.5700], majestic],
        color="#00ff88", weight=5, opacity=0.8,
        tooltip="AI Optimized Alternative Route (ETA: 28 mins)"
    ).add_to(m)

    return m



def generate_complaints_map():
    m = folium.Map(location=BENGALURU_CENTER, zoom_start=12, tiles="CartoDB dark_matter")

    complaints = get_complaints()
    status_colors = {"pending": "red", "in_progress": "orange", "resolved": "green"}
    for c in complaints:
        emoji = COMPLAINT_ICONS.get(c["type"], "⚠️")
        color = status_colors.get(c["status"], "gray")
        folium.Marker(
            location=[c["lat"], c["lon"]],
            popup=folium.Popup(
                f"""<b>{emoji} {c['type'].replace('_', ' ').title()}</b><br>
                Location: {c['location']}<br>
                Status: <b>{c['status'].upper()}</b><br>
                Priority: {c['priority']}<br>
                Reported: {c['timestamp']}""",
                max_width=200
            ),
            tooltip=f"{emoji} {c['location']} ({c['status']})",
            icon=folium.Icon(color=color, icon="warning-sign", prefix="glyphicon")
        ).add_to(m)
    return m
