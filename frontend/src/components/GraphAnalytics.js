import React, { useState } from 'react';
import Plot from 'react-plotly.js';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function GraphAnalytics() {
  const [entityId, setEntityId] = useState('');
  const [entityType, setEntityType] = useState('account');
  const [depth, setDepth] = useState(2);
  const [analysis, setAnalysis] = useState(null);
  const [graphData, setGraphData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setAnalysis(null);
    setGraphData(null);

    try {
      const [analysisRes, graphRes] = await Promise.all([
        fetch(`${API_URL}/api/v1/graph/analyze`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            entity_id: entityId,
            entity_type: entityType,
            depth: depth
          })
        }),
        fetch(`${API_URL}/api/v1/graph/visualize/${entityId}?depth=${depth}`)
      ]);

      if (!analysisRes.ok) {
        throw new Error('Failed to analyze relationships');
      }

      const analysisData = await analysisRes.json();
      setAnalysis(analysisData);

      if (graphRes.ok) {
        const graphDataRes = await graphRes.json();
        setGraphData(graphDataRes);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDetectRings = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_URL}/api/v1/graph/detect-rings`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ min_entities: 3 })
      });

      if (!response.ok) {
        throw new Error('Failed to detect fraud rings');
      }

      const data = await response.json();
      alert(`Detected ${data.rings_detected} fraud rings`);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Graph Analytics</h1>
      
      <div className="card">
        <h2>Analyze Entity Relationships</h2>
        <div className="form-group">
          <label>Entity ID *</label>
          <input
            type="text"
            value={entityId}
            onChange={(e) => setEntityId(e.target.value)}
            placeholder="Enter entity ID"
          />
        </div>

        <div className="form-group">
          <label>Entity Type *</label>
          <select value={entityType} onChange={(e) => setEntityType(e.target.value)}>
            <option value="account">Account</option>
            <option value="merchant">Merchant</option>
            <option value="customer">Customer</option>
          </select>
        </div>

        <div className="form-group">
          <label>Analysis Depth</label>
          <input
            type="number"
            value={depth}
            onChange={(e) => setDepth(parseInt(e.target.value))}
            min="1"
            max="5"
          />
        </div>

        <button 
          className="btn btn-primary" 
          onClick={handleAnalyze}
          disabled={loading || !entityId}
        >
          {loading ? 'Analyzing...' : 'Analyze Relationships'}
        </button>

        <button 
          className="btn btn-secondary" 
          onClick={handleDetectRings}
          disabled={loading}
          style={{ marginLeft: '1rem' }}
        >
          Detect Fraud Rings
        </button>
      </div>

      {error && <div className="error">{error}</div>}

      {analysis && (
        <div className="card">
          <h2>Analysis Results</h2>
          <p><strong>Risk Score:</strong> {(analysis.risk_score * 100).toFixed(2)}%</p>
          <p><strong>Related Entities:</strong> {analysis.related_entities.length}</p>
          
          <div>
            <h3>Network Metrics:</h3>
            <ul>
              <li><strong>Degree:</strong> {analysis.network_metrics.degree}</li>
              <li><strong>Connections:</strong> {analysis.network_metrics.connections}</li>
              <li><strong>Centrality:</strong> {(analysis.network_metrics.centrality * 100).toFixed(2)}%</li>
            </ul>
          </div>

          {analysis.suspicious_patterns.length > 0 && (
            <div>
              <h3>Suspicious Patterns:</h3>
              <ul>
                {analysis.suspicious_patterns.map((pattern, index) => (
                  <li key={index} style={{ color: '#dc3545' }}>{pattern}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {graphData && graphData.nodes && graphData.nodes.length > 0 && (
        <div className="card">
          <h2>Graph Visualization</h2>
          <p>Nodes: {graphData.nodes.length}, Edges: {graphData.edges.length}</p>
          {/* Graph visualization would go here */}
        </div>
      )}
    </div>
  );
}

export default GraphAnalytics;

