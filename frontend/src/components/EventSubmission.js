import React, { useState } from 'react';
import axios from 'axios';
import './EventSubmission.css';

function EventSubmission({ apiUrl, onEventSubmitted }) {
  const [eventData, setEventData] = useState({
    source: 'client_A',
    payload: {
      metric: 'value',
      amount: '1200',
      timestamp: '2024/01/01'
    }
  });
  const [simulateFailure, setSimulateFailure] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    setError(null);

    try {
      const response = await axios.post(
        `${apiUrl}/api/events/ingest?simulate_failure=${simulateFailure}`,
        eventData
      );
      setResult(response.data);
      if (response.data.success && !response.data.is_duplicate) {
        onEventSubmitted();
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to submit event');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (path, value) => {
    if (path === 'source') {
      setEventData({ ...eventData, source: value });
    } else {
      const [parent, key] = path.split('.');
      setEventData({
        ...eventData,
        payload: {
          ...eventData.payload,
          [key]: value
        }
      });
    }
  };

  const loadExample = (exampleNum) => {
    const examples = {
      1: {
        source: 'client_A',
        payload: {
          metric: 'value',
          amount: '1200',
          timestamp: '2024/01/01'
        }
      },
      2: {
        source: 'client_B',
        payload: {
          type: 'purchase',
          price: '2500.50',
          date: '2024-01-15'
        }
      },
      3: {
        client: 'client_C',
        payload: {
          event_type: 'sale',
          cost: '999',
          event_time: '2024-01-20T10:30:00'
        }
      }
    };
    setEventData(examples[exampleNum]);
  };

  return (
    <div className="EventSubmission">
      <h2>Submit Raw Event</h2>
      <p className="subtitle">Test event ingestion with various formats</p>

      <div className="example-buttons">
        <button onClick={() => loadExample(1)} className="example-btn">
          Example 1: Standard Format
        </button>
        <button onClick={() => loadExample(2)} className="example-btn">
          Example 2: Different Fields
        </button>
        <button onClick={() => loadExample(3)} className="example-btn">
          Example 3: Alternative Schema
        </button>
      </div>

      <form onSubmit={handleSubmit} className="event-form">
        <div className="form-group">
          <label>Source/Client ID:</label>
          <input
            type="text"
            value={eventData.source || eventData.client || ''}
            onChange={(e) => handleChange('source', e.target.value)}
            placeholder="client_A"
          />
        </div>

        <div className="form-group">
          <label>Metric/Type:</label>
          <input
            type="text"
            value={eventData.payload?.metric || eventData.payload?.type || eventData.payload?.event_type || ''}
            onChange={(e) => handleChange('payload.metric', e.target.value)}
            placeholder="value"
          />
        </div>

        <div className="form-group">
          <label>Amount/Value:</label>
          <input
            type="text"
            value={eventData.payload?.amount || eventData.payload?.price || eventData.payload?.cost || ''}
            onChange={(e) => handleChange('payload.amount', e.target.value)}
            placeholder="1200"
          />
        </div>

        <div className="form-group">
          <label>Timestamp:</label>
          <input
            type="text"
            value={eventData.payload?.timestamp || eventData.payload?.date || eventData.payload?.event_time || ''}
            onChange={(e) => handleChange('payload.timestamp', e.target.value)}
            placeholder="2024/01/01"
          />
        </div>

        <div className="form-group checkbox-group">
          <label>
            <input
              type="checkbox"
              checked={simulateFailure}
              onChange={(e) => setSimulateFailure(e.target.checked)}
            />
            Simulate Failure (test retry handling)
          </label>
        </div>

        <button type="submit" disabled={loading} className="submit-btn">
          {loading ? 'Submitting...' : 'Submit Event'}
        </button>
      </form>

      {result && (
        <div className={`result ${result.success ? 'success' : 'error'}`}>
          <h3>Result:</h3>
          <p><strong>Status:</strong> {result.success ? 'Success' : 'Failed'}</p>
          <p><strong>Message:</strong> {result.message}</p>
          {result.is_duplicate && (
            <p className="duplicate-warning">⚠️ Duplicate event detected (idempotency working!)</p>
          )}
          {result.event_id && (
            <p><strong>Event ID:</strong> {result.event_id}</p>
          )}
        </div>
      )}

      {error && (
        <div className="result error">
          <h3>Error:</h3>
          <p>{error}</p>
        </div>
      )}

      <div className="raw-json">
        <h3>Raw JSON being sent:</h3>
        <pre>{JSON.stringify(eventData, null, 2)}</pre>
      </div>
    </div>
  );
}

export default EventSubmission;

