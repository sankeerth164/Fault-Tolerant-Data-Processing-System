import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './AggregationView.css';

function AggregationView({ apiUrl }) {
  const [filters, setFilters] = useState({
    client_id: '',
    start_date: '',
    end_date: '',
    metric: ''
  });
  const [aggregation, setAggregation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchAggregation();
  }, []);

  const fetchAggregation = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = {};
      if (filters.client_id) params.client_id = filters.client_id;
      if (filters.start_date) params.start_date = filters.start_date;
      if (filters.end_date) params.end_date = filters.end_date;
      if (filters.metric) params.metric = filters.metric;

      const response = await axios.post(
        `${apiUrl}/api/events/aggregate`,
        params
      );
      setAggregation(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to fetch aggregation');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (field, value) => {
    setFilters({ ...filters, [field]: value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchAggregation();
  };

  const handleReset = () => {
    setFilters({
      client_id: '',
      start_date: '',
      end_date: '',
      metric: ''
    });
    setTimeout(fetchAggregation, 100);
  };

  return (
    <div className="AggregationView">
      <h2>Event Aggregations</h2>
      <p className="subtitle">View aggregated statistics with filtering</p>

      <form onSubmit={handleSubmit} className="filter-form">
        <div className="filter-row">
          <div className="filter-group">
            <label>Client ID:</label>
            <input
              type="text"
              value={filters.client_id}
              onChange={(e) => handleFilterChange('client_id', e.target.value)}
              placeholder="e.g., client_A"
            />
          </div>

          <div className="filter-group">
            <label>Metric:</label>
            <input
              type="text"
              value={filters.metric}
              onChange={(e) => handleFilterChange('metric', e.target.value)}
              placeholder="e.g., value"
            />
          </div>
        </div>

        <div className="filter-row">
          <div className="filter-group">
            <label>Start Date:</label>
            <input
              type="datetime-local"
              value={filters.start_date}
              onChange={(e) => handleFilterChange('start_date', e.target.value)}
            />
          </div>

          <div className="filter-group">
            <label>End Date:</label>
            <input
              type="datetime-local"
              value={filters.end_date}
              onChange={(e) => handleFilterChange('end_date', e.target.value)}
            />
          </div>
        </div>

        <div className="filter-actions">
          <button type="submit" disabled={loading} className="filter-btn">
            {loading ? 'Loading...' : 'Apply Filters'}
          </button>
          <button type="button" onClick={handleReset} className="reset-btn">
            Reset
          </button>
        </div>
      </form>

      {error && (
        <div className="error-message">
          Error: {error}
        </div>
      )}

      {aggregation && (
        <div className="aggregation-results">
          <div className="summary-cards">
            <div className="summary-card">
              <div className="summary-label">Total Events</div>
              <div className="summary-value">{aggregation.total_events}</div>
            </div>
            {aggregation.total_amount !== null && (
              <div className="summary-card">
                <div className="summary-label">Total Amount</div>
                <div className="summary-value">
                  {aggregation.total_amount.toLocaleString(undefined, {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                  })}
                </div>
              </div>
            )}
            {aggregation.average_amount !== null && (
              <div className="summary-card">
                <div className="summary-label">Average Amount</div>
                <div className="summary-value">
                  {aggregation.average_amount.toLocaleString(undefined, {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                  })}
                </div>
              </div>
            )}
          </div>

          <div className="breakdowns">
            <div className="breakdown">
              <h3>Events by Client</h3>
              {Object.keys(aggregation.events_by_client).length > 0 ? (
                <ul>
                  {Object.entries(aggregation.events_by_client).map(([client, count]) => (
                    <li key={client}>
                      <span className="breakdown-key">{client}:</span>
                      <span className="breakdown-value">{count}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p>No data</p>
              )}
            </div>

            <div className="breakdown">
              <h3>Events by Metric</h3>
              {Object.keys(aggregation.events_by_metric).length > 0 ? (
                <ul>
                  {Object.entries(aggregation.events_by_metric).map(([metric, count]) => (
                    <li key={metric}>
                      <span className="breakdown-key">{metric}:</span>
                      <span className="breakdown-value">{count}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p>No data</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AggregationView;

