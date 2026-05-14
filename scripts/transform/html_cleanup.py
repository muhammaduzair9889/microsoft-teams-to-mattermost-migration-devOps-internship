#!/usr/bin/env python3
"""
html_cleanup.py - Strip HTML tags and clean message content
"""
import re
import html


def strip_html(html_content):
    """
    Remove HTML tags from content, preserving text
    
    Args:
        html_content: HTML content (may be None or empty)
        
    Returns:
        str: Plain text with HTML tags removed
    """
    if not html_content:
        return ''
    
    # Unescape HTML entities
    content = html.unescape(html_content)
    
    # Remove HTML tags
    content = re.sub(r'<[^>]+>', '', content)
    
    # Normalize whitespace
    # Multiple newlines become single newline
    content = re.sub(r'\n\s*\n+', '\n', content)
    
    # Multiple spaces become single space
    content = re.sub(r' {2,}', ' ', content)
    
    # Strip leading/trailing whitespace
    content = content.strip()
    
    return content


def clean_text(text):
    """
    General text cleaning
    
    Args:
        text: Raw text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ''
    
    # Convert to string if needed
    text = str(text)
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Normalize line endings (Windows/Mac/Unix)
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def extract_plain_text(message_body):
    """
    Extract plain text from Teams message body
    
    Args:
        message_body: Message body (may contain HTML)
        
    Returns:
        str: Plain text
    """
    if isinstance(message_body, dict):
        # If it's a dict with 'content' key
        content = message_body.get('content', '')
    else:
        # If it's already a string
        content = str(message_body)
    
    # Strip HTML
    text = strip_html(content)
    
    # Clean remaining text
    text = clean_text(text)
    
    return text
