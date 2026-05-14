#!/usr/bin/env python3
"""
test_transform.py - Tests for TeamsToMattermostTransformer
"""
import os
import sys
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts', 'transform'))

from transform import TeamsToMattermostTransformer
import pytest


def test_transform_message_basic():
    transformer = TeamsToMattermostTransformer()
    message = {
        "id": "msg-1",
        "sender": "john.doe@company.com",
        "senderName": "John Doe",
        "timestamp": "2024-01-10T14:30:00Z",
        "body": "<div><p>Hello world</p></div>"
    }
    result = transformer._transform_message("it-department", "general", message)
    assert result["type"] == "post"
    assert result["post"]["message"] == "Hello world"
    assert result["post"]["create_at"] == 1704880200000


def test_transform_channel_basic():
    transformer = TeamsToMattermostTransformer()
    team = {"displayName": "IT Department", "id": "team-1"}
    channel = {"displayName": "General", "id": "channel-1", "messages": []}
    result = transformer._transform_channel(team, channel)
    assert result["type"] == "channel"
    assert result["channel"]["name"] == "general"


def test_transform_team_basic():
    transformer = TeamsToMattermostTransformer()
    team = {
        "displayName": "IT Department",
        "id": "team-1",
        "channels": []
    }
    result = transformer._transform_team(team)
    assert result["type"] == "team"
    assert result["team"]["name"] == "it-department"


def test_generate_report(tmp_path):
    transformer = TeamsToMattermostTransformer()
    transformer.stats["teams"] = 1
    transformer.stats["channels"] = 1
    transformer.stats["messages"] = 1
    transformer._generate_report(str(tmp_path))
    report_file = tmp_path / 'transformation_report.txt'
    assert report_file.exists()
    assert "teams: 1" in report_file.read_text(encoding='utf-8').lower()
