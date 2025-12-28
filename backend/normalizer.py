"""
Normalization layer for converting raw client events to canonical format.
Handles missing fields, type inconsistencies, and schema variations gracefully.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from dateutil import parser as date_parser
import re


class EventNormalizer:
    """
    Configurable normalizer that converts raw events to canonical format.
    Handles schema variations and missing fields gracefully.
    """
    
    # Field mapping configuration: {canonical_field: [possible_source_fields]}
    FIELD_MAPPINGS = {
        "client_id": ["source", "client", "client_id", "clientId", "source_id"],
        "metric": ["metric", "type", "event_type", "metric_name"],
        "amount": ["amount", "value", "price", "cost", "total"],
        "timestamp": ["timestamp", "time", "date", "created_at", "event_time"]
    }
    
    def __init__(self, strict_validation: bool = False):
        """
        Args:
            strict_validation: If True, raises errors on missing required fields.
                              If False, gracefully handles missing fields.
        """
        self.strict_validation = strict_validation
    
    def normalize(self, raw_event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert raw event to canonical format.
        
        Args:
            raw_event: Raw event from client
            
        Returns:
            Normalized event in canonical format
        """
        normalized = {}
        
        # Extract source/client_id
        normalized["client_id"] = self._extract_field(
            raw_event, 
            self.FIELD_MAPPINGS["client_id"],
            required=True
        )
        
        # Extract payload (handle nested structures)
        payload = raw_event.get("payload", raw_event)
        if not isinstance(payload, dict):
            payload = raw_event
        
        # Extract metric
        normalized["metric"] = self._extract_field(
            payload,
            self.FIELD_MAPPINGS["metric"],
            required=False
        )
        
        # Extract amount (convert to float)
        amount_str = self._extract_field(
            payload,
            self.FIELD_MAPPINGS["amount"],
            required=False
        )
        normalized["amount"] = self._normalize_number(amount_str)
        
        # Extract timestamp (normalize to ISO format)
        timestamp_str = self._extract_field(
            payload,
            self.FIELD_MAPPINGS["timestamp"],
            required=False
        )
        normalized["timestamp"] = self._normalize_timestamp(timestamp_str)
        
        return normalized
    
    def _extract_field(
        self, 
        data: Dict[str, Any], 
        possible_keys: list, 
        required: bool = False
    ) -> Optional[Any]:
        """
        Extract field value using multiple possible key names.
        
        Args:
            data: Dictionary to search
            possible_keys: List of possible key names
            required: Whether field is required
            
        Returns:
            Field value or None
        """
        for key in possible_keys:
            if key in data:
                return data[key]
        
        if required and self.strict_validation:
            raise ValueError(f"Required field not found. Tried: {possible_keys}")
        
        return None
    
    def _normalize_number(self, value: Any) -> Optional[float]:
        """
        Convert value to float, handling strings and various formats.
        
        Args:
            value: Value to normalize
            
        Returns:
            Float value or None
        """
        if value is None:
            return None
        
        if isinstance(value, (int, float)):
            return float(value)
        
        if isinstance(value, str):
            # Remove common formatting (commas, currency symbols)
            cleaned = re.sub(r'[^\d.-]', '', value)
            try:
                return float(cleaned)
            except (ValueError, TypeError):
                return None
        
        return None
    
    def _normalize_timestamp(self, value: Any) -> Optional[datetime]:
        """
        Convert timestamp to datetime object, handling various formats.
        
        Args:
            value: Timestamp value (string, datetime, or None)
            
        Returns:
            Datetime object or None
        """
        if value is None:
            return None
        
        if isinstance(value, datetime):
            return value
        
        if isinstance(value, str):
            # Try common date formats
            formats = [
                "%Y/%m/%d",
                "%Y-%m-%d",
                "%Y/%m/%d %H:%M:%S",
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%dT%H:%M:%SZ"
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt)
                except ValueError:
                    continue
            
            # Fallback to dateutil parser
            try:
                return date_parser.parse(value)
            except (ValueError, TypeError):
                return None
        
        return None
    
    def get_canonical_format(self) -> Dict[str, Any]:
        """
        Returns example of canonical format for documentation.
        
        Returns:
            Example canonical event structure
        """
        return {
            "client_id": "client_A",
            "metric": "value",
            "amount": 1200.0,
            "timestamp": "2024-01-01T00:00:00Z"
        }

