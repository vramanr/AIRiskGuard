from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.services.llm_insights import LLMInsightsService
from app.database import get_db

router = APIRouter()


class InsightRequest(BaseModel):
    risk_id: Optional[str] = None
    entity_id: str
    risk_score: float
    risk_level: str
    factors: List[str]
    transaction_data: Optional[dict] = None
    anomaly_data: Optional[dict] = None
    context: Optional[str] = None


class InsightResponse(BaseModel):
    insight_id: str
    risk_id: Optional[str]
    entity_id: str
    explanation: str
    key_findings: List[str]
    recommendations: List[str]
    confidence: float
    generated_at: datetime


@router.post("/generate", response_model=InsightResponse)
async def generate_insight(request: InsightRequest, db=Depends(get_db)):
    """
    Generate human-readable explanation of risk using LLM
    """
    try:
        llm_service = LLMInsightsService()
        
        # Prepare context for LLM
        context = {
            "entity_id": request.entity_id,
            "risk_score": request.risk_score,
            "risk_level": request.risk_level,
            "factors": request.factors,
            "transaction_data": request.transaction_data,
            "anomaly_data": request.anomaly_data,
            "additional_context": request.context
        }
        
        # Generate insight using LLM
        insight = await llm_service.generate_insight(context)
        
        return InsightResponse(
            insight_id=str(uuid.uuid4()),
            risk_id=request.risk_id,
            entity_id=request.entity_id,
            explanation=insight["explanation"],
            key_findings=insight["key_findings"],
            recommendations=insight["recommendations"],
            confidence=insight["confidence"],
            generated_at=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insight: {str(e)}")


@router.get("/{risk_id}")
async def get_insight(risk_id: str, db=Depends(get_db)):
    """
    Get previously generated insight for a risk
    """
    try:
        llm_service = LLMInsightsService()
        insight = await llm_service.get_insight(risk_id)
        
        if not insight:
            raise HTTPException(status_code=404, detail="Insight not found")
        
        return insight
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving insight: {str(e)}")


@router.get("/entity/{entity_id}")
async def get_entity_insights(entity_id: str, limit: int = 10, db=Depends(get_db)):
    """
    Get all insights for an entity
    """
    try:
        llm_service = LLMInsightsService()
        insights = await llm_service.get_entity_insights(entity_id, limit)
        return {"entity_id": entity_id, "insights": insights}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving entity insights: {str(e)}")

