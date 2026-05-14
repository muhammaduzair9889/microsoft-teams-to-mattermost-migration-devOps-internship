#!/usr/bin/env python3
"""
user_mapper.py - Map Teams users to Mattermost usernames
"""
import re


def email_to_username(email):
    """
    Convert Teams email address to Mattermost username
    
    Args:
        email: Email address (e.g., john.doe@company.com)
        
    Returns:
        str: Mattermost username (lowercase, alphanumeric + dot/dash/underscore)
    """
    if not email or '@' not in email:
        return 'user-unknown'
    
    # Extract part before @
    username = email.split('@')[0]
    
    # Convert to lowercase
    username = username.lower()
    
    # Replace dots with dashes for readability
    username = username.replace('.', '-')
    
    # Remove non-alphanumeric characters except dash and underscore
    username = re.sub(r'[^a-z0-9_-]', '', username)
    
    # Replace multiple dashes with single dash
    username = re.sub(r'-+', '-', username)
    
    # Remove leading/trailing dashes
    username = username.strip('-')
    
    # Limit length to 64 characters
    username = username[:64]
    
    # Ensure minimum 3 characters (Mattermost requirement)
    if len(username) < 3:
        username = username + 'xxx'
    
    # Ensure not empty
    if not username:
        username = 'user-unknown'
    
    return username


class UserMap:
    """Maintain mapping of Teams users to Mattermost users"""
    
    def __init__(self):
        self.email_to_user = {}
        self.username_count = {}
    
    def add_user(self, email, display_name=None):
        """
        Add user to map
        
        Args:
            email: User email address
            display_name: User display name (optional)
            
        Returns:
            str: Assigned Mattermost username
        """
        if email in self.email_to_user:
            return self.email_to_user[email]
        
        username = email_to_username(email)
        
        # Handle username collisions
        if username in self.username_count:
            self.username_count[username] += 1
            username_with_suffix = f"{username}{self.username_count[username]}"
        else:
            self.username_count[username] = 0
            username_with_suffix = username
        
        self.email_to_user[email] = {
            'username': username_with_suffix,
            'email': email,
            'display_name': display_name or email
        }
        
        return username_with_suffix
    
    def get_user(self, email):
        """
        Get user mapping by email
        
        Args:
            email: User email address
            
        Returns:
            dict: User mapping or None if not found
        """
        return self.email_to_user.get(email)
    
    def all_users(self):
        """
        Get all users
        
        Returns:
            list: List of user mappings
        """
        return list(self.email_to_user.values())
