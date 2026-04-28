"""
Router Agent — Master Orchestrator
Classifies user query and routes to the appropriate sub-agent.
"""
from agents.emergency_agent import handle_emergency
from agents.traffic_agent import handle_traffic
from agents.complaint_agent import handle_complaint

EMERGENCY_KEYWORDS = [
    "ambulance", "hospital", "emergency", "accident", "heart attack",
    "unconscious", "bleeding", "critical", "help me", "injured", "icu",
    "stroke", "collapsed", "breathing problem", "rescue"
]

TRAFFIC_KEYWORDS = [
    "traffic", "route", "road", "congestion", "go to", "best way",
    "how to reach", "directions", "navigate", "travel", "commute",
    "fastest", "bypass", "highway", "flyover", "jam", "blocked"
]

COMPLAINT_KEYWORDS = [
    "pothole", "garbage", "waste", "trash", "streetlight", "street light",
    "water leak", "power cut", "complaint", "report", "problem", "issue",
    "broken", "sewage", "drain", "flood", "noise", "pollution",
    "tree fallen", "no water", "no electricity"
]

MAP_KEYWORDS = ["map", "show map", "live map", "view map", "where", "location"]

STATUS_KEYWORDS = ["status", "pending", "complaints today", "how many", "dashboard", "overview"]

def classify_query(query):
    query_lower = query.lower()

    # Emergency takes top priority
    if any(kw in query_lower for kw in EMERGENCY_KEYWORDS):
        return "emergency"

    # Traffic/Route
    if any(kw in query_lower for kw in TRAFFIC_KEYWORDS):
        return "traffic"

    # Complaint registration or status
    if any(kw in query_lower for kw in COMPLAINT_KEYWORDS):
        return "complaint"

    # Status/dashboard
    if any(kw in query_lower for kw in STATUS_KEYWORDS):
        return "status"

    return "unknown"

def route_query(query):
    intent = classify_query(query)

    if intent == "emergency":
        result = handle_emergency(query)
        return {"intent": "emergency", **result}

    elif intent == "traffic":
        result = handle_traffic(query)
        return {"intent": "traffic", **result}

    elif intent == "complaint":
        result = handle_complaint(query)
        return {"intent": "complaint", **result}

    elif intent == "status":
        from agents.complaint_agent import get_complaint_status_summary
        result = get_complaint_status_summary()
        return {"intent": "status", **result}

    else:
        return {
            "intent": "unknown",
            "status": "info",
            "message": (
                f"🤖 **SmartCity AI — ByteForge**\n\n"
                f"I understood: *\"{query}\"*\n\n"
                f"I can help you with:\n"
                f"  🚑 **Emergency** — Ambulance dispatch, nearest hospital\n"
                f"  🛣️ **Traffic** — Best routes, live congestion updates\n"
                f"  📢 **Complaints** — Report potholes, garbage, water/power issues\n"
                f"  📋 **Status** — View complaint dashboard\n\n"
                f"Try: *'I need ambulance in Koramangala'* or *'Best route to Majestic'*"
            )
        }
