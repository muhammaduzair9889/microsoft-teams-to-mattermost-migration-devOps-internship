#!/usr/bin/env python3
"""
export_channels.py - Extract Teams and channels from Microsoft Graph API
"""
import argparse
import json
import os
import sys
import requests
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utilities.logger import MigrationLogger, get_logger
from utilities.file_helpers import FileHandler
from pagination_helper import PaginationHelper

logger = get_logger('export_channels')

load_dotenv()

class TeamsExporter:
    """Export Teams and channels from Graph API"""
    
    def __init__(self, tenant_id, client_id, client_secret):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.token = None
        self.paginator = PaginationHelper()
    
    def get_token(self):
        """Obtain OAuth token"""
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }
        resp = requests.post(url, data=data)
        resp.raise_for_status()
        self.token = resp.json()["access_token"]
        logger.info("Token obtained successfully")
        return self.token
    
    def export_teams_and_channels(self):
        """Export all teams and channels"""
        if not self.token:
            self.get_token()
        
        headers = {"Authorization": f"Bearer {self.token}"}
        teams_list = []
        
        # Get all teams
        logger.info("Fetching teams...")
        url = "https://graph.microsoft.com/v1.0/me/joinedTeams"
        
        for team in self.paginator.paginate(url, headers):
            logger.info(f"  Team: {team.get('displayName')}")
            
            # Get channels for this team
            channels_list = []
            channels_url = f"https://graph.microsoft.com/v1.0/teams/{team['id']}/channels"
            
            for channel in self.paginator.paginate(channels_url, headers):
                logger.info(f"    Channel: {channel.get('displayName')}")
                channels_list.append({
                    "id": channel.get("id"),
                    "name": channel.get("name"),
                    "displayName": channel.get("displayName"),
                    "description": channel.get("description", ""),
                    "messages": []
                })
            
            team_data = {
                "id": team.get("id"),
                "displayName": team.get("displayName"),
                "description": team.get("description", ""),
                "channels": channels_list
            }
            teams_list.append(team_data)
        
        return {"teams": teams_list, "users": []}

def main():
    parser = argparse.ArgumentParser(description='Export Teams and channels')
    parser.add_argument('--output', required=True, help='Output directory')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    
    MigrationLogger.configure('export_channels', level='INFO' if args.verbose else 'WARNING')
    
    tenant_id = os.getenv('TENANT_ID')
    client_id = os.getenv('CLIENT_ID')
    client_secret = os.getenv('CLIENT_SECRET')
    
    if not all([tenant_id, client_id, client_secret]):
        logger.error("Missing credentials in environment")
        sys.exit(1)
    
    FileHandler.ensure_directory(args.output)
    exporter = TeamsExporter(tenant_id, client_id, client_secret)
    
    try:
        data = exporter.export_teams_and_channels()
        output_file = os.path.join(args.output, 'channels.json')
        FileHandler.save_json(data, output_file)
        logger.info(f"Export saved to {output_file}")
    except Exception as e:
        logger.error(f"Export failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
