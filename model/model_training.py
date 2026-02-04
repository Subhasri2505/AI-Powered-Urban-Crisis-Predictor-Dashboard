import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

def generate_multi_risk_data(num_samples=2000):
    """
    Generates synthetic training data for multiple urban crisis types.
    """
    np.random.seed(42)
    
    data = {
        'temp': np.random.uniform(20, 45, num_samples),
        'humidity': np.random.uniform(30, 95, num_samples),
        'rainfall': np.random.uniform(0, 100, num_samples),
        'complaint_intensity': np.random.uniform(0, 200, num_samples),
        'traffic_index': np.random.uniform(1, 10, num_samples),
        'electricity_load': np.random.uniform(20, 100, num_samples),
        'news_intensity': np.random.uniform(0, 100, num_samples),
        'groundwater_level': np.random.uniform(5, 60, num_samples),
        'hospital_occupancy': np.random.uniform(30, 100, num_samples),
        'air_quality_index': np.random.uniform(50, 400, num_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Heuristic logic for different risks
    def get_water_risk(row):
        score = 0
        if row['groundwater_level'] > 45: score += 4
        if row['temp'] > 40: score += 2
        if row['rainfall'] < 5: score += 2
        return 2 if score >= 6 else (1 if score >= 3 else 0)

    def get_traffic_risk(row):
        score = 0
        if row['traffic_index'] > 8: score += 5
        if row['rainfall'] > 20: score += 2
        if row['news_intensity'] > 60: score += 1
        return 2 if score >= 6 else (1 if score >= 3 else 0)

    def get_power_risk(row):
        score = 0
        if row['electricity_load'] > 90: score += 5
        if row['temp'] > 38: score += 2
        if row['complaint_intensity'] > 150: score += 1
        return 2 if score >= 6 else (1 if score >= 3 else 0)

    def get_health_risk(row):
        score = 0
        if row['hospital_occupancy'] > 90: score += 4
        if row['air_quality_index'] > 250: score += 3
        if row['humidity'] > 85 and row['temp'] > 30: score += 2
        return 2 if score >= 6 else (1 if score >= 3 else 0)

    df['water_risk'] = df.apply(get_water_risk, axis=1)
    df['traffic_risk'] = df.apply(get_traffic_risk, axis=1)
    df['power_risk'] = df.apply(get_power_risk, axis=1)
    df['health_risk'] = df.apply(get_health_risk, axis=1)
    
    return df

def train_and_save_models():
    print("Generating enhanced multi-risk data...")
    df = generate_multi_risk_data(3000)
    
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/training_data_enhanced.csv', index=False)
    
    X = df.drop(['water_risk', 'traffic_risk', 'power_risk', 'health_risk'], axis=1)
    
    models = {}
    for risk_type in ['water_risk', 'traffic_risk', 'power_risk', 'health_risk']:
        print(f"Training model for {risk_type}...")
        y = df[risk_type]
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X, y)
        models[risk_type] = model
    
    os.makedirs('model', exist_ok=True)
    joblib.dump(models, 'model/multi_crisis_models.pkl')
    print("Multi-risk models saved successfully.")

if __name__ == "__main__":
    train_and_save_models()
