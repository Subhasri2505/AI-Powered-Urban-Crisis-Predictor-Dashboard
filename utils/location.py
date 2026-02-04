
import requests
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

def get_ip_location():
    """
    Detects user location using various IP address services with fallbacks.
    """
    # 1. Try ip-api.com (Reliable, no key for basic usage)
    try:
        response = requests.get('http://ip-api.com/json/', timeout=4)
        data = response.json()
        if data.get('status') == 'success':
            return {
                "city": data.get("city", "Chennai"),
                "region": data.get("regionName", "Tamil Nadu"),
                "loc": f"{data.get('lat')},{data.get('lon')}",
                "source": "IP (ip-api)"
            }
    except Exception:
        pass

    # 2. Try ipinfo.io
    try:
        response = requests.get('https://ipinfo.io/json', timeout=4)
        data = response.json()
        if "city" in data:
            return {
                "city": data.get("city", "Chennai"),
                "region": data.get("region", "Tamil Nadu"),
                "loc": data.get("loc", "13.0827,80.2707"),
                "source": "IP (ipinfo)"
            }
    except Exception:
        pass

    # 3. Try ipapi.co (Last resort as it's often rate-limited)
    try:
        response = requests.get('https://ipapi.co/json/', timeout=4)
        data = response.json()
        if "city" in data and not data.get('error'):
            return {
                "city": data.get("city", "Chennai"),
                "region": data.get("region", "Tamil Nadu"),
                "loc": f"{data.get('latitude')},{data.get('longitude')}",
                "source": "IP (ipapi)"
            }
    except Exception:
        pass

    return {
        "city": "Chennai",
        "region": "Tamil Nadu",
        "loc": "13.0827,80.2707",
        "source": "Default (Fallback)"
    }

def reverse_geocode(lat, lon):
    """
    Convert lat/lon to City, District using Nominatim.
    """
    try:
        # User agent is required by Nominatim usage policy
        geolocator = Nominatim(user_agent="urban_crisis_predictor_v1")
        location = geolocator.reverse(f"{lat}, {lon}", timeout=5)
        
        if location:
            address = location.raw.get('address', {})
            # Comprehensive city name detection
            city = (address.get('city') or 
                    address.get('town') or 
                    address.get('village') or 
                    address.get('suburb') or 
                    address.get('district') or 
                    address.get('state_district') or
                    address.get('county') or 
                    "Unknown City")
            
            region = address.get('state') or address.get('region') or "Tamil Nadu"
            
            return {
                "city": city,
                "region": region,
                "loc": f"{lat},{lon}",
                "source": "Browser GPS (Geocoded)"
            }
    except Exception as e:
        print(f"Geocoding Error: {e}")
        
    return None
