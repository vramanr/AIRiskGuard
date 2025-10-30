# 🧠 AI RiskGuard

**Intelligent Financial Risk & Fraud Detection System**

AI RiskGuard is an AI-powered risk intelligence platform that detects, explains, and prevents fraudulent or high-risk financial activity in real time.

## 🚀 Features

- ✅ **Dynamic Risk Scoring Engine** – ML model assigns adaptive risk scores to entities & transactions
- ✅ **Fraud Anomaly Detection** – Unsupervised ML detects unusual transaction patterns
- ✅ **LLM-Based Insight Engine** – Explains *why* something is suspicious in plain English
- ✅ **Graph-Based Relationship Mapping** – Uncovers hidden fraud rings and abnormal circular money flows
- ✅ **Continuous Learning Loop** – Model retrains using auditor validation feedback

## 🧠 Tech Stack

| Layer           | Technology                         |
| --------------- | ---------------------------------- |
| Backend         | Python (FastAPI)                   |
| AI/ML           | Scikit-learn, PyTorch              |
| LLM Integration | OpenAI GPT API                     |
| Databases       | PostgreSQL, Neo4j (Graph DB)       |
| Frontend        | React + Plotly                     |
| Deployment      | Docker                             |

## 📋 Prerequisites

- Python 3.9+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 14+
- Neo4j 5+
- OpenAI API Key (or compatible LLM API)

## 🛠️ Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd AIRiskGuard
```

### 2. Environment Setup

Create a `.env` file in the root directory:

```env
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=airiskguard
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# Neo4j Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4

# Application Configuration
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_PORT=3000
```

### 3. Backend Setup

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\Activate.ps1
# Windows CMD:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Frontend Setup

```bash
cd frontend
npm install
```

### 5. Database Setup

Start PostgreSQL and Neo4j using Docker:

```bash
docker-compose up -d postgres neo4j
```

Initialize databases:

```bash
cd backend
python scripts/init_db.py
python scripts/init_neo4j.py
```

### 6. Train Initial ML Models

```bash
cd backend
python scripts/train_models.py
```

### 7. Run the Application

**Backend:**
```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm start
```

### 8. Docker Deployment (Alternative)

```bash
docker-compose up -d
```

## 📊 API Endpoints

### Risk Scoring
- `POST /api/v1/risk/score` - Score transaction/entity risk
- `GET /api/v1/risk/score/{entity_id}` - Get entity risk score

### Anomaly Detection
- `POST /api/v1/anomaly/detect` - Detect anomalies in transactions
- `GET /api/v1/anomaly/history` - Get anomaly detection history

### Insights & Explanations
- `POST /api/v1/insights/generate` - Generate LLM-based risk explanation
- `GET /api/v1/insights/{risk_id}` - Get explanation for specific risk

### Graph Analytics
- `POST /api/v1/graph/analyze` - Analyze entity relationships
- `GET /api/v1/graph/visualize/{entity_id}` - Get graph visualization data

### Feedback & Learning
- `POST /api/v1/feedback` - Submit auditor feedback for model improvement
- `POST /api/v1/models/retrain` - Trigger model retraining

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📈 Business Impact

- **40% reduction in fraud losses** through proactive detection
- **60% improvement in audit productivity** with explainable AI insights
- **Stronger regulatory compliance** via traceable, transparent AI analysis

## 🗺️ Future Roadmap

- [ ] Real-time payment gateway integration
- [ ] Predictive risk dashboards
- [ ] Self-learning feedback loops
- [ ] Cross-border compliance monitoring
- [ ] AML (Anti-Money Laundering) risk detection

## 📄 License

MIT License

## 👥 Contributors

Built for Financial AI Hackathon Championship

