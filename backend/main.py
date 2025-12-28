"""
Main FastAPI application for data ingestion and processing service.
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime
import traceback

from database import get_db, init_db, RawEvent, NormalizedEvent
from normalizer import EventNormalizer
from deduplication import generate_event_hash, is_duplicate_event
from schemas import (
    RawEventRequest,
    NormalizedEventResponse,
    EventIngestionResponse,
    AggregationRequest,
    AggregationResponse,
    EventStatusResponse
)

app = FastAPI(title="Data Ingestion Service", version="1.0.0")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

# Initialize normalizer (configurable strictness)
normalizer = EventNormalizer(strict_validation=False)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "service": "data-ingestion-service"}


@app.post("/api/events/ingest", response_model=EventIngestionResponse)
async def ingest_event(
    event: RawEventRequest,
    simulate_failure: bool = False,
    db: Session = Depends(get_db)
):
    """
    Ingest a raw event from a client.
    Handles normalization, deduplication, and partial failures.
    
    Args:
        event: Raw event data
        simulate_failure: If True, simulates a database failure for testing
        db: Database session
    """
    try:
        # Convert request to dict for processing
        event_dict = event.dict()
        
        # Generate event hash for idempotency
        event_hash = generate_event_hash(event_dict)
        
        # Check for duplicates
        if is_duplicate_event(event_hash, db, NormalizedEvent):
            return EventIngestionResponse(
                success=True,
                message="Event already processed (duplicate detected)",
                is_duplicate=True
            )
        
        # Check if raw event was already received
        existing_raw = db.query(RawEvent).filter(
            RawEvent.event_hash == event_hash
        ).first()
        
        if existing_raw:
            if existing_raw.processed:
                return EventIngestionResponse(
                    success=True,
                    message="Event already processed",
                    is_duplicate=True
                )
            # Event was received but not processed - retry processing
            raw_event = existing_raw
        else:
            # Store raw event first
            raw_event = RawEvent(
                event_hash=event_hash,
                source=event_dict.get("source"),
                raw_payload=str(event_dict),
                processed=False
            )
            db.add(raw_event)
            db.flush()  # Get ID without committing
        
        # Simulate failure if requested (for testing)
        if simulate_failure:
            raise Exception("Simulated database failure")
        
        # Normalize event
        try:
            normalized_data = normalizer.normalize(event_dict)
        except Exception as e:
            raw_event.processing_error = f"Normalization error: {str(e)}"
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to normalize event: {str(e)}"
            )
        
        # Store normalized event
        normalized_event = NormalizedEvent(
            event_hash=event_hash,
            client_id=normalized_data["client_id"],
            metric=normalized_data.get("metric"),
            amount=normalized_data.get("amount"),
            timestamp=normalized_data.get("timestamp"),
            raw_event_id=raw_event.id
        )
        db.add(normalized_event)
        
        # Mark raw event as processed
        raw_event.processed = True
        
        # Commit transaction (atomic operation)
        db.commit()
        
        return EventIngestionResponse(
            success=True,
            message="Event processed successfully",
            event_id=normalized_event.id,
            is_duplicate=False
        )
        
    except HTTPException:
        raise
    except Exception as e:
        # Rollback on error
        db.rollback()
        
        # Update raw event with error if it exists
        if 'raw_event' in locals() and raw_event:
            try:
                raw_event.processing_error = f"Processing error: {str(e)}"
                db.commit()
            except:
                pass
        
        error_detail = str(e)
        if simulate_failure:
            error_detail = "Simulated failure for testing"
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process event: {error_detail}"
        )


@app.get("/api/events", response_model=List[NormalizedEventResponse])
async def get_events(
    client_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Retrieve processed events with optional filtering.
    
    Args:
        client_id: Filter by client ID
        limit: Maximum number of events to return
        offset: Offset for pagination
        db: Database session
    """
    query = db.query(NormalizedEvent)
    
    if client_id:
        query = query.filter(NormalizedEvent.client_id == client_id)
    
    events = query.order_by(NormalizedEvent.created_at.desc()).offset(offset).limit(limit).all()
    return events


@app.post("/api/events/aggregate", response_model=AggregationResponse)
async def aggregate_events(
    request: AggregationRequest,
    db: Session = Depends(get_db)
):
    """
    Get aggregated statistics for events.
    Supports filtering by client, time range, and metric.
    
    Args:
        request: Aggregation request with filters
        db: Database session
    """
    query = db.query(NormalizedEvent)
    
    # Apply filters
    filters = []
    if request.client_id:
        filters.append(NormalizedEvent.client_id == request.client_id)
    if request.start_date:
        filters.append(NormalizedEvent.timestamp >= request.start_date)
    if request.end_date:
        filters.append(NormalizedEvent.timestamp <= request.end_date)
    if request.metric:
        filters.append(NormalizedEvent.metric == request.metric)
    
    if filters:
        query = query.filter(and_(*filters))
    
    # Get total count
    total_events = query.count()
    
    # Calculate aggregations
    amount_stats = query.with_entities(
        func.sum(NormalizedEvent.amount).label('total'),
        func.avg(NormalizedEvent.amount).label('average')
    ).first()
    
    total_amount = float(amount_stats.total) if amount_stats.total else None
    average_amount = float(amount_stats.average) if amount_stats.average else None
    
    # Group by client
    client_counts = db.query(
        NormalizedEvent.client_id,
        func.count(NormalizedEvent.id).label('count')
    )
    if filters:
        client_counts = client_counts.filter(and_(*filters))
    client_counts = client_counts.group_by(NormalizedEvent.client_id).all()
    events_by_client = {client: count for client, count in client_counts}
    
    # Group by metric
    metric_counts = db.query(
        NormalizedEvent.metric,
        func.count(NormalizedEvent.id).label('count')
    )
    if filters:
        metric_counts = metric_counts.filter(and_(*filters))
    metric_counts = metric_counts.group_by(NormalizedEvent.metric).all()
    events_by_metric = {metric or "unknown": count for metric, count in metric_counts}
    
    return AggregationResponse(
        total_events=total_events,
        total_amount=total_amount,
        average_amount=average_amount,
        events_by_client=events_by_client,
        events_by_metric=events_by_metric,
        time_range={
            "start": request.start_date,
            "end": request.end_date
        } if request.start_date or request.end_date else None
    )


@app.get("/api/events/status", response_model=EventStatusResponse)
async def get_event_status(db: Session = Depends(get_db)):
    """
    Get overall status of event processing.
    Shows processed vs failed events.
    """
    total_raw = db.query(RawEvent).count()
    processed = db.query(RawEvent).filter(RawEvent.processed == True).count()
    failed = db.query(RawEvent).filter(
        RawEvent.processed == False,
        RawEvent.processing_error.isnot(None)
    ).count()
    
    # Get recent events
    recent_raw = db.query(RawEvent).order_by(
        RawEvent.received_at.desc()
    ).limit(10).all()
    
    recent_events = [
        {
            "id": e.id,
            "source": e.source,
            "processed": e.processed,
            "error": e.processing_error,
            "received_at": e.received_at.isoformat() if e.received_at else None
        }
        for e in recent_raw
    ]
    
    return EventStatusResponse(
        processed_events=processed,
        failed_events=failed,
        total_events=total_raw,
        recent_events=recent_events
    )


@app.get("/api/events/failed")
async def get_failed_events(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Retrieve events that failed processing.
    """
    failed = db.query(RawEvent).filter(
        RawEvent.processed == False,
        RawEvent.processing_error.isnot(None)
    ).order_by(RawEvent.received_at.desc()).limit(limit).all()
    
    return [
        {
            "id": e.id,
            "source": e.source,
            "raw_payload": e.raw_payload,
            "error": e.processing_error,
            "received_at": e.received_at.isoformat() if e.received_at else None
        }
        for e in failed
    ]

