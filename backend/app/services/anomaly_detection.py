import json
from typing import Dict, List
from datetime import datetime
from app.models.anomaly_detection_model import AnomalyDetectionModel
from app.database import AnomalyDetection

class AnomalyDetectionService:
    """Service for anomaly detection operations"""
    
    def __init__(self, db):
        self.db = db
        self.model = AnomalyDetectionModel()
        self._load_model()
    
    def _load_model(self):
        """Load trained model"""
        import os
        model_path = os.getenv("ANOMALY_MODEL_PATH", "models/anomaly_detection_model.pkl")
        self.model.load(model_path)
    
    async def detect_anomalies(self, transactions: List[Dict], entity_id: str = None) -> List[Dict]:
        """Detect anomalies in transactions"""
        # Get predictions from ML model
        predictions = self.model.predict(transactions)
        
        # Store in database
        for pred in predictions:
            if pred["is_anomaly"]:
                anomaly_record = AnomalyDetection(
                    anomaly_id=str(datetime.now().timestamp()) + "_" + pred["transaction_id"],
                    transaction_id=pred["transaction_id"],
                    entity_id=entity_id or pred["transaction_id"],
                    is_anomaly=True,
                    anomaly_score=pred["anomaly_score"],
                    anomaly_type=pred["anomaly_type"],
                    explanation=pred["explanation"],
                    timestamp=pred["timestamp"],
                    created_at=datetime.utcnow()
                )
                self.db.add(anomaly_record)
        
        self.db.commit()
        
        return predictions
    
    async def get_anomaly_history(self, limit: int = 100, entity_id: str = None) -> List[Dict]:
        """Get anomaly detection history"""
        query = self.db.query(AnomalyDetection)
        
        if entity_id:
            query = query.filter(AnomalyDetection.entity_id == entity_id)
        
        anomalies = query.order_by(AnomalyDetection.timestamp.desc()).limit(limit).all()
        
        return [
            {
                "anomaly_id": a.anomaly_id,
                "transaction_id": a.transaction_id,
                "is_anomaly": a.is_anomaly,
                "anomaly_score": a.anomaly_score,
                "anomaly_type": a.anomaly_type,
                "explanation": a.explanation,
                "timestamp": a.timestamp.isoformat()
            }
            for a in anomalies
        ]
    
    async def get_statistics(self) -> Dict:
        """Get anomaly detection statistics"""
        total_detections = self.db.query(AnomalyDetection).count()
        anomalies_found = self.db.query(AnomalyDetection).filter(
            AnomalyDetection.is_anomaly == True
        ).count()
        
        return {
            "total_detections": total_detections,
            "anomalies_found": anomalies_found,
            "anomaly_rate": anomalies_found / total_detections if total_detections > 0 else 0
        }

