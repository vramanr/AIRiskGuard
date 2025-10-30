from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from app.services.feedback_learning import FeedbackLearningService
from app.database import get_db

router = APIRouter()


class FeedbackRequest(BaseModel):
    risk_id: str
    entity_id: str
    predicted_risk_score: float
    actual_outcome: str  # "fraud", "legitimate", "false_positive", "false_negative"
    auditor_notes: Optional[str] = None
    corrected_risk_score: Optional[float] = None


class FeedbackResponse(BaseModel):
    feedback_id: str
    risk_id: str
    status: str
    impact: str
    timestamp: datetime


class RetrainRequest(BaseModel):
    model_type: str  # "risk_scoring", "anomaly_detection", "both"
    use_recent_feedback_only: bool = False


@router.post("", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest, db=Depends(get_db)):
    """
    Submit auditor feedback for model improvement
    """
    try:
        feedback_service = FeedbackLearningService(db)
        
        feedback_id = await feedback_service.submit_feedback(
            risk_id=request.risk_id,
            entity_id=request.entity_id,
            predicted_risk_score=request.predicted_risk_score,
            actual_outcome=request.actual_outcome,
            auditor_notes=request.auditor_notes,
            corrected_risk_score=request.corrected_risk_score
        )
        
        return FeedbackResponse(
            feedback_id=feedback_id,
            risk_id=request.risk_id,
            status="recorded",
            impact="Will be used in next model retraining",
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")


@router.get("/stats")
async def get_feedback_stats(db=Depends(get_db)):
    """
    Get feedback statistics
    """
    try:
        feedback_service = FeedbackLearningService(db)
        stats = await feedback_service.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving feedback stats: {str(e)}")


@router.post("/retrain")
async def trigger_retraining(request: RetrainRequest, db=Depends(get_db)):
    """
    Trigger model retraining with feedback data
    """
    try:
        feedback_service = FeedbackLearningService(db)
        
        result = await feedback_service.retrain_models(
            model_type=request.model_type,
            use_recent_feedback_only=request.use_recent_feedback_only
        )
        
        return {
            "status": "retraining_started",
            "model_type": request.model_type,
            "training_samples": result["training_samples"],
            "estimated_time": result["estimated_time"],
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering retraining: {str(e)}")


@router.get("/accuracy")
async def get_model_accuracy(db=Depends(get_db)):
    """
    Get model accuracy metrics based on feedback
    """
    try:
        feedback_service = FeedbackLearningService(db)
        accuracy = await feedback_service.calculate_accuracy_metrics()
        return accuracy
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving accuracy metrics: {str(e)}")

