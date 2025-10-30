from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

from app.services.graph_analytics import GraphAnalyticsService
from app.neo4j_client import get_neo4j_client

router = APIRouter()


class GraphAnalysisRequest(BaseModel):
    entity_id: str
    entity_type: str  # "account", "merchant", "customer"
    depth: int = 2  # How many degrees of separation to analyze


class RelationshipAnalysis(BaseModel):
    entity_id: str
    entity_type: str
    related_entities: List[Dict]
    suspicious_patterns: List[str]
    risk_score: float
    network_metrics: Dict


class FraudRingDetection(BaseModel):
    ring_id: str
    entities: List[str]
    pattern_type: str
    description: str
    risk_level: str
    detected_at: datetime


@router.post("/analyze", response_model=RelationshipAnalysis)
async def analyze_relationships(
    request: GraphAnalysisRequest,
    neo4j=Depends(get_neo4j_client)
):
    """
    Analyze entity relationships using graph database
    """
    try:
        graph_service = GraphAnalyticsService(neo4j)
        
        analysis = await graph_service.analyze_entity_relationships(
            entity_id=request.entity_id,
            entity_type=request.entity_type,
            depth=request.depth
        )
        
        return RelationshipAnalysis(
            entity_id=request.entity_id,
            entity_type=request.entity_type,
            related_entities=analysis["related_entities"],
            suspicious_patterns=analysis["suspicious_patterns"],
            risk_score=analysis["risk_score"],
            network_metrics=analysis["network_metrics"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing relationships: {str(e)}")


@router.get("/visualize/{entity_id}")
async def visualize_graph(
    entity_id: str,
    depth: int = 2,
    neo4j=Depends(get_neo4j_client)
):
    """
    Get graph visualization data for an entity
    """
    try:
        graph_service = GraphAnalyticsService(neo4j)
        graph_data = await graph_service.get_visualization_data(
            entity_id=entity_id,
            depth=depth
        )
        return graph_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating visualization: {str(e)}")


@router.post("/detect-rings")
async def detect_fraud_rings(
    min_entities: int = 3,
    neo4j=Depends(get_neo4j_client)
):
    """
    Detect fraud rings and circular money flows
    """
    try:
        graph_service = GraphAnalyticsService(neo4j)
        rings = await graph_service.detect_fraud_rings(min_entities=min_entities)
        
        return {
            "rings_detected": len(rings),
            "rings": [
                FraudRingDetection(
                    ring_id=ring["ring_id"],
                    entities=ring["entities"],
                    pattern_type=ring["pattern_type"],
                    description=ring["description"],
                    risk_level=ring["risk_level"],
                    detected_at=datetime.utcnow()
                ).dict()
                for ring in rings
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting fraud rings: {str(e)}")


@router.get("/patterns/{entity_id}")
async def get_suspicious_patterns(
    entity_id: str,
    neo4j=Depends(get_neo4j_client)
):
    """
    Get suspicious patterns detected for an entity
    """
    try:
        graph_service = GraphAnalyticsService(neo4j)
        patterns = await graph_service.get_suspicious_patterns(entity_id)
        return {"entity_id": entity_id, "patterns": patterns}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving patterns: {str(e)}")

