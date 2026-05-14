#!/usr/bin/env python3
"""
sanitize.py - Text sanitization for Mattermost compatibility
"""
import re


def sanitize_team_name(display_name):
    """
    Convert Teams team display name to Mattermost team name
    
    Args:
        display_name: Human-readable team name
        
    Returns:
        str: Mattermost-safe team name (lowercase, alphanumeric + dash/underscore)
    """
    if not display_name:
        return 'unnamed-team'
    
    # Convert to lowercase
    name = display_name.lower()
    
    # Replace spaces with dashes
    name = name.replace(' ', '-')
    
    # Remove non-alphanumeric characters except dash and underscore
    name = re.sub(r'[^a-z0-9_-]', '', name)
    
    # Replace multiple dashes with single dash
    name = re.sub(r'-+', '-', name)
    
    # Remove leading/trailing dashes
    name = name.strip('-')
    
    # Limit length to 64 characters
    name = name[:64]
    
    # Ensure not empty
    if not name:
        name = 'unnamed-team'
    
    return name


def sanitize_channel_name(name):
    """
    Convert Teams channel name to Mattermost channel name
    
    Args:
        name: Channel name
        
    Returns:
        str: Mattermost-safe channel name
    """
    if not name:
        return 'unnamed-channel'
    
    # Convert to lowercase
    name = name.lower()
    
    # Replace spaces with dashes
    name = name.replace(' ', '-')
    
    # Remove non-alphanumeric characters except dash and underscore
    name = re.sub(r'[^a-z0-9_-]', '', name)
    
    # Replace multiple dashes with single dash
    name = re.sub(r'-+', '-', name)
    
    # Remove leading/trailing dashes
    name = name.strip('-')
    
    # Limit length to 64 characters
    name = name[:64]
    
    # Ensure not empty
    if not name:
        name = 'unnamed-channel'
    
    return name


def sanitize_message(message_text):
    """
    Sanitize message text for Mattermost
    
    Args:
        message_text: Message content
        
    Returns:
        str: Sanitized message
    """
    if not message_text:
        return ''
    
    message_text = str(message_text)
    
    # Remove null bytes
    message_text = message_text.replace('\x00', '')
    
    # Normalize line endings
    message_text = message_text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Strip leading/trailing whitespace
    message_text = message_text.strip()
    
    return message_text
