#!/usr/bin/env python3
"""
transform.py - Convert Microsoft Teams export to Mattermost JSONL bulk import format

Usage:
    python3 transform.py --input ./teams_export/ --output ./mattermost_import/

This script reads Teams export JSON and produces Mattermost bulk import JSONL.
"""
import argparse
import json
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utilities.logger import MigrationLogger, get_logger
from utilities.file_helpers import FileHandler
from sanitize import sanitize_team_name, sanitize_channel_name, sanitize_message
from html_cleanup import extract_plain_text
from timestamp_converter import iso_to_epoch_ms
from user_mapper import UserMap


logger = get_logger('transform')


class TeamsToMattermostTransformer:
    """Transform Teams export to Mattermost bulk import format"""
    
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.user_map = UserMap()
        self.stats = {
            'teams': 0,
            'channels': 0,
            'messages': 0,
            'users': 0,
            'errors': 0
        }
        self.errors = []
    
    def transform(self, input_dir, output_dir):
        """
        Transform Teams export to Mattermost JSONL
        
        Args:
            input_dir: Directory containing teams_export/channels.json
            output_dir: Directory to write import_data.jsonl
            
        Returns:
            bool: Success status
        """
        try:
            logger.info(f"Starting transformation from {input_dir}")
            FileHandler.ensure_directory(output_dir)
            
            # Load Teams export
            export_file = os.path.join(input_dir, 'channels.json')
            if not FileHandler.file_exists(export_file):
                logger.error(f"Export file not found: {export_file}")
                return False
            
            logger.info(f"Loading Teams export from {export_file}")
            export_data = FileHandler.load_json(export_file)
            
            # Generate JSONL records
            records = []
            records.append({"type": "version", "version": 1})
            
            # Process teams
            teams_data = export_data.get('teams', [])
            logger.info(f"Processing {len(teams_data)} teams")
            
            for team in teams_data:
                team_records = self._transform_team(team)
                records.extend(team_records)
            
            # Process users (deduped)
            logger.info(f"Processing {len(self.user_map.all_users())} users")
            for user in self.user_map.all_users():
                user_record = {
                    "type": "user",
                    "user": {
                        "username": user['username'],
                        "email": user['email'],
                        "nickname": user['display_name']
                    }
                }
                records.append(user_record)
                self.stats['users'] += 1
            
            # Write output
            output_file = os.path.join(output_dir, 'import_data.jsonl')
            logger.info(f"Writing {len(records)} records to {output_file}")
            FileHandler.save_jsonl(records, output_file)
            
            # Generate report
            self._generate_report(output_dir)
            
            logger.info("Transformation completed successfully")
            self._print_summary()
            
            return True
            
        except Exception as e:
            logger.error(f"Transformation failed: {e}")
            return False
    
    def _transform_team(self, team):
        """Transform a single team and its channels"""
        records = []
        
        team_name = sanitize_team_name(team.get('displayName', 'Unnamed Team'))
        team_display = team.get('displayName', 'Unnamed Team')
        
        # Add team record
        team_record = {
            "type": "team",
            "team": {
                "name": team_name,
                "display_name": team_display,
                "type": "O"
            }
        }
        records.append(team_record)
        self.stats['teams'] += 1
        
        if self.verbose:
            logger.info(f"  Team: {team_display}")
        
        # Process channels
        channels = team.get('channels', [])
        for channel in channels:
            channel_records = self._transform_channel(team_name, channel)
            records.extend(channel_records)
        
        return records
    
    def _transform_channel(self, team_name, channel):
        """Transform a single channel and its messages"""
        records = []
        
        channel_name = sanitize_channel_name(channel.get('name', 'Unnamed Channel'))
        channel_display = channel.get('displayName', channel.get('name', 'Unnamed Channel'))
        
        # Add channel record
        channel_record = {
            "type": "channel",
            "channel": {
                "team": team_name,
                "name": channel_name,
                "display_name": channel_display,
                "type": "O"
            }
        }
        records.append(channel_record)
        self.stats['channels'] += 1
        
        if self.verbose:
            logger.info(f"    Channel: {channel_display}")
        
        # Process messages
        messages = channel.get('messages', [])
        for message in messages:
            try:
                message_record = self._transform_message(team_name, channel_name, message)
                if message_record:
                    records.append(message_record)
            except Exception as e:
                self.stats['errors'] += 1
                self.errors.append({
                    'team': team_name,
                    'channel': channel_name,
                    'message_id': message.get('id', 'unknown'),
                    'error': str(e)
                })
                logger.warning(f"      Error processing message: {e}")
        
        return records
    
    def _transform_message(self, team_name, channel_name, message):
        """Transform a single message"""
        
        # Extract message fields
        sender_email = message.get('sender', 'unknown@example.com')
        timestamp_iso = message.get('timestamp', '')
        message_body = message.get('body', '')
        
        # Get or create user
        username = self.user_map.add_user(sender_email, message.get('senderName', sender_email))
        
        # Clean message text
        message_text = extract_plain_text(message_body)
        
        # Skip empty messages
        if not message_text:
            return None
        
        # Convert timestamp
        try:
            create_at = iso_to_epoch_ms(timestamp_iso)
        except ValueError:
            logger.warning(f"Invalid timestamp: {timestamp_iso}, using current time")
            from time import time
            create_at = int(time() * 1000)
        
        # Build post record
        post_record = {
            "type": "post",
            "post": {
                "team": team_name,
                "channel": channel_name,
                "user": username,
                "message": message_text,
                "create_at": create_at
            }
        }
        
        self.stats['messages'] += 1
        return post_record
    
    def _generate_report(self, output_dir):
        """Generate transformation report"""
        report_path = os.path.join(output_dir, 'transformation_report.txt')
        
        report = []
        report.append("TRANSFORMATION REPORT")
        report.append("=" * 50)
        report.append("")
        report.append("SUMMARY")
        report.append("-" * 50)
        report.append(f"Teams processed:     {self.stats['teams']}")
        report.append(f"Channels processed:  {self.stats['channels']}")
        report.append(f"Users processed:     {self.stats['users']}")
        report.append(f"Messages processed:  {self.stats['messages']}")
        report.append(f"Errors encountered:  {self.stats['errors']}")
        report.append("")
        
        if self.errors:
            report.append("ERRORS")
            report.append("-" * 50)
            for error in self.errors[:20]:  # Show first 20 errors
                report.append(f"Team: {error['team']}, Channel: {error['channel']}")
                report.append(f"  Message ID: {error['message_id']}")
                report.append(f"  Error: {error['error']}")
                report.append("")
            if len(self.errors) > 20:
                report.append(f"... and {len(self.errors) - 20} more errors")
        
        report_text = '\n'.join(report)
        FileHandler.save_text(report_text, report_path)
        logger.info(f"Report saved to {report_path}")
    
    def _print_summary(self):
        """Print transformation summary"""
        print("\n" + "=" * 60)
        print("TRANSFORMATION SUMMARY")
        print("=" * 60)
        print(f"Teams:    {self.stats['teams']}")
        print(f"Channels: {self.stats['channels']}")
        print(f"Users:    {self.stats['users']}")
        print(f"Messages: {self.stats['messages']}")
        print(f"Errors:   {self.stats['errors']}")
        print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Transform Microsoft Teams export to Mattermost JSONL'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Input directory containing teams_export/channels.json'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Output directory for import_data.jsonl'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = 'DEBUG' if args.debug else ('INFO' if args.verbose else 'INFO')
    MigrationLogger.configure(
        name='transform',
        level=getattr(__import__('logging'), log_level),
        log_file='transformation.log'
    )
    
    # Run transformation
    transformer = TeamsToMattermostTransformer(verbose=args.verbose)
    success = transformer.transform(args.input, args.output)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
