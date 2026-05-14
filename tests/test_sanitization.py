#!/usr/bin/env python3
"""
test_sanitization.py - Tests for text sanitization
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts', 'transform'))

from sanitize import sanitize_team_name, sanitize_channel_name, sanitize_message
import pytest


def test_sanitize_team_name_basic():
    """Test basic team name sanitization"""
    result = sanitize_team_name("My Team")
    assert result == "my-team"


def test_sanitize_team_name_special_chars():
    """Test team name with special characters"""
    result = sanitize_team_name("Team @#$ 123")
    assert result.isalnum() or '-' in result


def test_sanitize_team_name_too_long():
    """Test team name truncation"""
    long_name = "A" * 100
    result = sanitize_team_name(long_name)
    assert len(result) <= 64


def test_sanitize_channel_name():
    """Test channel name sanitization"""
    result = sanitize_channel_name("Announcements & Updates")
    assert result == "announcements-updates"


def test_sanitize_message_null_bytes():
    """Test message sanitization removes null bytes"""
    msg = "Hello\x00World"
    result = sanitize_message(msg)
    assert '\x00' not in result


def test_sanitize_message_preserves_content():
    """Test that sanitization preserves message content"""
    msg = "This is a normal message with numbers 123 and symbols!"
    result = sanitize_message(msg)
    assert "This is a normal message" in result


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
