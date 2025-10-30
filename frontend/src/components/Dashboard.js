import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function Dashboard() {
  const [stats, setStats] = useState({
    totalRiskScores: 0,
    highRiskCount: 0,
    anomaliesDetected: 0,
    fraudRingsDetected: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Fetch various stats
      const [riskRes, anomalyRes, graphRes] = await Promise.all([
        fetch(`${API_URL}/api/v1/risk/history/sample`, { method: 'GET' }).catch(() => null),
        fetch(`${API_URL}/api/v1/anomaly/stats`).catch(() => null),
        fetch(`${API_URL}/api/v1/graph/detect-rings`).catch(() => null)
      ]);

      const riskData = riskRes?.ok ? await riskRes.json() : null;
      const anomalyData = anomalyRes?.ok ? await anomalyRes.json() : null;
      const graphData = graphRes?.ok ? await graphRes.json() : null;

      setStats({
        totalRiskScores: riskData?.total || 0,
        highRiskCount: riskData?.high_risk || 0,
        anomaliesDetected: anomalyData?.anomalies_found || 0,
        fraudRingsDetected: graphData?.rings_detected || 0
      });
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  return (
    <div>
      <h1>Dashboard Overview</h1>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Risk Scores</h3>
          <div className="value">{stats.totalRiskScores}</div>
        </div>
        <div className="stat-card">
          <h3>High Risk Cases</h3>
          <div className="value">{stats.highRiskCount}</div>
        </div>
        <div className="stat-card">
          <h3>Anomalies Detected</h3>
          <div className="value">{stats.anomaliesDetected}</div>
        </div>
        <div className="stat-card">
          <h3>Fraud Rings</h3>
          <div className="value">{stats.fraudRingsDetected}</div>
        </div>
      </div>

      <div className="card">
        <h2>Risk Score Distribution</h2>
        <Plot
          data={[
            {
              x: ['Low', 'Medium', 'High'],
              y: [
                stats.totalRiskScores - stats.highRiskCount - Math.floor(stats.totalRiskScores * 0.3),
                Math.floor(stats.totalRiskScores * 0.3),
                stats.highRiskCount
              ],
              type: 'bar',
              marker: {
                color: ['#28a745', '#ffc107', '#dc3545']
              }
            }
          ]}
          layout={{
            title: 'Risk Level Distribution',
            xaxis: { title: 'Risk Level' },
            yaxis: { title: 'Count' },
            height: 400
          }}
        />
      </div>
    </div>
  );
}

export default Dashboard;

