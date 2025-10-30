import React, { useState } from 'react';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function AnomalyDetection() {
  const [transactions, setTransactions] = useState([
    {
      transaction_id: '',
      amount: '',
      timestamp: new Date().toISOString(),
      account_id: '',
      merchant_id: '',
      category: '',
      location: '',
      device_id: ''
    }
  ]);
  
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const addTransaction = () => {
    setTransactions([
      ...transactions,
      {
        transaction_id: '',
        amount: '',
        timestamp: new Date().toISOString(),
        account_id: '',
        merchant_id: '',
        category: '',
        location: '',
        device_id: ''
      }
    ]);
  };

  const updateTransaction = (index, field, value) => {
    const updated = [...transactions];
    updated[index][field] = value;
    setTransactions(updated);
  };

  const removeTransaction = (index) => {
    setTransactions(transactions.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const payload = {
        transactions: transactions.map(t => ({
          ...t,
          amount: parseFloat(t.amount) || 0,
          timestamp: t.timestamp
        }))
      };

      const response = await fetch(`${API_URL}/api/v1/anomaly/detect`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error('Failed to detect anomalies');
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Anomaly Detection</h1>
      
      <div className="card">
        <h2>Detect Anomalies</h2>
        <form onSubmit={handleSubmit}>
          {transactions.map((transaction, index) => (
            <div key={index} className="card" style={{ marginBottom: '1rem', border: '1px solid #ddd' }}>
              <h3>Transaction {index + 1}</h3>
              
              <div className="form-group">
                <label>Transaction ID *</label>
                <input
                  type="text"
                  value={transaction.transaction_id}
                  onChange={(e) => updateTransaction(index, 'transaction_id', e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Amount *</label>
                <input
                  type="number"
                  value={transaction.amount}
                  onChange={(e) => updateTransaction(index, 'amount', e.target.value)}
                  step="0.01"
                  required
                />
              </div>

              <div className="form-group">
                <label>Account ID *</label>
                <input
                  type="text"
                  value={transaction.account_id}
                  onChange={(e) => updateTransaction(index, 'account_id', e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Merchant ID *</label>
                <input
                  type="text"
                  value={transaction.merchant_id}
                  onChange={(e) => updateTransaction(index, 'merchant_id', e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Category *</label>
                <input
                  type="text"
                  value={transaction.category}
                  onChange={(e) => updateTransaction(index, 'category', e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Location</label>
                <input
                  type="text"
                  value={transaction.location}
                  onChange={(e) => updateTransaction(index, 'location', e.target.value)}
                />
              </div>

              {transactions.length > 1 && (
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => removeTransaction(index)}
                >
                  Remove Transaction
                </button>
              )}
            </div>
          ))}

          <button
            type="button"
            className="btn btn-secondary"
            onClick={addTransaction}
            style={{ marginRight: '1rem' }}
          >
            Add Transaction
          </button>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Detecting Anomalies...' : 'Detect Anomalies'}
          </button>
        </form>
      </div>

      {error && <div className="error">{error}</div>}

      {results && (
        <div className="card">
          <h2>Detection Results</h2>
          <p><strong>Total Checked:</strong> {results.total_checked}</p>
          <p><strong>Anomalies Found:</strong> {results.anomalies_found}</p>
          
          {results.anomalies.length > 0 && (
            <div>
              <h3>Detected Anomalies:</h3>
              {results.anomalies.map((anomaly, index) => (
                <div key={index} className="card" style={{ marginTop: '1rem', background: '#fff3cd' }}>
                  <p><strong>Transaction ID:</strong> {anomaly.transaction_id}</p>
                  <p><strong>Anomaly Score:</strong> {(anomaly.anomaly_score * 100).toFixed(2)}%</p>
                  <p><strong>Type:</strong> {anomaly.anomaly_type}</p>
                  <p><strong>Explanation:</strong> {anomaly.explanation}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default AnomalyDetection;

