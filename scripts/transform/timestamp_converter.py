#!/usr/bin/env python3
"""
timestamp_converter.py - Convert timestamps from ISO 8601 to Unix epoch milliseconds
"""
from datetime import datetime


def iso_to_epoch_ms(iso_str):
    """
    Convert ISO 8601 timestamp to Unix epoch milliseconds
    
    Args:
        iso_str: ISO 8601 timestamp (e.g., "2024-01-15T10:30:45.123Z")
        
    Returns:
        int: Unix timestamp in milliseconds (13-digit number)
        
    Raises:
        ValueError: If timestamp format is invalid
    """
    try:
        # Handle various ISO 8601 formats
        iso_str = iso_str.replace('Z', '+00:00')
        dt = datetime.fromisoformat(iso_str)
        
        # Convert to Unix timestamp (seconds) then to milliseconds
        epoch_seconds = dt.timestamp()
        epoch_ms = int(epoch_seconds * 1000)
        
        return epoch_ms
    except (ValueError, AttributeError) as e:
        raise ValueError(f"Invalid timestamp format: {iso_str}") from e


def epoch_ms_to_iso(epoch_ms):
    """
    Convert Unix epoch milliseconds back to ISO 8601
    
    Args:
        epoch_ms: Unix timestamp in milliseconds
        
    Returns:
        str: ISO 8601 formatted timestamp
    """
    dt = datetime.fromtimestamp(epoch_ms / 1000)
    return dt.isoformat() + 'Z'
