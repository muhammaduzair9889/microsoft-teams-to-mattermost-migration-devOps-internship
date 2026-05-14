#!/usr/bin/env python3
"""
test_jsonl_validation.py - Tests for JSONL validation utilities
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts', 'utilities'))

from validators import JSONValidator
import pytest


def test_validate_jsonl_line_valid():
    validator = JSONValidator()
    valid_line = '{"type": "version", "version": 1}'
    assert validator.validate_json_line(valid_line) is True


def test_validate_jsonl_line_invalid():
    validator = JSONValidator()
    invalid_line = '{"type": "version", "version": 1'
    assert validator.validate_json_line(invalid_line) is False


def test_validate_jsonl_file(tmp_path):
    validator = JSONValidator()
    file_path = tmp_path / 'sample.jsonl'
    file_path.write_text('{"type": "version", "version": 1}\n{"type": "team", "team": {"name": "demo"}}\n', encoding='utf-8')
    result = validator.validate_jsonl_file(str(file_path))
    assert result['valid'] is True
    assert result['line_count'] == 2


def test_validate_jsonl_file_with_error(tmp_path):
    validator = JSONValidator()
    file_path = tmp_path / 'invalid.jsonl'
    file_path.write_text('{"type": "version", "version": 1}\n{bad json}\n', encoding='utf-8')
    result = validator.validate_jsonl_file(str(file_path))
    assert result['valid'] is False
    assert result['error_count'] == 1
