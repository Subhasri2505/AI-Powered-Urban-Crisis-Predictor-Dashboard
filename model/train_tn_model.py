import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

def train_tn_model():
    print("Loading TN Urban Data...")
    try:
        data = pd.read_csv("data/tn_urban_data.csv")
    except FileNotFoundError:
        print("Error: data/tn_urban_data.csv not found.")
        return

    # Features: Exclude 'city' (string) and 'risk_level' (target)
    # Ideally, we could encoding city, but for now we train a general model 
    # that works based on the underlying metrics (temp, rain) which are city-dependent.
    X = data[["temperature", "rainfall", "humidity", "traffic_density", "social_volume", "power_usage", "news_intensity"]]
    y = data["risk_level"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    acc = accuracy_score(y_test, clf.predict(X_test))
    print(f"TN Model Accuracy: {acc:.2f}")
    
    save_path = "model/tn_crisis_model.pkl"
    joblib.dump(clf, save_path)
    print(f"Model saved to {save_path}")

if __name__ == "__main__":
    train_tn_model()
