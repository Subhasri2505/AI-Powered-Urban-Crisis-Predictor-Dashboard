import pandas as pd
import numpy as np
import random

def generate_synthetic_data(num_samples=1000):
    """Generates a synthetic dataset for urban crisis prediction."""
    
    # 1. Weather Data (Temp in ºC, Rainfall in mm)
    temperature = np.random.normal(25, 5, num_samples) # Mean 25, SD 5
    rainfall = np.random.exponential(5, num_samples)   # Mostly dry, some heavy rain
    
    # 2. Traffic Density (0-100 index)
    traffic = np.random.uniform(10, 95, num_samples)
    
    # 3. Social Media Signals (Complaint Volume & Sentiment)
    # Higher volume often correlates with problems
    social_volume = np.random.poisson(50, num_samples)
    sentiment = np.random.beta(2, 2, num_samples) # 0 to 1, mostly mid-range
    
    # 4. Power Grid (Usage %)
    power_usage = np.random.normal(60, 15, num_samples)
    
    data = pd.DataFrame({
        "temperature": temperature,
        "rainfall": rainfall,
        "traffic_density": traffic,
        "social_volume": social_volume,
        "sentiment": sentiment,
        "power_usage": power_usage
    })
    
    # 5. Define Target Variable: Risk Level (0: Low, 1: Medium, 2: High)
    # Logic: High risk if multiple factors correlate
    conditions = [
        (data["temperature"] > 35) & (data["power_usage"] > 85), # Heatwave + Grid Stress
        (data["rainfall"] > 20) & (data["traffic_density"] > 80), # Flood + Traffic Jam
        (data["social_volume"] > 100) & (data["sentiment"] < 0.3), # High complaints + Negative sentiment
        (data["traffic_density"] > 90) # Gridlock
    ]
    
    # Default Low Risk
    data["risk_level"] = "LOW"
    
    # Medium Risk (Any single severe factor)
    medium_threshold = (
        (data["temperature"] > 32) | 
        (data["rainfall"] > 15) | 
        (data["traffic_density"] > 70) | 
        (data["power_usage"] > 80)
    )
    data.loc[medium_threshold, "risk_level"] = "MEDIUM"
    
    # High Risk (Combination logic defined above)
    for cond in conditions:
        data.loc[cond, "risk_level"] = "HIGH"
        
    # Add noise to make it realistic for ML
    noise = np.random.choice(["LOW", "MEDIUM", "HIGH"], size=num_samples, p=[0.95, 0.03, 0.02])
    mask = noise != "LOW"
    data.loc[mask, "risk_level"] = noise[mask] # Randomly flip some labels
    
    return data

if __name__ == "__main__":
    print("Generating synthetic urban data...")
    df = generate_synthetic_data(2000)
    save_path = "data/urban_data.csv"
    df.to_csv(save_path, index=False)
    print(f"Data saved to {save_path}")
    print(df["risk_level"].value_counts())
