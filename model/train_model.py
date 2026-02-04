import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

def train_model():
    print("Loading data...")
    try:
        data = pd.read_csv("data/urban_data.csv")
    except FileNotFoundError:
        print("Error: data/urban_data.csv not found. Run data/generate_data.py first.")
        return

    # Features and Target
    X = data.drop("risk_level", axis=1)
    y = data["risk_level"]
    
    # Split Data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Initialize Model
    # Random Forest is chosen for its robustness and ability to handle non-linear relationships
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    print("Training Random Forest Classifier...")
    rf_model.fit(X_train, y_train)
    
    # Evaluate
    predictions = rf_model.predict(X_test)
    acc = accuracy_score(y_test, predictions)
    print(f"Model Accuracy: {acc:.2f}")
    print("\nClassification Report:")
    print(classification_report(y_test, predictions))
    
    # Save Model
    save_path = "model/crisis_model.pkl"
    joblib.dump(rf_model, save_path)
    print(f"Model saved to {save_path}")

if __name__ == "__main__":
    train_model()
