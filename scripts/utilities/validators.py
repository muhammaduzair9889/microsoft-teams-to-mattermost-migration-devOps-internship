#!/usr/bin/env python3
"""
validators.py - Data validation utilities for JSON and JSONL
"""
import json
import re


class JSONValidator:
    """Validate JSON and JSONL formats"""
    
    @staticmethod
    def validate_json_line(line):
        """
        Validate a single JSONL line
        
        Args:
            line: String containing JSON object
            
        Returns:
            tuple: (is_valid, parsed_data, error_message)
        """
        try:
            data = json.loads(line)
            return True, data, None
        except json.JSONDecodeError as e:
            return False, None, str(e)
    
    @staticmethod
    def validate_jsonl_file(file_path):
        """
        Validate entire JSONL file
        
        Args:
            file_path: Path to JSONL file
            
        Returns:
            dict: Validation results including error count and line numbers
        """
        errors = []
        valid_lines = 0
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                is_valid, _, error = JSONValidator.validate_json_line(line)
                if not is_valid:
                    errors.append({'line': line_num, 'error': error})
                else:
                    valid_lines += 1
        
        return {
            'is_valid': len(errors) == 0,
            'valid_lines': valid_lines,
            'errors': errors
        }


class DataValidator:
    """Validate data values"""
    
    @staticmethod
    def is_valid_email(email):
        """Check if email format is valid"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def is_valid_username(username):
        """Check if Mattermost username format is valid"""
        # Mattermost usernames: alphanumeric, dot, dash, underscore, 3-64 chars
        pattern = r'^[a-z0-9._-]{3,64}$'
        return re.match(pattern, username.lower()) is not None
    
    @staticmethod
    def is_valid_timestamp(timestamp_ms):
        """
        Check if timestamp is valid Unix epoch in milliseconds
        
        Args:
            timestamp_ms: Should be 13-digit number (milliseconds since epoch)
            
        Returns:
            bool: True if valid
        """
        if not isinstance(timestamp_ms, (int, float)):
            return False
        # Valid range: approximately 2000-2100
        return 946684800000 <= timestamp_ms <= 4102444800000
    
    @staticmethod
    def sanitize_text(text):
        """
        Sanitize text by removing invalid UTF-8 characters
        
        Args:
            text: Raw text
            
        Returns:
            str: Sanitized text
        """
        if not text:
            return ''
        
        # Encode to UTF-8 with errors='replace' to convert invalid chars
        sanitized = text.encode('utf-8', errors='replace').decode('utf-8')
        # Remove null bytes
        sanitized = sanitized.replace('\x00', '')
        return sanitized.strip()
