from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.services.anomaly_detection import AnomalyDetectionService
from app.database import get_db

router = APIRouter()


class TransactionData(BaseModel):
    transaction_id: str
    amount: float
    timestamp: datetime
    account_id: str
    merchant_id: str
    category: str
    location: str
    device_id: Optional[str] = None


class AnomalyDetectionRequest(BaseModel):
    transactions: List[TransactionData]
    entity_id: Optional[str] = None  # For entity-specific analysis


class AnomalyResponse(BaseModel):
    anomaly_id: str
    transaction_id: str
    is_anomaly: bool
    anomaly_score: float
    anomaly_type: str
    explanation: str
    timestamp: datetime


class AnomalyDetectionResponse(BaseModel):
    anomalies: List[AnomalyResponse]
    total_checked: int
    anomalies_found: int
    detection_timestamp: datetime


@router.post("/detect", response_model=AnomalyDetectionResponse)
async def detect_anomalies(request: AnomalyDetectionRequest, db=Depends(get_db)):
    """
    Detect anomalies in a batch of transactions using unsupervised ML
    """
    try:
        anomaly_service = AnomalyDetectionService(db)
        
        # Convert transactions to format expected by ML model
        transactions_data = [
            {
                "transaction_id": t.transaction_id,
                "amount": t.amount,
                "timestamp": t.timestamp,
                "account_id": t.account_id,
                "merchant_id": t.merchant_id,
                "category": t.category,
                "location": t.location,
                "device_id": t.device_id or "unknown"
            }
            for t in request.transactions
        ]
        
        # Detect anomalies
        results = await anomaly_service.detect_anomalies(
            transactions=transactions_data,
            entity_id=request.entity_id
        )
        
        anomalies = [
            AnomalyResponse(
                anomaly_id=str(uuid.uuid4()),
                transaction_id=result["transaction_id"],
                is_anomaly=result["is_anomaly"],
                anomaly_score=result["anomaly_score"],
                anomaly_type=result["anomaly_type"],
                explanation=result["explanation"],
                timestamp=result["timestamp"]
            )
            for result in results
            if result["is_anomaly"]
        ]
        
        return AnomalyDetectionResponse(
            anomalies=anomalies,
            total_checked=len(request.transactions),
            anomalies_found=len(anomalies),
            detection_timestamp=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting anomalies: {str(e)}")


@router.get("/history")
async def get_anomaly_history(
    limit: int = 100,
    entity_id: Optional[str] = None,
    db=Depends(get_db)
):
    """
    Get historical anomaly detections
    """
    try:
        anomaly_service = AnomalyDetectionService(db)
        history = await anomaly_service.get_anomaly_history(
            limit=limit,
            entity_id=entity_id
        )
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving anomaly history: {str(e)}")


@router.get("/stats")
async def get_anomaly_stats(db=Depends(get_db)):
    """
    Get anomaly detection statistics
    """
    try:
        anomaly_service = AnomalyDetectionService(db)
        stats = await anomaly_service.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving anomaly stats: {str(e)}")

