import React, { useState } from 'react';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function Insights() {
  const [formData, setFormData] = useState({
    entity_id: '',
    risk_score: '',
    risk_level: 'medium',
    factors: '',
    context: ''
  });
  
  const [insight, setInsight] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setInsight(null);

    try {
      const payload = {
        entity_id: formData.entity_id,
        risk_score: parseFloat(formData.risk_score) || 0.5,
        risk_level: formData.risk_level,
        factors: formData.factors.split(',').map(f => f.trim()).filter(f => f),
        context: formData.context
      };

      const response = await fetch(`${API_URL}/api/v1/insights/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error('Failed to generate insight');
      }

      const data = await response.json();
      setInsight(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>AI Insights & Explanations</h1>
      
      <div className="card">
        <h2>Generate Risk Explanation</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Entity ID *</label>
            <input
              type="text"
              name="entity_id"
              value={formData.entity_id}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label>Risk Score *</label>
            <input
              type="number"
              name="risk_score"
              value={formData.risk_score}
              onChange={handleChange}
              min="0"
              max="1"
              step="0.01"
              required
            />
          </div>

          <div className="form-group">
            <label>Risk Level *</label>
            <select
              name="risk_level"
              value={formData.risk_level}
              onChange={handleChange}
              required
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>

          <div className="form-group">
            <label>Risk Factors (comma-separated)</label>
            <input
              type="text"
              name="factors"
              value={formData.factors}
              onChange={handleChange}
              placeholder="e.g., High amount, Unusual time, New device"
            />
          </div>

          <div className="form-group">
            <label>Additional Context</label>
            <textarea
              name="context"
              value={formData.context}
              onChange={handleChange}
              placeholder="Additional context about the risk..."
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Generating Insight...' : 'Generate Insight'}
          </button>
        </form>
      </div>

      {error && <div className="error">{error}</div>}

      {insight && (
        <div className="card">
          <h2>AI-Generated Insight</h2>
          <div>
            <p><strong>Explanation:</strong></p>
            <p style={{ whiteSpace: 'pre-wrap', lineHeight: '1.6' }}>{insight.explanation}</p>
            
            {insight.key_findings && insight.key_findings.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <p><strong>Key Findings:</strong></p>
                <ul>
                  {insight.key_findings.map((finding, index) => (
                    <li key={index}>{finding}</li>
                  ))}
                </ul>
              </div>
            )}
            
            {insight.recommendations && insight.recommendations.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <p><strong>Recommendations:</strong></p>
                <ul>
                  {insight.recommendations.map((recommendation, index) => (
                    <li key={index}>{recommendation}</li>
                  ))}
                </ul>
              </div>
            )}
            
            <p style={{ marginTop: '1.5rem', color: '#666' }}>
              <strong>Confidence:</strong> {(insight.confidence * 100).toFixed(2)}%
            </p>
            <p style={{ color: '#666' }}>
              <strong>Generated At:</strong> {new Date(insight.generated_at).toLocaleString()}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

export default Insights;

