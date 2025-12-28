# Data Ingestion and Processing Service

A robust data ingestion service that handles unreliable events from multiple clients, with normalization, deduplication, and aggregation capabilities.

## Features

- **Event Ingestion**: Accepts events in various formats from multiple clients
- **Normalization Layer**: Converts raw events to a canonical format, handling schema variations gracefully
- **Idempotency & Deduplication**: Prevents duplicate processing using content-based hashing
- **Partial Failure Handling**: Safely handles failures and retries without data loss
- **Aggregation API**: Provides filtered aggregations and statistics
- **Frontend UI**: Interactive interface for testing and monitoring

## Architecture

### Backend (Python/FastAPI)
- **Normalization**: Configurable field mapping system that handles schema variations
- **Deduplication**: Content-based hashing for idempotency
- **Database**: SQLite (easily upgradeable to PostgreSQL)
- **Transaction Safety**: Atomic operations prevent inconsistent states

### Frontend (React)
- Event submission with example formats
- Real-time status monitoring
- Aggregation viewing with filters
- Failed events tracking

## Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Backend Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Start the backend server:
```bash
cd backend
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Install Node dependencies:
```bash
npm install
```

2. Start the frontend:
```bash
npm start
```

The UI will be available at `http://localhost:3000`

## API Endpoints

### POST `/api/events/ingest`
Ingest a raw event from a client.

**Query Parameters:**
- `simulate_failure` (bool): Simulate a database failure for testing

**Request Body:**
```json
{
  "source": "client_A",
  "payload": {
    "metric": "value",
    "amount": "1200",
    "timestamp": "2024/01/01"
  }
}
```

### GET `/api/events`
Retrieve processed events with optional filtering.

**Query Parameters:**
- `client_id` (string): Filter by client ID
- `limit` (int): Maximum number of events (default: 100)
- `offset` (int): Pagination offset (default: 0)

### POST `/api/events/aggregate`
Get aggregated statistics for events.

**Request Body:**
```json
{
  "client_id": "client_A",
  "start_date": "2024-01-01T00:00:00Z",
  "end_date": "2024-01-31T23:59:59Z",
  "metric": "value"
}
```

### GET `/api/events/status`
Get overall status of event processing.

### GET `/api/events/failed`
Retrieve events that failed processing.

## Normalization

The normalization layer handles:
- **Field name variations**: Maps different field names to canonical fields
- **Type inconsistencies**: Converts strings to numbers, normalizes dates
- **Missing fields**: Gracefully handles missing optional fields
- **Extra fields**: Ignores unknown fields without breaking

### Example Normalizations

**Input 1:**
```json
{
  "source": "client_A",
  "payload": {
    "metric": "value",
    "amount": "1200",
    "timestamp": "2024/01/01"
  }
}
```

**Input 2:**
```json
{
  "client": "client_B",
  "payload": {
    "type": "purchase",
    "price": "2500.50",
    "date": "2024-01-15"
  }
}
```

Both normalize to:
```json
{
  "client_id": "client_A" or "client_B",
  "metric": "value" or "purchase",
  "amount": 1200.0 or 2500.50,
  "timestamp": "2024-01-01T00:00:00Z" or "2024-01-15T00:00:00Z"
}
```

## Idempotency

The system uses content-based hashing to detect duplicates:
- Same event content = same hash = same processing
- Prevents double counting across retries
- Works even without explicit event IDs

## Failure Handling

The system handles partial failures safely:
1. Raw event is stored first
2. Normalization is attempted
3. Normalized event is stored
4. Transaction ensures atomicity
5. On failure, raw event is marked with error
6. Retries can safely reprocess without duplicates

## Testing

Use the frontend UI to:
1. Submit events in various formats
2. Toggle "Simulate Failure" to test retry handling
3. View processing status and aggregations
4. Monitor failed events

## Project Structure

```
.
├── backend/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database models and setup
│   ├── normalizer.py        # Normalization logic
│   ├── deduplication.py     # Idempotency mechanism
│   └── schemas.py           # Pydantic schemas
├── frontend/
│   ├── src/
│   │   ├── App.js           # Main app component
│   │   └── components/      # React components
│   └── public/
├── requirements.txt         # Python dependencies
├── package.json             # Node dependencies
└── README.md
```

## Design Decisions

1. **Normalization Layer**: Separate, configurable module for easy extension
2. **Content-Based Hashing**: No reliance on client-provided IDs
3. **Two-Table Design**: Raw events and normalized events for auditability
4. **Transaction Safety**: Atomic operations prevent inconsistent states
5. **Graceful Degradation**: Missing fields don't break processing
6. **Extensible Aggregation**: Easy to add new aggregation types

