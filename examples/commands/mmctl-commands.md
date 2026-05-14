# mmctl Commands Reference

Essential mmctl commands for managing Mattermost during and after migration.

## Authentication Setup

```bash
# Login to Mattermost server (requires authentication)
mmctl auth login https://mattermost.example.com --name mylogin --username admin@example.com
```

## Import Commands

```bash
# Upload import file to server
mmctl import upload /path/to/import_data.zip

# List available imports
mmctl import list-available

# Process/validate uploaded import
mmctl import process import_data.zip --validate

# List import job status
mmctl import list-uploads
```

## Team Management

```bash
# List all teams
mmctl team list

# List teams in JSON format
mmctl team list --all --json

# Create new team
mmctl team create --name my-team --display-name "My Team"

# Search for specific team
mmctl team list --json | jq '.[] | select(.name=="it-department")'
```

## Channel Management

```bash
# List channels in a team
mmctl channel list myteam

# List channels in JSON format
mmctl channel list myteam --json

# Create channel
mmctl channel create --name general --display-name General myteam

# Search for channels with pattern
mmctl channel list myteam --json | jq '.[] | select(.name | contains("general"))'
```

## User Management

```bash
# List all users
mmctl user list --all

# Count total users
mmctl user list --all --json | jq 'length'

# List users in JSON
mmctl user list --all --json

# Find users by email pattern
mmctl user list --all --json | jq '.[] | select(.email | contains("@company.com"))'

# Reset user password
mmctl user reset-password user@example.com --password newpassword
```

## Post/Message Management

```bash
# Search posts (requires plugins)
# Note: Basic search from CLI requires database access

# Export posts to JSON (via plugin or direct DB query)
psql -U mmuser -d mattermost -c "SELECT id, message FROM posts WHERE channel_id='channel-id' ORDER BY create_at;" > posts.json
```

## Database Inspection

```bash
# Connect to PostgreSQL directly
psql -U mmuser -d mattermost

# Sample queries inside PostgreSQL:
# Count teams
SELECT COUNT(*) FROM teams;

# Count channels
SELECT COUNT(*) FROM channels;

# Count users
SELECT COUNT(*) FROM users;

# Count posts
SELECT COUNT(*) FROM posts;

# List all teams with post counts
SELECT t.name, COUNT(p.id) as post_count 
FROM teams t 
LEFT JOIN channels c ON t.id = c.team_id 
LEFT JOIN posts p ON c.id = p.channel_id 
GROUP BY t.name;

# List recent posts
SELECT u.email, c.name, p.message, p.create_at 
FROM posts p 
JOIN users u ON p.user_id = u.id 
JOIN channels c ON p.channel_id = c.id 
ORDER BY p.create_at DESC 
LIMIT 20;
```

## Server Status

```bash
# Check Mattermost server version
mmctl version

# Get server status
mmctl status

# Server diagnostics
mmctl logs --level=ERROR
```

## Import Troubleshooting

```bash
# Check import logs
tail -f /var/log/mattermost/mattermost.log | grep import

# Validate JSONL format before import
python3 scripts/utilities/validators.py --file import_data.jsonl

# Count records in JSONL
wc -l import_data.jsonl

# Show first few lines of import file
head -5 import_data.jsonl

# Show last few lines (check for incomplete records)
tail -5 import_data.jsonl
```

## Useful Compound Commands

```bash
# Count teams, channels, users after import
echo "Teams: $(mmctl team list --json | jq 'length')"
echo "Channels: $(mmctl channel list --all-teams --json | jq 'length')"
echo "Users: $(mmctl user list --all --json | jq 'length')"

# List teams and their channel counts
mmctl team list --all --json | jq '.[] | {name, id, channels: .channel_count}'

# Generate migration summary
cat << EOF > migration_summary.txt
=== Post-Migration Summary ===
Date: $(date)
Teams: $(mmctl team list --all --json | jq 'length')
Channels: $(mmctl channel list --all-teams --json | jq 'length')
Users: $(mmctl user list --all --json | jq 'length')
EOF
```
