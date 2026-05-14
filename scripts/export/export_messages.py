#!/usr/bin/env python3
"""
export_messages.py - Extract message history from teams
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

logger = get_logger('export_messages')
load_dotenv()

class MessagesExporter:
    """Export messages from Teams channels"""
    
    def __init__(self, token):
        self.token = token
        self.paginator = PaginationHelper(initial_delay=1.0)
    
    def export_messages_for_channels(self, teams_data):
        """Export messages for all channels in teams"""
        headers = {"Authorization": f"Bearer {self.token}"}
        total_messages = 0
        
        for team in teams_data.get('teams', []):
            team_id = team['id']
            team_name = team['displayName']
            logger.info(f"Processing team: {team_name}")
            
            for channel in team.get('channels', []):
                channel_id = channel['id']
                channel_name = channel['displayName']
                
                # Get messages for this channel
                url = f"https://graph.microsoft.com/v1.0/teams/{team_id}/channels/{channel_id}/messages"
                messages = []
                
                for msg in self.paginator.paginate(url, headers):
                    messages.append({
                        "id": msg.get("id"),
                        "sender": msg.get("from", {}).get("user", {}).get("userPrincipalName", "unknown@example.com"),
                        "senderName": msg.get("from", {}).get("user", {}).get("displayName", "Unknown"),
                        "timestamp": msg.get("createdDateTime"),
                        "body": msg.get("body", {}).get("content", ""),
                        "messageType": msg.get("messageType")
                    })
                
                channel['messages'] = messages
                logger.info(f"  Channel {channel_name}: {len(messages)} messages")
                total_messages += len(messages)
        
        logger.info(f"Total messages extracted: {total_messages}")
        return teams_data

def main():
    parser = argparse.ArgumentParser(description='Export messages from Teams')
    parser.add_argument('--teams-file', required=True, help='Path to channels.json')
    parser.add_argument('--output', required=True, help='Output directory')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    
    MigrationLogger.configure('export_messages')
    
    try:
        teams_data = FileHandler.load_json(args.teams_file)
        token = os.getenv('TOKEN') or ""
        
        if not token:
            logger.error("TOKEN environment variable not set")
            sys.exit(1)
        
        exporter = MessagesExporter(token)
        teams_data = exporter.export_messages_for_channels(teams_data)
        
        output_file = os.path.join(args.output, 'channels.json')
        FileHandler.ensure_directory(args.output)
        FileHandler.save_json(teams_data, output_file)
        logger.info(f"Messages export saved to {output_file}")
        
    except Exception as e:
        logger.error(f"Export failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
