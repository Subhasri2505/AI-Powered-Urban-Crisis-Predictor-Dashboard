
import random
import requests
import datetime
import numpy as np

def fetch_live_data(city, lat=None, lon=None, api_key=None):
    """
    Fetches real-time data where possible, simulates the rest.
    Returns a dictionary of metrics for the dashboard and model.
    """
    
    # 1. Weather (Real or Simulated)
    weather = get_weather(city, lat, lon, api_key)
    
    # 2. Traffic (Simulated based on time & city tier)
    traffic = simulate_traffic(city)
    
    # 3. Social Media (Simulated keywords)
    social = simulate_social_media(city, weather["rainfall"])
    
    # 4. Power Usage (Simulated)
    power = simulate_power(city, weather["temperature"])
    
    # 5. News/Trend Intensity (Simulated)
    news = simulate_news(city, traffic["density"], weather["rainfall"])
    
    return {
        "features": {
            "temperature": weather["temperature"],
            "rainfall": weather["rainfall"],
            "humidity": weather["humidity"],
            "traffic_density": traffic["density"], # 0-100
            "social_volume": social["total_volume"],
            "power_usage": power["load_index"], # 0-100
            "news_intensity": news["intensity"] # 0-100
        },
        "details": {
            "weather_desc": weather["description"],
            "traffic_desc": traffic["description"],
            "social_breakdown": social["counts"],
            "news_headlines": news["headlines"]
        },
        "meta": {
            "city": city,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }

def get_weather(city, lat, lon, api_key):
    """Try OpenWeatherMap, else simulate based on city profile."""
    if api_key:
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            if lat and lon: # Prefer cords if available
                 url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
            
            r = requests.get(url, timeout=3)
            if r.status_code == 200:
                data = r.json()
                rain_vol = 0
                if "rain" in data:
                    rain_vol = data["rain"].get("1h", 0)
                
                return {
                    "temperature": data["main"]["temp"],
                    "rainfall": rain_vol * 24, # Approximate daily projection
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"].title()
                }
        except Exception as e:
            print(f"Weather API Error: {e}")
    
    # --- SIMULATION FALLBACK ---
    # Base profiles
    is_coastal = city in ["Chennai", "Thoothukudi", "Nagapattinam"]
    base_temp = 32 if is_coastal else 36
    
    # Random fluctuation
    temp = np.random.normal(base_temp, 2)
    humidity = np.random.normal(75 if is_coastal else 45, 10)
    
    # Rain event probability (15% chance of rain)
    is_raining = random.random() < 0.15
    rain = np.random.exponential(10) if is_raining else 0.0
    
    desc = "Clear Sky"
    if rain > 50: desc = "Heavy Rain"
    elif rain > 0: desc = "Light Rain"
    elif humidity > 80: desc = "Haze"
        
    return {
        "temperature": round(temp, 1),
        "rainfall": round(rain, 1),
        "humidity": round(humidity, 0),
        "description": desc
    }

def simulate_traffic(city):
    # Tier 1 cities have worse traffic
    tier_1 = ["Chennai", "Coimbatore", "Madurai"]
    base = 70 if city in tier_1 else 30
    
    # Add time of day factor (peak hours)
    hour = datetime.datetime.now().hour
    if 8 <= hour <= 11 or 17 <= hour <= 20:
        base += 20
        
    density = min(100, max(0, int(np.random.normal(base, 10))))
    
    desc = "Free Flow"
    if density > 80: desc = "Gridlock"
    elif density > 60: desc = "Congested"
    elif density > 40: desc = "Moderate"
        
    return {"density": density, "description": desc}

def simulate_social_media(city, rain):
    # Keywords: "water problem", "traffic jam", "power cut", "garbage issue"
    base_vol = 20
    if city == "Chennai": base_vol = 50
    
    counts = {
        "Traffic Jam": int(np.random.poisson(base_vol * 0.5)),
        "Water Problem": int(np.random.poisson(base_vol * 0.2)),
        "Power Cut": int(np.random.poisson(base_vol * 0.2)),
        "Garbage Issue": int(np.random.poisson(base_vol * 0.1)),
    }
    
    # Modifiers
    if rain > 10:
        counts["Water Problem"] += int(rain * 2)
        counts["Traffic Jam"] += int(rain)
        
    total = sum(counts.values())
    return {"counts": counts, "total_volume": total}

def simulate_power(city, temp):
    # Base load
    load = 50
    # High temp -> AC usage
    if temp > 35:
        load += (temp - 35) * 4
    
    # Industrial cities
    if city in ["Coimbatore", "Chennai"]:
        load += 15
        
    load = min(100, int(np.random.normal(load, 5)))
    return {"load_index": load}

def simulate_news(city, traffic, rain):
    intensity = 10 
    headlines = []
    
    if traffic > 85:
        intensity += 40
        headlines.append(f"Traffic paralyzed in {city} CBD.")
    
    if rain > 40:
        intensity += 50
        headlines.append(f"Flash flood alerts issued for {city}.")
        
    if intensity < 20:
        headlines.append(f"Routine day in {city}.")
        
    intensity = min(100, intensity + random.randint(0, 10))
    return {"intensity": intensity, "headlines": headlines}
