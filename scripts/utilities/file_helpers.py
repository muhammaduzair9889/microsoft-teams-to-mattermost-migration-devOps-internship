#!/usr/bin/env python3
"""
file_helpers.py - File I/O utility functions
"""
import json
import os


class FileHandler:
    """Handle file operations for migration"""
    
    @staticmethod
    def ensure_directory(directory):
        """Create directory if it doesn't exist"""
        os.makedirs(directory, exist_ok=True)
    
    @staticmethod
    def load_json(file_path):
        """
        Load JSON file
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            dict: Parsed JSON data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            json.JSONDecodeError: If JSON is invalid
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def save_json(data, file_path):
        """
        Save data to JSON file
        
        Args:
            data: Data to save
            file_path: Output file path
        """
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def save_jsonl(records, file_path):
        """
        Save records to JSONL file (one JSON object per line)
        
        Args:
            records: List of dict objects
            file_path: Output file path
        """
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')
    
    @staticmethod
    def read_jsonl(file_path):
        """
        Read JSONL file and yield records
        
        Args:
            file_path: Path to JSONL file
            
        Yields:
            dict: Parsed JSON objects
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)
    
    @staticmethod
    def save_text(content, file_path):
        """Save text content to file"""
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    @staticmethod
    def read_text(file_path):
        """Read text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    @staticmethod
    def file_size(file_path):
        """Get file size in bytes"""
        return os.path.getsize(file_path)
    
    @staticmethod
    def file_exists(file_path):
        """Check if file exists"""
        return os.path.isfile(file_path)
