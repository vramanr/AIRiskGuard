import React, { useState, useEffect } from 'react';
import './App.css';
import Dashboard from './components/Dashboard';
import RiskScoring from './components/RiskScoring';
import AnomalyDetection from './components/AnomalyDetection';
import GraphAnalytics from './components/GraphAnalytics';
import Insights from './components/Insights';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <div className="App">
      <header className="App-header">
        <h1>🧠 AI RiskGuard</h1>
        <p>Intelligent Financial Risk & Fraud Detection System</p>
      </header>
      
      <nav className="nav-tabs">
        <button 
          className={activeTab === 'dashboard' ? 'active' : ''}
          onClick={() => setActiveTab('dashboard')}
        >
          Dashboard
        </button>
        <button 
          className={activeTab === 'risk' ? 'active' : ''}
          onClick={() => setActiveTab('risk')}
        >
          Risk Scoring
        </button>
        <button 
          className={activeTab === 'anomaly' ? 'active' : ''}
          onClick={() => setActiveTab('anomaly')}
        >
          Anomaly Detection
        </button>
        <button 
          className={activeTab === 'graph' ? 'active' : ''}
          onClick={() => setActiveTab('graph')}
        >
          Graph Analytics
        </button>
        <button 
          className={activeTab === 'insights' ? 'active' : ''}
          onClick={() => setActiveTab('insights')}
        >
          Insights
        </button>
      </nav>

      <main className="main-content">
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'risk' && <RiskScoring />}
        {activeTab === 'anomaly' && <AnomalyDetection />}
        {activeTab === 'graph' && <GraphAnalytics />}
        {activeTab === 'insights' && <Insights />}
      </main>
    </div>
  );
}

export default App;

