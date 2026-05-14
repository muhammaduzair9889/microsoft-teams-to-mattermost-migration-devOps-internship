# Troubleshooting Commands

Common commands for diagnosing migration and Mattermost import issues.

## Graph API Extraction

```bash
# Check token response
bash scripts/export/get_token.sh

# Inspect HTTP status and response headers
curl -i -H "Authorization: Bearer $TOKEN" \
  https://graph.microsoft.com/v1.0/me/joinedTeams

# Follow pagination manually
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://graph.microsoft.com/v1.0/me/joinedTeams?$top=50" | jq .
```

## Transformation

```bash
# Validate a JSON file
python3 -m json.tool sample-data/teams_export/channels.json > /dev/null

# Inspect JSONL line count
wc -l sample-data/transformed/import_data.jsonl

# Preview transformed output
head -10 sample-data/transformed/import_data.jsonl
```

## Mattermost Import

```bash
# Check server health
curl https://mattermost.example.com/api/v4/system/ping

# Tail Mattermost logs
sudo journalctl -u mattermost -f

# Check import status
mmctl import list-uploads

# Verify teams and users
mmctl team list --all --json | jq length
mmctl user list --all --json | jq length
```

## Database Checks

```bash
# Connect to PostgreSQL
psql -U mmuser -d mattermost

# Count teams
SELECT COUNT(*) FROM teams;

# Count channels
SELECT COUNT(*) FROM channels;

# Count posts
SELECT COUNT(*) FROM posts;
```
