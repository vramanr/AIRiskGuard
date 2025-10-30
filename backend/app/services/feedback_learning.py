import json
from typing import Dict, List
from datetime import datetime
from app.database import Feedback

class FeedbackLearningService:
    """Service for feedback and continuous learning"""
    
    def __init__(self, db):
        self.db = db
    
    async def submit_feedback(
        self,
        risk_id: str,
        entity_id: str,
        predicted_risk_score: float,
        actual_outcome: str,
        auditor_notes: str = None,
        corrected_risk_score: float = None
    ) -> str:
        """Submit feedback for model improvement"""
        feedback_id = str(datetime.now().timestamp())
        
        feedback_record = Feedback(
            feedback_id=feedback_id,
            risk_id=risk_id,
            entity_id=entity_id,
            predicted_risk_score=predicted_risk_score,
            actual_outcome=actual_outcome,
            corrected_risk_score=corrected_risk_score or predicted_risk_score,
            auditor_notes=auditor_notes,
            timestamp=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        
        self.db.add(feedback_record)
        self.db.commit()
        
        return feedback_id
    
    async def get_statistics(self) -> Dict:
        """Get feedback statistics"""
        total_feedback = self.db.query(Feedback).count()
        
        false_positives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "false_positive"
        ).count()
        
        false_negatives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "false_negative"
        ).count()
        
        correct = self.db.query(Feedback).filter(
            Feedback.actual_outcome.in_(["fraud", "legitimate"])
        ).count()
        
        return {
            "total_feedback": total_feedback,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "correct_predictions": correct,
            "accuracy": correct / total_feedback if total_feedback > 0 else 0
        }
    
    async def retrain_models(
        self,
        model_type: str,
        use_recent_feedback_only: bool = False
    ) -> Dict:
        """Trigger model retraining"""
        # This would trigger actual model retraining
        # For now, return status
        
        feedback_count = self.db.query(Feedback).count()
        
        return {
            "training_samples": feedback_count,
            "estimated_time": "5-10 minutes",
            "status": "queued"
        }
    
    async def calculate_accuracy_metrics(self) -> Dict:
        """Calculate accuracy metrics"""
        stats = await self.get_statistics()
        
        return {
            "accuracy": stats["accuracy"],
            "precision": self._calculate_precision(),
            "recall": self._calculate_recall(),
            "f1_score": self._calculate_f1_score()
        }
    
    def _calculate_precision(self) -> float:
        """Calculate precision"""
        true_positives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "fraud"
        ).count()
        
        false_positives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "false_positive"
        ).count()
        
        total = true_positives + false_positives
        return true_positives / total if total > 0 else 0
    
    def _calculate_recall(self) -> float:
        """Calculate recall"""
        true_positives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "fraud"
        ).count()
        
        false_negatives = self.db.query(Feedback).filter(
            Feedback.actual_outcome == "false_negative"
        ).count()
        
        total = true_positives + false_negatives
        return true_positives / total if total > 0 else 0
    
    def _calculate_f1_score(self) -> float:
        """Calculate F1 score"""
        precision = self._calculate_precision()
        recall = self._calculate_recall()
        
        return 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

