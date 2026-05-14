# Troubleshooting Guide

## Graph API Extraction Issues

### 401 Unauthorized Error

**Symptoms:**
```
[ERROR] Authentication failed: 401 Unauthorized
[ERROR] Response: {"error":{"code":"Authorization_RequestDenied","message":"Insufficient privileges to complete the operation."}}
```

**Causes:**
1. Client ID or Client Secret is incorrect
2. Permissions were not granted
3. Token has expired

**Solutions:**

1. Verify `.env` file:
   ```bash
   cat .env | grep -E "TENANT_ID|CLIENT_ID|CLIENT_SECRET"
   ```

2. Regenerate the token:
   ```bash
   TOKEN=$(./scripts/export/get_token.sh | grep -oP '(?<="access_token":")[^"]+')
   echo "Token: $TOKEN" | head -c 50  # Show first 50 chars
   ```

3. Verify permissions in Azure AD:
   - Go to App registrations
   - Select your app
   - API permissions should show: Team.ReadBasic.All, Channel.ReadBasic.All, ChannelMessage.Read.All, User.Read.All
   - Status should be "Granted for [directory]"

4. If permissions are missing, add them and re-grant admin consent

### 429 Rate Limited Error

**Symptoms:**
```
[ERROR] Rate limit exceeded
[ERROR] Response: {"error":{"code":"ThrottlingNotice","message":"Service busy"}}
```

**Causes:**
1. Too many requests per minute (Graph API limit: 10,000/min)
2. Concurrent requests from multiple tools

**Solutions:**

1. Add delay between requests:
   ```python
   import time
   time.sleep(1)  # 1 second between requests
   ```

2. Reduce batch size:
   ```python
   --batch-size 10  # Instead of default 50
   ```

3. Run extraction during off-peak hours (less usage on the tenant)

4. If using multiple machines, stagger the extraction timing

### 404 Not Found Error

**Symptoms:**
```
[ERROR] Team not found: 48b6183d-ff12-458b-ae2b-37bef6628149
```

**Causes:**
1. Team ID is incorrect
2. Team was deleted
3. Service principal doesn't have access to team

**Solutions:**

1. Verify the team exists in Teams:
   ```bash
   curl -X GET https://graph.microsoft.com/v1.0/me/joinedTeams -H "Authorization: Bearer $TOKEN"
   ```

2. If the team was recently deleted, it may still be recoverable (soft delete)

3. Ensure service principal has been added to the team

### Timeout Errors

**Symptoms:**
```
[ERROR] Request timed out after 30 seconds
```

**Causes:**
1. Network latency
2. Graph API is slow
3. Channel has too many messages

**Solutions:**

1. Increase timeout:
   ```bash
   export GRAPH_API_TIMEOUT=60  # 60 seconds instead of 30
   ```

2. Reduce message batch size:
   ```python
   --max-messages 25  # Instead of 50
   ```

3. Check network connectivity:
   ```bash
   ping graph.microsoft.com
   ```

## Transformation Issues

### HTML Stripping Errors

**Symptoms:**
```
[WARNING] Message ID 123: Failed to parse HTML content
```

**Causes:**
1. Malformed HTML in Teams message
2. Unsupported HTML tags

**Solution:**
The script continues with the raw HTML content preserved. This is intentional. Check the message in Teams to see if it displays correctly.

### Timestamp Conversion Errors

**Symptoms:**
```
[ERROR] Invalid timestamp format: "not-a-date"
```

**Causes:**
1. Teams export has malformed timestamp
2. Script doesn't handle a specific date format

**Solution:**

1. Check the problematic message in Teams export:
   ```bash
   grep "not-a-date" teams_export/channels.json
   ```

2. The script logs the message ID. Review that message directly in Teams to understand the issue.

3. If many messages have bad timestamps, the Teams export may be corrupted. Re-export.

### JSONL Format Validation Errors

**Symptoms:**
```
[ERROR] Line 42: Invalid JSON
```

**Causes:**
1. Improper escaping of special characters
2. Missing or extra quotes
3. Invalid timestamp format

**Solution:**

1. Validate the JSONL file:
   ```bash
   python3 -c "
   import json
   with open('import_data.jsonl') as f:
       for i, line in enumerate(f, 1):
           try:
               json.loads(line)
           except json.JSONDecodeError as e:
               print(f'Line {i}: {e}')
               print(f'Content: {line[:100]}')
   "
   ```

2. Fix the problematic line manually or re-run transformation

3. Re-run validation before import

## Import Issues

### Import Process Hangs

**Symptoms:**
```
Processing import file (30%)
[Hangs indefinitely]
```

**Causes:**
1. Mattermost server is under heavy load
2. Database connection issue
3. Disk space issue

**Solutions:**

1. Check Mattermost server health:
   ```bash
   ssh ubuntu@mattermost-server
   top  # Check CPU and memory
   df -h  # Check disk space
   ```

2. Check PostgreSQL connection:
   ```bash
   psql -h localhost -U mmuser -d mattermost -c "SELECT COUNT(*) FROM Users;"
   ```

3. Check Mattermost logs:
   ```bash
   tail -f /opt/mattermost/logs/mattermost.log
   ```

4. If disk is full, free space and restart Mattermost:
   ```bash
   sudo systemctl stop mattermost
   # Free some space
   sudo systemctl start mattermost
   ```

### Import Fails with User Errors

**Symptoms:**
```
[ERROR] Line 45: User not found: john-doe
```

**Causes:**
1. User record is missing or has incorrect username
2. User record comes after post record

**Solutions:**

1. Check that all users referenced in posts are defined:
   ```bash
   grep '"user":' import_data.jsonl | sort -u > referenced_users.txt
   grep '"username":' import_data.jsonl | grep '"user":' > defined_users.txt
   comm -23 <(sort referenced_users.txt) <(sort defined_users.txt)
   ```

2. Verify user records come before posts:
   ```bash
   head -20 import_data.jsonl  # Check first few lines
   grep '"type": "user"' import_data.jsonl | wc -l  # Count user records
   grep '"type": "post"' import_data.jsonl | head -1  # First post
   ```

3. Re-run transformation to regenerate JSONL

### Import Fails with Channel Errors

**Symptoms:**
```
[ERROR] Line 67: Channel not found: general
```

**Causes:**
1. Channel record is missing
2. Team/channel reference mismatch

**Solutions:**

1. Verify channel records exist:
   ```bash
   grep '"type": "channel"' import_data.jsonl | wc -l
   ```

2. Check that channels match teams:
   ```bash
   grep '"type": "channel"' import_data.jsonl | grep '"team": "it-department"'
   ```

3. Re-run transformation

## Post-Import Verification Issues

### Messages Don't Appear in Mattermost

**Symptoms:**
Channels are created but contain no messages.

**Causes:**
1. Import completed but posts weren't created (rare)
2. Channels were created but post linking failed
3. Messages have invalid timestamps

**Solutions:**

1. Check import job details:
   ```bash
   ./bin/mmctl import job list
   ./bin/mmctl import job show {JOB_ID}
   ```

2. Check Mattermost application logs:
   ```bash
   tail -100 /opt/mattermost/logs/mattermost.log | grep -i error
   ```

3. Verify message count:
   ```bash
   ./bin/mmctl channel list {team-name}
   # Should show post counts
   ```

4. If posts are missing, re-run import from JSONL backup

### Messages Appear Out of Order

**Symptoms:**
Messages in Mattermost don't match chronological order in Teams.

**Causes:**
1. Timestamps were not converted correctly
2. Timestamps are in seconds instead of milliseconds

**Solution:**

1. Check timestamp values in JSONL:
   ```bash
   grep '"type": "post"' import_data.jsonl | head -5 | python3 -m json.tool | grep create_at
   ```

2. Timestamps should be 13-digit numbers:
   ```
   1705318245000 ✓ (correct)
   1705318245    ✗ (wrong - in seconds)
   ```

3. If timestamps are wrong, re-run transformation with debugging:
   ```bash
   python3 scripts/transform/transform.py \
     --input teams_export/ \
     --output mattermost_import/ \
     --debug
   ```

### Sender Names Are Incorrect

**Symptoms:**
Messages show wrong usernames or empty senders.

**Causes:**
1. User mapping is incorrect
2. User record is missing
3. Message references non-existent user

**Solutions:**

1. Check user mapping:
   ```bash
   python3 -c "
   email = 'john.doe@company.com'
   username = email.split('@')[0].replace('.', '-').lower()
   print(f'{email} -> {username}')
   "
   ```

2. Verify user exists in Mattermost:
   ```bash
   ./bin/mmctl user list | grep john-doe
   ```

3. If user is missing, add manually:
   ```bash
   ./bin/mmctl user create --username john-doe --email john.doe@company.com --password temp
   ```

## Performance Issues

### Extraction Is Very Slow

**Causes:**
1. Network latency
2. Graph API rate limiting
3. Large message volumes

**Solutions:**

1. Monitor progress:
   ```bash
   tail -f export.log | grep INFO
   ```

2. Calculate estimated time:
   ```
   If extracting 1,847 messages at 50/page = 37 pages
   At 2 seconds per page = 74 seconds minimum
   With rate limiting delays, expect 5-10 minutes
   ```

3. Consider splitting export:
   - Run separate exports for different teams
   - Merge results afterward

### Transformation Is Slow

**Causes:**
1. Large number of messages
2. Complex HTML content
3. Insufficient CPU

**Solutions:**

1. Check system resources:
   ```bash
   top
   ```

2. Reduce batch size:
   ```bash
   python3 scripts/transform/transform.py \
     --batch-size 100 \
     --input teams_export/ \
     --output mattermost_import/
   ```

### Import Is Slow

**Causes:**
1. Mattermost server is underpowered
2. PostgreSQL is slow
3. Disk I/O bottleneck

**Solutions:**

1. Check Mattermost resource usage:
   ```bash
   free -h  # Memory
   iostat -x 1 5  # Disk I/O
   ```

2. Allocate more resources:
   - Add CPU cores
   - Increase RAM to 32GB+
   - Use SSD for database

3. Consider distributed import (advanced):
   - Split JSONL into multiple files
   - Import into different Mattermost instances
   - Merge afterward

## Common Command Reference

```bash
# Verify Teams extraction
curl -X GET "https://graph.microsoft.com/v1.0/me/joinedTeams" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

# Check JSONL syntax
python3 -m json.tool < import_data.jsonl > /dev/null && echo "Valid"

# Count records in JSONL
wc -l import_data.jsonl

# Check Mattermost status
./bin/mmctl system status

# List all teams post-import
./bin/mmctl team list

# Count messages in channel
./bin/mmctl channel search {channel-name}

# View import errors
./bin/mmctl import job show {JOB_ID} 2>&1 | grep -i error

# Database backup
pg_dump -h localhost -U mmuser -d mattermost > backup.sql

# Database restore
psql -h localhost -U mmuser -d mattermost < backup.sql
```

## Getting Help

If you encounter an issue not covered here:

1. Check the logs:
   ```bash
   tail -50 export.log
   tail -50 /opt/mattermost/logs/mattermost.log
   ```

2. Review the relevant documentation:
   - [migration-challenges.md](migration-challenges.md) for design decisions
   - [graph-api-guide.md](graph-api-guide.md) for API issues
   - [mattermost-overview.md](../docs/mattermost-overview.md) for import format

3. Consult official documentation:
   - [Microsoft Graph API docs](https://docs.microsoft.com/en-us/graph/api/overview)
   - [Mattermost Bulk Import](https://docs.mattermost.com/manage/import-data.html)
   - [Mattermost Troubleshooting](https://docs.mattermost.com/manage/troubleshooting.html)
