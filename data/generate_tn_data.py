import pandas as pd
import numpy as np
import random

def generate_tn_data(num_samples=3000):
    """Generates synthetic data for major Tamil Nadu cities."""
    
    cities = ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Tirunelveli", "Virudhunagar"]
    
    city_data = []
    
    for _ in range(num_samples):
        city = random.choice(cities)
        
        # 1. Weather Patterns (City specific)
        if city == "Chennai":
            temp = np.random.normal(32, 4) # Hotter
            rain = np.random.exponential(8) # Coastal rain
            humidity = np.random.normal(70, 10)
        elif city == "Coimbatore":
            temp = np.random.normal(28, 3) # Pleasant
            rain = np.random.exponential(5)
            humidity = np.random.normal(60, 10)
        elif city == "Virudhunagar":
            temp = np.random.normal(35, 3) # Hot/Dry
            rain = np.random.exponential(2) # Low rain
            humidity = np.random.normal(45, 10)
        else: # Madurai, etc.
            temp = np.random.normal(34, 5) # Very Hot
            rain = np.random.exponential(3)
            humidity = np.random.normal(50, 15)
            
        # 2. Traffic (Chennai is worst)
        if city == "Chennai":
            traffic = np.random.uniform(40, 98)
        elif city == "Coimbatore":
            traffic = np.random.uniform(20, 80)
        elif city == "Virudhunagar":
            traffic = np.random.uniform(10, 60) # Lower traffic
        else:
            traffic = np.random.uniform(10, 70)
            
        # 3. Social Complaints
        val = 60 if city == "Chennai" else 30
        if city == "Virudhunagar": val = 20
        social_vol = np.random.poisson(val)
        
        # 4. Power Grid
        power = np.random.normal(65, 12)

        # 5. News/Trend Intensity (Public Panic/Viral)
        news_score = np.random.beta(2, 5) * 100 # Skewed towards lower, but occasional spikes
        if city == "Chennai" and rain > 10: 
             news_score += 20 # Rain in Chennai always makes news

        
        # Target Logic (Risk)
        risk = "LOW"
        
        # FLOOD RISK (High Rain + Chennai)
        if rain > 30 and city == "Chennai":
            risk = "HIGH"
        # HEATWAVE (Temp > 40)
        elif temp > 40:
            risk = "HIGH"
        # TRAFFIC JAM
        elif traffic > 90:
            risk = "HIGH"
        # HIGH PUBLIC PANIC
        elif news_score > 85:
            risk = "HIGH"
        # MODERATE ISSUES
        elif traffic > 70 or power > 85 or (rain > 20) or (news_score > 60):
            risk = "MEDIUM"
            
        city_data.append({
            "city": city,
            "temperature": temp,
            "rainfall": rain,
            "humidity": humidity,
            "traffic_density": traffic,
            "social_volume": social_vol,
            "power_usage": power,
            "news_intensity": news_score,
            "risk_level": risk
        })
        
    df = pd.DataFrame(city_data)
    return df

if __name__ == "__main__":
    print("Generating Tamil Nadu Urban Data...")
    df = generate_tn_data(5000)
    save_path = "data/tn_urban_data.csv"
    df.to_csv(save_path, index=False)
    print(f"Saved {save_path}")
    print(df["city"].value_counts())
    print(df["risk_level"].value_counts())
