import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import os
from typing import Dict, List
from datetime import datetime

class RiskScoringModel:
    """ML model for risk scoring"""
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def _extract_features(self, features: Dict) -> np.ndarray:
        """Extract numerical features from input"""
        # Convert categorical to numerical
        entity_type_map = {
            "transaction": 0,
            "account": 1,
            "merchant": 2,
            "customer": 3
        }
        
        feature_vector = [
            entity_type_map.get(features.get("entity_type", "transaction"), 0),
            features.get("transaction_amount", 0),
            hash(features.get("transaction_type", "unknown")) % 1000,
            features.get("account_balance", 0),
            features.get("historical_transactions", 0),
            features.get("time_of_day", 12),
            features.get("day_of_week", 1),
            hash(features.get("merchant_category", "unknown")) % 1000,
            hash(features.get("geographic_location", "unknown")) % 1000,
            hash(features.get("device_fingerprint", "unknown")) % 1000,
            hash(features.get("ip_address", "unknown")) % 1000,
        ]
        
        return np.array(feature_vector).reshape(1, -1)
    
    def predict(self, features: Dict) -> Dict:
        """Predict risk score"""
        if not self.is_trained:
            # Return default risk score if model not trained
            return {
                "risk_score": 0.5,
                "risk_level": "medium",
                "confidence": 0.5,
                "factors": ["Model not yet trained"]
            }
        
        feature_vector = self._extract_features(features)
        feature_vector_scaled = self.scaler.transform(feature_vector)
        
        # Get probability predictions
        probabilities = self.model.predict_proba(feature_vector_scaled)[0]
        
        # Risk score is probability of high risk (class 1)
        risk_score = float(probabilities[1]) if len(probabilities) > 1 else 0.5
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "high"
        elif risk_score >= 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Confidence based on probability spread
        confidence = float(abs(probabilities[0] - probabilities[1])) if len(probabilities) > 1 else 0.5
        
        # Extract important factors
        feature_importance = self.model.feature_importances_
        factors = self._get_factor_names(features, feature_importance)
        
        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence": confidence,
            "factors": factors
        }
    
    def _get_factor_names(self, features: Dict, importance: np.ndarray) -> List[str]:
        """Get names of important factors"""
        factor_names = [
            "Entity type",
            "Transaction amount",
            "Transaction type",
            "Account balance",
            "Historical transactions",
            "Time of day",
            "Day of week",
            "Merchant category",
            "Geographic location",
            "Device fingerprint",
            "IP address"
        ]
        
        # Get top 3 most important factors
        top_indices = np.argsort(importance)[-3:][::-1]
        factors = [factor_names[i] for i in top_indices if i < len(factor_names)]
        
        return factors[:3]
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the model"""
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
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

