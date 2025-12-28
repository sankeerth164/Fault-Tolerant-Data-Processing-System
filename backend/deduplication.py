"""
Idempotency and deduplication mechanism.
Uses content-based hashing to detect duplicate events.
"""
import hashlib
import json
from typing import Dict, Any


def generate_event_hash(event: Dict[str, Any]) -> str:
    """
    Generate a deterministic hash for an event based on its content.
    This enables idempotency - same event content = same hash = same processing.
    
    Args:
        event: Event dictionary
        
    Returns:
        SHA256 hash of the event content
    """
    # Create a normalized representation for hashing
    # Sort keys to ensure consistent hashing regardless of key order
    normalized = json.dumps(event, sort_keys=True, default=str)
    
    # Generate hash
    hash_obj = hashlib.sha256(normalized.encode('utf-8'))
    return hash_obj.hexdigest()


def is_duplicate_event(event_hash: str, db_session, model_class) -> bool:
    """
    Check if an event with the given hash has already been processed.
    
    Args:
        event_hash: Hash of the event
        db_session: Database session
        model_class: Model class to check (RawEvent or NormalizedEvent)
        
    Returns:
        True if duplicate, False otherwise
    """
    existing = db_session.query(model_class).filter(
        model_class.event_hash == event_hash
    ).first()
    
    return existing is not None

