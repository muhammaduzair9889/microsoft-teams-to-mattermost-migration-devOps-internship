#!/usr/bin/env python3
"""
test_timestamp_conversion.py - Tests for timestamp conversion
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts', 'transform'))

from timestamp_converter import iso_to_epoch_ms, epoch_ms_to_iso
import pytest


def test_iso_to_epoch_basic():
    """Test basic ISO 8601 to epoch conversion"""
    result = iso_to_epoch_ms("2024-01-10T14:30:00Z")
    assert result == 1704880200000


def test_iso_to_epoch_with_microseconds():
    """Test ISO 8601 with microseconds"""
    result = iso_to_epoch_ms("2024-01-10T14:30:00.123456Z")
    assert result == 1704880200123


def test_iso_to_epoch_invalid():
    """Test invalid timestamp handling"""
    result = iso_to_epoch_ms("invalid-date")
    assert result is None


def test_epoch_to_iso():
    """Test epoch to ISO 8601 conversion"""
    result = epoch_ms_to_iso(1704880200000)
    assert result == "2024-01-10T14:30:00Z"


def test_roundtrip_conversion():
    """Test conversion roundtrip"""
    original = "2024-01-10T14:30:00Z"
    epoch = iso_to_epoch_ms(original)
    converted_back = epoch_ms_to_iso(epoch)
    assert converted_back == original


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
