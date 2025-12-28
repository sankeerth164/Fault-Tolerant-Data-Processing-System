"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class RawEventRequest(BaseModel):
    """Request schema for raw event ingestion"""
    source: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    
    class Config:
        extra = "allow"  # Allow extra fields from clients


class NormalizedEventResponse(BaseModel):
    """Response schema for normalized event"""
    id: int
    client_id: str
    metric: Optional[str] = None
    amount: Optional[float] = None
    timestamp: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class EventIngestionResponse(BaseModel):
    """Response schema for event ingestion"""
    success: bool
    message: str
    event_id: Optional[int] = None
    is_duplicate: bool = False


class AggregationRequest(BaseModel):
    """Request schema for aggregation queries"""
    client_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    metric: Optional[str] = None


class AggregationResponse(BaseModel):
    """Response schema for aggregation results"""
    total_events: int
    total_amount: Optional[float] = None
    average_amount: Optional[float] = None
    events_by_client: Dict[str, int]
    events_by_metric: Dict[str, int]
    time_range: Optional[Dict[str, Optional[datetime]]] = None


class EventStatusResponse(BaseModel):
    """Response schema for event status"""
    processed_events: int
    failed_events: int
    total_events: int
    recent_events: list

