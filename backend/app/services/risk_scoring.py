import os
import json
from typing import Dict, List
from datetime import datetime
from app.models.risk_scoring_model import RiskScoringModel
from app.database import RiskScore

class RiskScoringService:
    """Service for risk scoring operations"""
    
    def __init__(self, db):
        self.db = db
        self.model = RiskScoringModel()
        self._load_model()
    
    def _load_model(self):
        """Load trained model"""
        model_path = os.getenv("MODEL_PATH", "models/risk_scoring_model.pkl")
        self.model.load(model_path)
    
    async def calculate_risk_score(self, entity_id: str, features: Dict) -> Dict:
        """Calculate risk score for an entity"""
        # Get prediction from ML model
        prediction = self.model.predict(features)
        
        # Store in database
        risk_score_record = RiskScore(
            risk_id=str(datetime.now().timestamp()),
            entity_id=entity_id,
            entity_type=features.get("entity_type", "unknown"),
            risk_score=prediction["risk_score"],
            risk_level=prediction["risk_level"],
            confidence=prediction["confidence"],
            factors=json.dumps(prediction["factors"]),
            timestamp=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        
        self.db.add(risk_score_record)
        self.db.commit()
        
        return {
            "risk_score": prediction["risk_score"],
            "risk_level": prediction["risk_level"],
            "confidence": prediction["confidence"],
            "factors": prediction["factors"]
        }
    
    async def get_entity_risk_score(self, entity_id: str) -> Dict:
        """Get latest risk score for an entity"""
        risk_score = self.db.query(RiskScore).filter(
            RiskScore.entity_id == entity_id
        ).order_by(RiskScore.timestamp.desc()).first()
        
        if not risk_score:
            return None
        
        return {
            "risk_id": risk_score.risk_id,
            "risk_score": risk_score.risk_score,
            "risk_level": risk_score.risk_level,
            "confidence": risk_score.confidence,
            "factors": json.loads(risk_score.factors) if risk_score.factors else [],
            "timestamp": risk_score.timestamp
        }
    
    async def get_risk_history(self, entity_id: str, limit: int = 100) -> List[Dict]:
        """Get risk score history for an entity"""
        risk_scores = self.db.query(RiskScore).filter(
            RiskScore.entity_id == entity_id
        ).order_by(RiskScore.timestamp.desc()).limit(limit).all()
        
        return [
            {
                "risk_id": rs.risk_id,
                "risk_score": rs.risk_score,
                "risk_level": rs.risk_level,
                "timestamp": rs.timestamp.isoformat()
            }
            for rs in risk_scores
        ]

