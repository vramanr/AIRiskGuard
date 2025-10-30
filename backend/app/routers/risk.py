from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.services.risk_scoring import RiskScoringService
from app.database import get_db

router = APIRouter()


class RiskScoreRequest(BaseModel):
    entity_id: str
    entity_type: str  # "transaction", "account", "merchant", "customer"
    transaction_amount: Optional[float] = None
    transaction_type: Optional[str] = None
    account_balance: Optional[float] = None
    historical_transactions: Optional[int] = None
    time_of_day: Optional[int] = None
    day_of_week: Optional[int] = None
    merchant_category: Optional[str] = None
    geographic_location: Optional[str] = None
    device_fingerprint: Optional[str] = None
    ip_address: Optional[str] = None


class RiskScoreResponse(BaseModel):
    risk_id: str
    entity_id: str
    risk_score: float
    risk_level: str
    confidence: float
    factors: List[str]
    timestamp: datetime


@router.post("/score", response_model=RiskScoreResponse)
async def score_risk(request: RiskScoreRequest, db=Depends(get_db)):
    """
    Calculate risk score for an entity (transaction, account, merchant, customer)
    """
    try:
        risk_service = RiskScoringService(db)
        
        # Prepare features for ML model
        features = {
            "entity_type": request.entity_type,
            "transaction_amount": request.transaction_amount or 0,
            "transaction_type": request.transaction_type or "unknown",
            "account_balance": request.account_balance or 0,
            "historical_transactions": request.historical_transactions or 0,
            "time_of_day": request.time_of_day or 12,
            "day_of_week": request.day_of_week or 1,
            "merchant_category": request.merchant_category or "unknown",
            "geographic_location": request.geographic_location or "unknown",
            "device_fingerprint": request.device_fingerprint or "unknown",
            "ip_address": request.ip_address or "unknown"
        }
        
        # Get risk score from ML model
        result = await risk_service.calculate_risk_score(
            entity_id=request.entity_id,
            features=features
        )
        
        return RiskScoreResponse(
            risk_id=str(uuid.uuid4()),
            entity_id=request.entity_id,
            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            confidence=result["confidence"],
            factors=result["factors"],
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating risk score: {str(e)}")


@router.get("/score/{entity_id}", response_model=RiskScoreResponse)
async def get_entity_risk_score(entity_id: str, db=Depends(get_db)):
    """
    Get the current risk score for an entity
    """
    try:
        risk_service = RiskScoringService(db)
        risk_data = await risk_service.get_entity_risk_score(entity_id)
        
        if not risk_data:
            raise HTTPException(status_code=404, detail="Risk score not found")
        
        return RiskScoreResponse(
            risk_id=risk_data["risk_id"],
            entity_id=entity_id,
            risk_score=risk_data["risk_score"],
            risk_level=risk_data["risk_level"],
            confidence=risk_data["confidence"],
            factors=risk_data["factors"],
            timestamp=risk_data["timestamp"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving risk score: {str(e)}")


@router.get("/history/{entity_id}")
async def get_risk_history(entity_id: str, limit: int = 100, db=Depends(get_db)):
    """
    Get risk score history for an entity
    """
    try:
        risk_service = RiskScoringService(db)
        history = await risk_service.get_risk_history(entity_id, limit)
        return {"entity_id": entity_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving risk history: {str(e)}")

