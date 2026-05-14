#!/usr/bin/env python3
"""
logger.py - Centralized logging configuration for migration scripts
"""
import logging
import os
from datetime import datetime


class MigrationLogger:
    """Configure logging with standard format for all migration scripts"""
    
    _configured = False
    
    @classmethod
    def configure(cls, name="migration", level=logging.INFO, log_file=None):
        """
        Configure logging for the application
        
        Args:
            name: Logger name (usually module name)
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional file to write logs to
        """
        logger = logging.getLogger(name)
        
        if cls._configured:
            return logger
        
        logger.setLevel(level)
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler
        if log_file:
            os.makedirs(os.path.dirname(log_file) or '.', exist_ok=True)
            file_handler = logging.FileHandler(log_file, mode='a')
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        cls._configured = True
        return logger


def get_logger(name):
    """Get or create a logger instance"""
    return logging.getLogger(name)
