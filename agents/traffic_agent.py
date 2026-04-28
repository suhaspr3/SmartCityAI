"""
Traffic & Route Advisor Agent
Suggests best routes and identifies congestion hotspots.
"""
from utils.data_loader import get_traffic, get_high_traffic_zones

KNOWN_ROUTES = {
    ("jayanagar", "majestic"): {
        "normal": "Jayanagar 4th T-Block → National College → KR Road → Majestic",
        "alternate": "Jayanagar → 100 Feet Road → Silk Board → NICE Road → Majestic",
        "normal_time": 35,
        "alternate_time": 26,
        "saves": 9
    },
    ("koramangala", "majestic"): {
        "normal": "Koramangala → Sony World Signal → MG Road → Majestic",
        "alternate": "Koramangala → Ejipura → Shivajinagar → Majestic",
        "normal_time": 40,
        "alternate_time": 30,
        "saves": 10
    },
    ("indiranagar", "majestic"): {
        "normal": "Indiranagar → Old Airport Road → MG Road → Majestic",
        "alternate": "Indiranagar → CMH Road → Ulsoor → Kalasipalya → Majestic",
        "normal_time": 30,
        "alternate_time": 22,
        "saves": 8
    },
    ("whitefield", "majestic"): {
        "normal": "Whitefield → Marathahalli → ORR → Silk Board → Majestic",
        "alternate": "Whitefield → KR Puram → Hebbal → Majestic",
        "normal_time": 75,
        "alternate_time": 55,
        "saves": 20
    },
    ("hebbal", "majestic"): {
        "normal": "Hebbal Flyover → Mekhri Circle → Palace Road → Majestic",
        "alternate": "Hebbal → Yeshwantpur → Rajajinagar → Majestic",
        "normal_time": 25,
        "alternate_time": 20,
        "saves": 5
    }
}

def get_congestion_summary():
    traffic = get_traffic()
    high = [t for t in traffic if t["congestion"] == "high"]
    medium = [t for t in traffic if t["congestion"] == "medium"]
    low = [t for t in traffic if t["congestion"] == "low"]
    return {"high": high, "medium": medium, "low": low}

def find_route(query):
    query_lower = query.lower()
    matched_route = None

    for (src, dst), route_info in KNOWN_ROUTES.items():
        if (src in query_lower or dst in query_lower):
            matched_route = (src, dst, route_info)
            break

    if not matched_route:
        # Generic fallback
        high_zones = get_high_traffic_zones()
        avoid_str = ", ".join([t["location"] for t in high_zones[:3]]) if high_zones else "None"
        return {
            "status": "generic",
            "message": (
                f"🛣️ **Route Advisory**\n"
                f"Currently high congestion zones to avoid:\n"
                + "\n".join([f"  ❌ {t['location']} ({t['avg_speed_kmph']} km/h)" for t in high_zones[:4]])
                + f"\n\nTry specifying: 'Best route from Jayanagar to Majestic'"
            )
        }

    src, dst, info = matched_route
    congestion = get_congestion_summary()
    high_count = len(congestion["high"])

    return {
        "status": "success",
        "from": src.title(),
        "to": dst.title(),
        "route": info["alternate"] if high_count > 3 else info["normal"],
        "time": info["alternate_time"] if high_count > 3 else info["normal_time"],
        "saves": info["saves"],
        "message": (
            f"🛣️ **Smart Route: {src.title()} → {dst.title()}**\n\n"
            f"✅ **Recommended Path:**\n{info['alternate'] if high_count > 3 else info['normal']}\n\n"
            f"⏱️ Estimated Time: **{info['alternate_time'] if high_count > 3 else info['normal_time']} minutes**\n"
            f"🚀 Saves approx. **{info['saves']} minutes** vs usual route\n\n"
            f"⚠️ Currently **{high_count} high-congestion zones** in the city."
        )
    }

def handle_traffic(query):
    query_lower = query.lower()

    if "congestion" in query_lower or "traffic" in query_lower or "update" in query_lower:
        summary = get_congestion_summary()
        high_str = "\n".join([f"  🔴 {t['location']} — {t['avg_speed_kmph']} km/h ({t['incident']})" for t in summary["high"]])
        medium_str = "\n".join([f"  🟡 {t['location']} — {t['avg_speed_kmph']} km/h" for t in summary["medium"]])
        return {
            "status": "success",
            "message": (
                f"🚦 **Live Traffic Report — Bengaluru**\n\n"
                f"**🔴 High Congestion:**\n{high_str or 'None'}\n\n"
                f"**🟡 Moderate:**\n{medium_str or 'None'}\n\n"
                f"**🟢 {len(summary['low'])} zones** running smoothly."
            )
        }

    return find_route(query)
