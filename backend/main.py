from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
from contextlib import asynccontextmanager

from app.database import init_db
from app.neo4j_client import init_neo4j
from app.routers import risk, anomaly, insights, graph, feedback


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    await init_neo4j()
    yield
    # Shutdown
    pass


app = FastAPI(
    title="AI RiskGuard API",
    description="Intelligent Financial Risk & Fraud Detection System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(risk.router, prefix="/api/v1/risk", tags=["Risk Scoring"])
app.include_router(anomaly.router, prefix="/api/v1/anomaly", tags=["Anomaly Detection"])
app.include_router(insights.router, prefix="/api/v1/insights", tags=["Insights & Explanations"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["Graph Analytics"])
app.include_router(feedback.router, prefix="/api/v1/feedback", tags=["Feedback & Learning"])


@app.get("/")
async def root():
    return {
        "message": "AI RiskGuard API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

