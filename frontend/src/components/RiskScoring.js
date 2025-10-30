import React, { useState } from 'react';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function RiskScoring() {
  const [formData, setFormData] = useState({
    entity_id: '',
    entity_type: 'transaction',
    transaction_amount: '',
    transaction_type: '',
    account_balance: '',
    historical_transactions: '',
    time_of_day: '',
    day_of_week: '',
    merchant_category: '',
    geographic_location: '',
    device_fingerprint: '',
    ip_address: ''
  });
  
  const [result, setResult] = useState(null);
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
    setResult(null);

    try {
      const payload = {
        ...formData,
        transaction_amount: formData.transaction_amount ? parseFloat(formData.transaction_amount) : null,
        account_balance: formData.account_balance ? parseFloat(formData.account_balance) : null,
        historical_transactions: formData.historical_transactions ? parseInt(formData.historical_transactions) : null,
        time_of_day: formData.time_of_day ? parseInt(formData.time_of_day) : null,
        day_of_week: formData.day_of_week ? parseInt(formData.day_of_week) : null
      };

      const response = await fetch(`${API_URL}/api/v1/risk/score`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error('Failed to calculate risk score');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Risk Scoring</h1>
      
      <div className="card">
        <h2>Calculate Risk Score</h2>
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
            <label>Entity Type *</label>
            <select
              name="entity_type"
              value={formData.entity_type}
              onChange={handleChange}
              required
            >
              <option value="transaction">Transaction</option>
              <option value="account">Account</option>
              <option value="merchant">Merchant</option>
              <option value="customer">Customer</option>
            </select>
          </div>

          <div className="form-group">
            <label>Transaction Amount</label>
            <input
              type="number"
              name="transaction_amount"
              value={formData.transaction_amount}
              onChange={handleChange}
              step="0.01"
            />
          </div>

          <div className="form-group">
            <label>Transaction Type</label>
            <input
              type="text"
              name="transaction_type"
              value={formData.transaction_type}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Account Balance</label>
            <input
              type="number"
              name="account_balance"
              value={formData.account_balance}
              onChange={handleChange}
              step="0.01"
            />
          </div>

          <div className="form-group">
            <label>Historical Transactions</label>
            <input
              type="number"
              name="historical_transactions"
              value={formData.historical_transactions}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Time of Day (0-23)</label>
            <input
              type="number"
              name="time_of_day"
              value={formData.time_of_day}
              onChange={handleChange}
              min="0"
              max="23"
            />
          </div>

          <div className="form-group">
            <label>Day of Week (0-6)</label>
            <input
              type="number"
              name="day_of_week"
              value={formData.day_of_week}
              onChange={handleChange}
              min="0"
              max="6"
            />
          </div>

          <div className="form-group">
            <label>Merchant Category</label>
            <input
              type="text"
              name="merchant_category"
              value={formData.merchant_category}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>Geographic Location</label>
            <input
              type="text"
              name="geographic_location"
              value={formData.geographic_location}
              onChange={handleChange}
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Calculating...' : 'Calculate Risk Score'}
          </button>
        </form>
      </div>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="card">
          <h2>Risk Score Result</h2>
          <div>
            <p><strong>Risk Score:</strong> {(result.risk_score * 100).toFixed(2)}%</p>
            <p>
              <strong>Risk Level:</strong>{' '}
              <span className={`risk-badge risk-${result.risk_level}`}>
                {result.risk_level.toUpperCase()}
              </span>
            </p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(2)}%</p>
            <p><strong>Key Factors:</strong></p>
            <ul>
              {result.factors.map((factor, index) => (
                <li key={index}>{factor}</li>
              ))}
            </ul>
            <p><strong>Timestamp:</strong> {new Date(result.timestamp).toLocaleString()}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default RiskScoring;

