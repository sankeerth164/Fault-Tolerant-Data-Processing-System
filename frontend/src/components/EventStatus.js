import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './EventStatus.css';

function EventStatus({ apiUrl }) {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchStatus = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/events/status`);
      setStatus(response.data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading status...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!status) {
    return <div>No status data available</div>;
  }

  const successRate = status.total_events > 0
    ? ((status.processed_events / status.total_events) * 100).toFixed(1)
    : 0;

  return (
    <div className="EventStatus">
      <h2>Event Processing Status</h2>

      <div className="status-cards">
        <div className="status-card">
          <div className="card-label">Total Events</div>
          <div className="card-value">{status.total_events}</div>
        </div>
        <div className="status-card success">
          <div className="card-label">Processed</div>
          <div className="card-value">{status.processed_events}</div>
        </div>
        <div className="status-card error">
          <div className="card-label">Failed</div>
          <div className="card-value">{status.failed_events}</div>
        </div>
        <div className="status-card">
          <div className="card-label">Success Rate</div>
          <div className="card-value">{successRate}%</div>
        </div>
      </div>

      <div className="recent-events">
        <h3>Recent Events</h3>
        {status.recent_events && status.recent_events.length > 0 ? (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Source</th>
                <th>Status</th>
                <th>Received At</th>
                <th>Error</th>
              </tr>
            </thead>
            <tbody>
              {status.recent_events.map((event, idx) => (
                <tr key={idx} className={event.processed ? 'processed' : 'failed'}>
                  <td>{event.id}</td>
                  <td>{event.source || 'N/A'}</td>
                  <td>
                    <span className={`status-badge ${event.processed ? 'success' : 'error'}`}>
                      {event.processed ? 'Processed' : 'Failed'}
                    </span>
                  </td>
                  <td>{event.received_at ? new Date(event.received_at).toLocaleString() : 'N/A'}</td>
                  <td className="error-text">{event.error || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No events yet</p>
        )}
      </div>
    </div>
  );
}

export default EventStatus;

