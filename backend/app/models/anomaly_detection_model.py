import pickle
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import os
from typing import Dict, List
from datetime import datetime

class AnomalyDetectionModel:
    """Unsupervised ML model for anomaly detection"""
    
    def __init__(self):
        self.model = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def _extract_features(self, transaction: Dict) -> np.ndarray:
        """Extract numerical features from transaction"""
        feature_vector = [
            transaction.get("amount", 0),
            hash(transaction.get("account_id", "unknown")) % 1000,
            hash(transaction.get("merchant_id", "unknown")) % 1000,
            hash(transaction.get("category", "unknown")) % 1000,
            hash(transaction.get("location", "unknown")) % 1000,
            hash(transaction.get("device_id", "unknown")) % 1000,
            transaction.get("timestamp", datetime.now()).hour if isinstance(transaction.get("timestamp"), datetime) else 12,
            transaction.get("timestamp", datetime.now()).weekday() if isinstance(transaction.get("timestamp"), datetime) else 1,
        ]
        
        return np.array(feature_vector).reshape(1, -1)
    
    def predict(self, transactions: List[Dict]) -> List[Dict]:
        """Predict anomalies in transactions"""
        if not self.is_trained:
            # Return default predictions if model not trained
            return [
                {
                    "transaction_id": t.get("transaction_id", "unknown"),
                    "is_anomaly": False,
                    "anomaly_score": 0.5,
                    "anomaly_type": "unknown",
                    "explanation": "Model not yet trained"
                }
                for t in transactions
            ]
        
        # Extract features for all transactions
        feature_matrix = np.vstack([self._extract_features(t) for t in transactions])
        feature_matrix_scaled = self.scaler.transform(feature_matrix)
        
        # Predict anomalies
        predictions = self.model.predict(feature_matrix_scaled)
        anomaly_scores = self.model.score_samples(feature_matrix_scaled)
        
        results = []
        for i, transaction in enumerate(transactions):
            is_anomaly = predictions[i] == -1
            score = float(anomaly_scores[i])
            
            # Normalize score to 0-1 range (lower = more anomalous)
            normalized_score = 1 / (1 + np.exp(-score))
            
            # Determine anomaly type
            anomaly_type = self._classify_anomaly_type(transaction, normalized_score)
            
            results.append({
                "transaction_id": transaction.get("transaction_id", "unknown"),
                "is_anomaly": bool(is_anomaly),
                "anomaly_score": normalized_score,
                "anomaly_type": anomaly_type,
                "explanation": self._generate_explanation(transaction, normalized_score, anomaly_type),
                "timestamp": transaction.get("timestamp", datetime.now())
            })
        
        return results
    
    def _classify_anomaly_type(self, transaction: Dict, score: float) -> str:
        """Classify the type of anomaly"""
        amount = transaction.get("amount", 0)
        
        if score > 0.8:
            return "high_amount_deviation"
        elif score > 0.6:
            return "unusual_pattern"
        elif score > 0.4:
            return "suspicious_location"
        else:
            return "minor_deviation"
    
    def _generate_explanation(self, transaction: Dict, score: float, anomaly_type: str) -> str:
        """Generate explanation for anomaly"""
        explanations = {
            "high_amount_deviation": f"Transaction amount (${transaction.get('amount', 0):.2f}) significantly deviates from normal patterns",
            "unusual_pattern": f"Transaction shows unusual patterns compared to historical behavior",
            "suspicious_location": f"Transaction location or merchant category appears suspicious",
            "minor_deviation": f"Minor deviation detected in transaction patterns"
        }
        
        return explanations.get(anomaly_type, "Anomaly detected")
    
    def train(self, X: np.ndarray):
        """Train the model"""
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self.is_trained = True
    
    def save(self, filepath: str):
        """Save model to file"""
        model_data = {
            "model": self.model,
            "scaler": self.scaler,
            "is_trained": self.is_trained
        }
        with open(filepath, "wb") as f:
            pickle.dump(model_data, f)
    
    def load(self, filepath: str):
        """Load model from file"""
        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                model_data = pickle.load(f)
                self.model = model_data["model"]
                self.scaler = model_data["scaler"]
                self.is_trained = model_data["is_trained"]

