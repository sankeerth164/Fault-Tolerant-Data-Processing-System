import React, { useState, useEffect } from 'react';
import './App.css';
import EventSubmission from './components/EventSubmission';
import EventStatus from './components/EventStatus';
import AggregationView from './components/AggregationView';
import FailedEvents from './components/FailedEvents';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [activeTab, setActiveTab] = useState('submit');
  const [refreshKey, setRefreshKey] = useState(0);

  const handleEventSubmitted = () => {
    setRefreshKey(prev => prev + 1);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Data Ingestion & Processing Service</h1>
        <p>Normalize, deduplicate, and aggregate events from multiple clients</p>
      </header>

      <nav className="App-nav">
        <button
          className={activeTab === 'submit' ? 'active' : ''}
          onClick={() => setActiveTab('submit')}
        >
          Submit Event
        </button>
        <button
          className={activeTab === 'status' ? 'active' : ''}
          onClick={() => setActiveTab('status')}
        >
          Event Status
        </button>
        <button
          className={activeTab === 'aggregate' ? 'active' : ''}
          onClick={() => setActiveTab('aggregate')}
        >
          Aggregations
        </button>
        <button
          className={activeTab === 'failed' ? 'active' : ''}
          onClick={() => setActiveTab('failed')}
        >
          Failed Events
        </button>
      </nav>

      <main className="App-main">
        {activeTab === 'submit' && (
          <EventSubmission
            apiUrl={API_BASE_URL}
            onEventSubmitted={handleEventSubmitted}
          />
        )}
        {activeTab === 'status' && (
          <EventStatus apiUrl={API_BASE_URL} key={refreshKey} />
        )}
        {activeTab === 'aggregate' && (
          <AggregationView apiUrl={API_BASE_URL} key={refreshKey} />
        )}
        {activeTab === 'failed' && (
          <FailedEvents apiUrl={API_BASE_URL} key={refreshKey} />
        )}
      </main>
    </div>
  );
}

export default App;

