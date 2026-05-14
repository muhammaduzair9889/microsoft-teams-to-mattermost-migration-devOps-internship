#!/usr/bin/env python3
"""
pagination_helper.py - Helper functions for paginated API requests
"""
import time
import random
import requests


class PaginationHelper:
    """Handle pagination for Graph API requests"""
    
    def __init__(self, initial_delay=0.5, backoff_factor=2, max_retries=5):
        self.initial_delay = initial_delay
        self.backoff_factor = backoff_factor
        self.max_retries = max_retries
    
    def paginate(self, url, headers, params=None):
        """
        Paginate through API results following @odata.nextLink
        
        Args:
            url: Initial URL
            headers: HTTP headers
            params: Optional query parameters
            
        Yields:
            dict: Items from each page
            
        Raises:
            requests.RequestException: On HTTP errors
        """
        next_url = url
        page_num = 0
        
        while next_url:
            page_num += 1
            
            # Respect rate limits with backoff
            time.sleep(self.initial_delay)
            
            # Make request with retry logic
            for attempt in range(self.max_retries):
                try:
                    resp = requests.get(next_url, headers=headers, params=params, timeout=30)
                    
                    # Handle rate limiting
                    if resp.status_code == 429:
                        retry_after = int(resp.headers.get('Retry-After', 60))
                        wait_time = retry_after + random.randint(1, 5)
                        print(f"Rate limited. Waiting {wait_time} seconds...")
                        time.sleep(wait_time)
                        continue
                    
                    resp.raise_for_status()
                    break
                    
                except requests.RequestException as e:
                    if attempt < self.max_retries - 1:
                        wait_time = self.initial_delay * (self.backoff_factor ** attempt)
                        print(f"Request failed: {e}. Retrying in {wait_time} seconds...")
                        time.sleep(wait_time)
                    else:
                        raise
            
            data = resp.json()
            
            # Yield items from this page
            for item in data.get('value', []):
                yield item
            
            # Get next page URL
            next_url = data.get('@odata.nextLink')
            params = None  # Only use params on first request
