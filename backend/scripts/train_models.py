import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
from app.models.risk_scoring_model import RiskScoringModel
from app.models.anomaly_detection_model import AnomalyDetectionModel

def generate_synthetic_training_data(n_samples=1000):
    """Generate synthetic training data for risk scoring"""
    np.random.seed(42)
    
    # Generate features
    data = {
        "entity_type": np.random.choice([0, 1, 2, 3], n_samples),
        "transaction_amount": np.random.exponential(100, n_samples),
        "transaction_type": np.random.randint(0, 1000, n_samples),
        "account_balance": np.random.normal(5000, 2000, n_samples),
        "historical_transactions": np.random.poisson(10, n_samples),
        "time_of_day": np.random.randint(0, 24, n_samples),
        "day_of_week": np.random.randint(0, 7, n_samples),
        "merchant_category": np.random.randint(0, 1000, n_samples),
        "geographic_location": np.random.randint(0, 1000, n_samples),
        "device_fingerprint": np.random.randint(0, 1000, n_samples),
        "ip_address": np.random.randint(0, 1000, n_samples),
    }
    
    # Generate labels (0 = low risk, 1 = high risk)
    # Higher risk for: large amounts, unusual times, low balance, few transactions
    risk_scores = (
        (data["transaction_amount"] > 500).astype(int) * 0.35 +
        (data["time_of_day"] < 6).astype(int) * 0.25 +
        (data["time_of_day"] > 22).astype(int) * 0.25 +
        (data["historical_transactions"] < 5).astype(int) * 0.2 +
        (data["account_balance"] < data["transaction_amount"]).astype(int) * 0.3 +
        ((data["day_of_week"] >= 5)).astype(int) * 0.15 +
        np.random.random(n_samples) * 0.2
    )
    
    # More aggressive labeling - anything above 0.4 is high risk
    labels = (risk_scores > 0.4).astype(int)
    
    # Build feature matrix correctly
    X = np.array([
        [
            data["entity_type"][i],
            data["transaction_amount"][i],
            data["transaction_type"][i],
            data["account_balance"][i],
            data["historical_transactions"][i],
            data["time_of_day"][i],
            data["day_of_week"][i],
            data["merchant_category"][i],
            data["geographic_location"][i],
            data["device_fingerprint"][i],
            data["ip_address"][i]
        ]
        for i in range(n_samples)
    ])
    y = labels
    
    return X, y


def generate_anomaly_training_data(n_samples=1000):
    """Generate synthetic training data for anomaly detection"""
    np.random.seed(42)
    
    # Generate normal transactions
    normal_data = []
    for i in range(int(n_samples * 0.9)):
        normal_data.append([
            np.random.normal(100, 30),  # amount
            np.random.randint(0, 1000),  # account_id hash
            np.random.randint(0, 1000),  # merchant_id hash
            np.random.randint(0, 100),   # category hash
            np.random.randint(0, 100),   # location hash
            np.random.randint(0, 1000),  # device_id hash
            np.random.randint(9, 18),    # hour (normal business hours)
            np.random.randint(0, 5),     # day of week (weekdays)
        ])
    
    # Generate anomalous transactions
    anomaly_data = []
    for i in range(int(n_samples * 0.1)):
        anomaly_data.append([
            np.random.exponential(1000),  # Very large amounts
            np.random.randint(0, 1000),
            np.random.randint(0, 1000),
            np.random.randint(0, 100),
            np.random.randint(0, 100),
            np.random.randint(0, 1000),
            np.random.randint(0, 6),      # Unusual hours
            np.random.randint(5, 7),      # Weekend
        ])
    
    X = np.array(normal_data + anomaly_data)
    
    return X


def train_risk_scoring_model():
    """Train risk scoring model"""
    print("Generating training data for risk scoring...")
    X, y = generate_synthetic_training_data(n_samples=2000)
    
    print("Training risk scoring model...")
    model = RiskScoringModel()
    model.train(X, y)
    
    # Ensure models directory exists
    os.makedirs("models", exist_ok=True)
    
    model_path = "models/risk_scoring_model.pkl"
    model.save(model_path)
    print(f"Risk scoring model saved to {model_path}")
    
    # Test prediction
    test_features = {
        "entity_type": "transaction",
        "transaction_amount": 1000,
        "transaction_type": "purchase",
        "account_balance": 5000,
        "historical_transactions": 5,
        "time_of_day": 3,
        "day_of_week": 6,
        "merchant_category": "electronics",
        "geographic_location": "unknown",
        "device_fingerprint": "new_device",
        "ip_address": "unknown"
    }
    
    prediction = model.predict(test_features)
    print(f"Test prediction: {prediction}")


def train_anomaly_detection_model():
    """Train anomaly detection model"""
    print("Generating training data for anomaly detection...")
    X = generate_anomaly_training_data(n_samples=2000)
    
    print("Training anomaly detection model...")
    model = AnomalyDetectionModel()
    model.train(X)
    
    # Ensure models directory exists
    os.makedirs("models", exist_ok=True)
    
    model_path = "models/anomaly_detection_model.pkl"
    model.save(model_path)
    print(f"Anomaly detection model saved to {model_path}")
    
    # Test prediction
    test_transactions = [
        {
            "transaction_id": "test_1",
            "amount": 5000,
            "account_id": "acc_1",
            "merchant_id": "merch_1",
            "category": "electronics",
            "location": "unknown",
            "device_id": "device_1",
            "timestamp": datetime.now()
        }
    ]
    
    predictions = model.predict(test_transactions)
    print(f"Test prediction: {predictions}")


if __name__ == "__main__":
    print("Training AI RiskGuard models...")
    print("=" * 50)
    
    train_risk_scoring_model()
    print()
    train_anomaly_detection_model()
    
    print("=" * 50)
    print("Model training completed!")

