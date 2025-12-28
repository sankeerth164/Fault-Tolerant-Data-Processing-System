import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './FailedEvents.css';

function FailedEvents({ apiUrl }) {
  const [failedEvents, setFailedEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchFailedEvents();
    const interval = setInterval(fetchFailedEvents, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchFailedEvents = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/events/failed`);
      setFailedEvents(response.data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading failed events...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  return (
    <div className="FailedEvents">
      <h2>Failed Events</h2>
      <p className="subtitle">Events that failed processing (can be retried)</p>

      {failedEvents.length === 0 ? (
        <div className="no-events">
          <p>✅ No failed events! All events processed successfully.</p>
        </div>
      ) : (
        <div className="failed-events-list">
          {failedEvents.map((event) => (
            <div key={event.id} className="failed-event-card">
              <div className="event-header">
                <div className="event-id">Event ID: {event.id}</div>
                <div className="event-source">Source: {event.source || 'N/A'}</div>
                <div className="event-time">
                  {event.received_at
                    ? new Date(event.received_at).toLocaleString()
                    : 'N/A'}
                </div>
              </div>
              
              <div className="event-error">
                <strong>Error:</strong> {event.error || 'Unknown error'}
              </div>
              
              <div className="event-payload">
                <strong>Raw Payload:</strong>
                <pre>{event.raw_payload}</pre>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default FailedEvents;

