import random

def get_simulated_signals():
    """
    Simulates enhanced signals for multi-dimensional urban crisis prediction.
    """
    return {
        "complaint_intensity": round(random.uniform(10, 190), 2),
        "traffic_index": round(random.uniform(1, 10), 1),
        "electricity_load": round(random.uniform(30, 98), 2),
        "news_intensity": round(random.uniform(5, 90), 2),
        "groundwater_level": round(random.uniform(2, 50), 1), # meters below ground
        "hospital_occupancy": round(random.uniform(40, 95), 2), # percentage
        "air_quality_index": round(random.uniform(50, 300), 0)
    }

def get_preventive_actions(risks):
    """
    AI-suggested preventive actions based on the specific risk types.
    """
    actions = []
    
    if risks.get("Water Shortage") == "HIGH RISK":
        actions.append("💧 Deploy water tankers and enforce temporary rationing.")
    
    if risks.get("Traffic Gridlock") == "HIGH RISK":
        actions.append("🚗 Activate dynamic signal control and deploy extra traffic police.")
        
    if risks.get("Power Overload") == "HIGH RISK":
        actions.append("⚡ Initiate rotating load shedding and industrial power caps.")
        
    if risks.get("Health Risk") == "HIGH RISK":
        actions.append("🏥 Alert hospitals, initiate sanitation drives, and monitor water quality.")
        
    if not actions:
        if any(v == "MEDIUM RISK" for v in risks.values()):
            actions.append("⚠️ Monitor critical zones closely; status set to standby.")
        else:
            actions.append("✅ All systems within normal parameters. Periodic sensing active.")
            
    return actions
