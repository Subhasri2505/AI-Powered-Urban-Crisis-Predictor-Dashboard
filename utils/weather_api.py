import requests

def reverse_geocode(lat, lon):
    """Fetches hyper-precision locality name and full address."""
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=18"
        headers = {'User-Agent': 'UrbanCrisisPredictor_HyperLocal/4.0'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            addr = data.get('address', {})
            # Hyper-granular components
            precise_name = (addr.get('neighbourhood') or addr.get('hamlet') or 
                           addr.get('village') or addr.get('suburb') or 
                           addr.get('residential') or addr.get('farm'))
            
            return {
                "name": precise_name or data.get('name') or "Detected Area",
                "full_address": data.get('display_name', "Tamil Nadu, India")
            }
    except:
        pass
    return {"name": "Detected Area", "full_address": "Tamil Nadu, India"}

def get_weather_data(lat=None, lon=None, city=None):
    """
    Fetches real-time weather data and high-precision locality metadata.
    """
    API_KEY = "bd5e378503939ddaee76f12ad7a97608" 
    
    if lat and lon:
        URL = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    elif city:
        URL = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"
    else:
        return get_fallback_data("Unknown")

    res_city = "Detected Location"
    full_addr = "Tamil Nadu, India"
    
    try:
        response = requests.get(URL, timeout=5)
        if response.status_code == 200:
            data = response.json()
            res_city = data.get("name", "Detected Location")
            
            # 2. Hyper-Precision Reverse Geocoding
            if lat and lon:
                geo_data = reverse_geocode(lat, lon)
                res_city = geo_data['name']
                full_addr = geo_data['full_address']

            return {
                "temp": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "rainfall": data.get("rain", {}).get("1h", 0),
                "condition": data["weather"][0]["main"],
                "city": res_city,
                "full_address": full_addr,
                "lat": data["coord"]["lat"],
                "lon": data["coord"]["lon"],
                "status": "Live"
            }
        else:
            raise Exception("API Error")
    except Exception:
        return get_fallback_data(res_city, lat, lon)

def get_fallback_data(city, lat=13.0827, lon=80.2707):
    fallbacks = {
        "Chennai": {"temp": 31.0, "humidity": 65, "rainfall": 0.2, "condition": "Cloudy"},
        "Coimbatore": {"temp": 28.5, "humidity": 55, "rainfall": 0.0, "condition": "Clear"},
        "Madurai": {"temp": 34.0, "humidity": 45, "rainfall": 0.0, "condition": "Sunny"}
    }
    res = fallbacks.get(city, {"temp": 30.0, "humidity": 60, "rainfall": 0.0, "condition": "Clear"})
    res.update({"city": city, "lat": lat or 13.0827, "lon": lon or 80.2707, "status": "Simulated (Fallback)"})
    return res

def get_ip_location():
    """Fallback IP-based location detection with multiple providers"""
    # Provider 1: ipapi.co
    try:
        response = requests.get("https://ipapi.co/json/", timeout=3)
        if response.status_code == 200:
            data = response.json()
            if data.get("latitude"):
                return data.get("latitude"), data.get("longitude"), data.get("city")
    except:
        pass
        
    # Provider 2: ip-api.com
    try:
        response = requests.get("http://ip-api.com/json/", timeout=3)
        if response.status_code == 200:
            data = response.json()
            if data.get("lat"):
                return data.get("lat"), data.get("lon"), data.get("city")
    except:
        pass
        
    return 13.0827, 80.2707, "Chennai (Default)"
