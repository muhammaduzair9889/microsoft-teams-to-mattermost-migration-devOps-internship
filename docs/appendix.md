# Appendix

## A. Glossary

**Access Token:** A bearer token used to authenticate API requests. Issued by Azure AD, expires after 1 hour.

**Adaptive Card:** A Teams-specific rich content format that renders interactive elements. Not compatible with Mattermost.

**JSONL:** JSON Lines format, where each line is a separate JSON object. Used for Mattermost bulk import.

**mmctl:** Mattermost command-line administration tool. Used to upload and process bulk import files.

**OAuth 2.0:** Authorization protocol. Client credentials flow allows server-to-server authentication without user interaction.

**Pagination:** Splitting large result sets across multiple pages. Graph API returns up to 50 items per page.

**Rate Limiting:** API throttling mechanism. Graph API limits to 10,000 requests per minute per app.

**JSONL:** JSON Lines - one JSON object per line, used for Mattermost bulk import.

**Service Principal:** An application identity in Azure AD. Granted permissions to access Graph API.

**Webhook:** HTTP callback mechanism. Allows external systems to push data into Mattermost or receive notifications.

## B. Glossary: Teams Terminology

**Channel:** Conversation space within a Team. Can be standard (open) or private (restricted).

**Team:** Workspace containing channels, members, and resources. Similar to Mattermost Team.

**Message:** Individual post within a channel. Can have replies (threads), reactions, and attachments.

**Mention:** Reference to a user using @username syntax.

**Reaction:** Emoji response to a message (e.g., thumbs up, smiley face).

**Reply:** Response to a specific message within a thread.

**SharePoint:** Microsoft's document management and collaboration platform. Stores files shared in Teams.

**OneDrive:** Microsoft's cloud storage service. Stores personal files and Teams recordings.

## C. File Size Estimates

**Single JSONL Record Sizes:**

| Record Type | Typical Size |
|-------------|--------------|
| Version record | 30 bytes |
| Team record | 200-500 bytes |
| Channel record | 300-800 bytes |
| User record | 200-500 bytes |
| Post record (short message) | 200-500 bytes |
| Post record (long message) | 1-5 KB |

**Total File Sizes by Migration Scale:**

| Scale | Teams | Channels | Users | Messages | Total JSONL |
|-------|-------|----------|-------|----------|------------|
| Small | 3 | 12 | 24 | 1,847 | 2-3 MB |
| Medium | 10 | 50 | 100 | 50,000 | 50-100 MB |
| Large | 50 | 200 | 500 | 500,000 | 500 MB - 1 GB |
| Enterprise | 200+ | 1000+ | 2000+ | 5M+ | 5-10 GB+ |

Actual sizes depend on message length, amount of HTML tags, and number of mentions/attachments.

## D. Time Estimates

**Graph API Extraction:**
- Rate limit: 10,000 requests/minute
- Message fetch: 50 messages per request, 0.5 second delay between requests
- Estimated rate: 100-200 messages/second
- 1,847 messages ≈ 10-20 minutes
- Large migrations (1M messages) ≈ 2-6 hours

**JSON Transformation:**
- Processing rate: 1,000-5,000 messages/second
- 1,847 messages ≈ 1 minute
- Large migrations ≈ 5-20 minutes

**Mattermost Import:**
- Processing rate: 500-2,000 records/second
- 2,500 total records (1,847 posts + teams/channels/users) ≈ 5 minutes
- Large migrations ≈ 10-60 minutes

**Total Migration Time:**
- Small: 30-45 minutes
- Medium: 2-4 hours
- Large: 6-12 hours
- Enterprise: 12+ hours

## E. PostgreSQL Backup and Recovery

### Full Backup

```bash
pg_dump -U mmuser -h localhost -d mattermost > backup_full.sql
```

### Incremental Backup (WAL Archiving)

```bash
# Enable WAL archiving in postgresql.conf
wal_level = archive
archive_mode = on
archive_command = 'cp %p /archive/%f'

# Create backup
pg_basebackup -D /backup/mattermost -P -v

# Archive recent WAL files
cp /var/lib/postgresql/13/main/pg_wal/* /archive/
```

### Restore from Full Backup

```bash
# Stop Mattermost
sudo systemctl stop mattermost

# Restore database
psql -U mmuser -d mattermost < backup_full.sql

# Start Mattermost
sudo systemctl start mattermost
```

### Restore with Point-in-Time Recovery

```bash
# Restore base backup
pg_basebackup -D /recovery -P

# Configure recovery.conf
cp /recovery/backup_label /recovery/recovery.conf

# Run recovery
postgres -D /recovery

# Verify success
psql -d mattermost -c "SELECT COUNT(*) FROM Posts;"
```

## F. Network Topology

**Typical Migration Network:**

```
┌─────────────────────────────────────────────────────┐
│ Internet                                            │
│ ┌────────────────────────────────────────────────┐  │
│ │ Microsoft Cloud                                │  │
│ │  ┌──────────────────────────────────────────┐ │  │
│ │  │ Azure AD (OAuth token endpoint)           │ │  │
│ │  │ Graph API (teams, channels, messages)     │ │  │
│ │  │ SharePoint (file storage)                 │ │  │
│ │  └──────────────────────────────────────────┘ │  │
│ └────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
           ↕ HTTPS
    ┌──────────────────────────────────────────────┐
    │ Your Organization Network                     │
    │                                               │
    │ ┌─────────────────────────────────────────┐  │
    │ │ Administrator Workstation                │  │
    │ │ (extraction scripts)                    │  │
    │ │ (transformation scripts)                │  │
    │ └─────────────────────────────────────────┘  │
    │           ↕ SCP                               │
    │ ┌─────────────────────────────────────────┐  │
    │ │ Mattermost Server (Ubuntu 22.04)        │  │
    │ │ ┌─────────────────┐ ┌────────────────┐ │  │
    │ │ │ Mattermost App  │ │ PostgreSQL DB  │ │  │
    │ │ └─────────────────┘ └────────────────┘ │  │
    │ └─────────────────────────────────────────┘  │
    │           ↕ HTTPS                            │
    │ ┌─────────────────────────────────────────┐  │
    │ │ Reverse Proxy (Nginx)                   │  │
    │ │ (SSL/TLS termination)                  │  │
    │ └─────────────────────────────────────────┘  │
    └──────────────────────────────────────────────┘
           ↕ HTTPS
    ┌──────────────────────────────────────────────┐
    │ Users                                         │
    │ (web browser, mobile app)                    │
    └──────────────────────────────────────────────┘
```

## G. Firewall Rules Reference

**Mattermost Server Inbound:**

```
Source          Port    Protocol    Purpose
─────────────────────────────────────────────────
0.0.0.0/0       80      TCP         HTTP (redirect to HTTPS)
0.0.0.0/0       443     TCP         HTTPS (Mattermost web)
Admin network   22      TCP         SSH (administration)
```

**Mattermost Server Outbound:**

```
Destination     Port    Protocol    Purpose
─────────────────────────────────────────────────
Microsoft.com   443     TCP         Graph API calls
DNS servers     53      TCP/UDP     DNS resolution
SMTP server     25/587  TCP         Email (if configured)
```

**PostgreSQL (Local Only):**

```
Source          Port    Protocol    Purpose
─────────────────────────────────────────────────
127.0.0.1       5432    TCP         Local connections only
```

## H. Resource Allocation Recommendations

**Workstation (Extraction/Transformation):**
- CPU: 2+ cores
- RAM: 4+ GB
- Storage: Enough for export data + JSONL (see size estimates)
- Network: Fast (1 Mbps+)

**Mattermost Server:**
- **Small (< 100 users):**
  - CPU: 2-4 cores
  - RAM: 8-16 GB
  - Storage: 50 GB SSD
  - Database: Single PostgreSQL instance

- **Medium (100-1000 users):**
  - CPU: 4-8 cores
  - RAM: 16-32 GB
  - Storage: 200+ GB SSD
  - Database: PostgreSQL with backups

- **Large (> 1000 users):**
  - CPU: 8+ cores
  - RAM: 32-64 GB
  - Storage: 500+ GB SSD with RAID
  - Database: PostgreSQL with replication or read replicas

## I. Python Dependency Tree

Core dependencies and their purposes:

```
requests
  └─ Used for: HTTP calls to Graph API and Mattermost API
  └─ Why: Standard, well-maintained HTTP client

python-dotenv
  └─ Used for: Loading environment variables from .env file
  └─ Why: Secure credential management

pytest
  └─ Used for: Running test suite
  └─ Why: Standard Python testing framework

rich
  └─ Used for: Colored output and progress bars
  └─ Why: Better user feedback during long operations
```

## J. Common Command Cheat Sheet

```bash
# Extract data from Teams
source .env
python3 scripts/export/export_channels.py --output teams_export/
python3 scripts/export/export_messages.py --teams-file teams_export/channels.json --output teams_export/

# Transform to Mattermost format
python3 scripts/transform/transform.py --input teams_export/ --output mattermost_import/

# Prepare and upload
./scripts/import/prepare_import.sh --input mattermost_import/ --output import_data.zip
scp import_data.zip ubuntu@mattermost-server:/tmp/

# SSH to server
ssh ubuntu@mattermost-server
cd /opt/mattermost

# Import into Mattermost
./bin/mmctl import upload /tmp/import_data.zip
./bin/mmctl import process import_data.zip

# Verify
./bin/mmctl team list
./bin/mmctl channel list it-department
./bin/mmctl user list | wc -l

# Database operations
psql -U mmuser -d mattermost -c "SELECT COUNT(*) FROM Posts;"
pg_dump -U mmuser -d mattermost > backup.sql

# System checks
./bin/mmctl system status
systemctl status mattermost
tail -50 /opt/mattermost/logs/mattermost.log
```

## K. Troubleshooting Decision Tree

```
Issue: Migration not starting
  ├─ Check: Can authenticate to Graph API?
  │   └─ No → Fix credentials, regenerate token
  │   └─ Yes → Continue
  ├─ Check: Can reach Mattermost server?
  │   └─ No → Check network, firewall
  │   └─ Yes → Continue
  └─ Check: Mattermost service running?
      └─ No → Start it
      └─ Yes → Debug extraction logs

Issue: Extraction failing
  ├─ Check: Rate limited (429 error)?
  │   └─ Yes → Add delays, retry later
  │   └─ No → Continue
  ├─ Check: Permissions error (403)?
  │   └─ Yes → Re-grant admin consent in Azure AD
  │   └─ No → Continue
  └─ Check: Network error?
      └─ Yes → Restart, check connectivity
      └─ No → Debug script logs

Issue: Import failing
  ├─ Check: JSONL format valid?
  │   └─ No → Re-transform
  │   └─ Yes → Continue
  ├─ Check: Mattermost resources?
  │   └─ Low → Allocate more RAM/CPU
  │   └─ OK → Continue
  └─ Check: Database space?
      └─ Full → Free space, restart
      └─ OK → Check mmctl logs

Issue: Data incorrect post-import
  ├─ Check: Message count matches?
  │   └─ No → Investigate missing messages
  │   └─ Yes → Continue
  ├─ Check: Timestamps correct?
  │   └─ No → Re-transform with correct timezone
  │   └─ Yes → Continue
  └─ Check: User mapping correct?
      └─ No → Recreate user accounts, re-import
      └─ Yes → Migration successful
```

## L. Useful Links

**Official Documentation:**
- [Microsoft Graph API](https://docs.microsoft.com/en-us/graph/api/overview)
- [Mattermost Documentation](https://docs.mattermost.com/)
- [Mattermost Bulk Import](https://docs.mattermost.com/manage/import-data.html)

**Azure AD:**
- [App Registration Portal](https://portal.azure.com)
- [Azure AD Concepts](https://docs.microsoft.com/en-us/azure/active-directory/fundamentals/)

**PostgreSQL:**
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Backup and Recovery](https://www.postgresql.org/docs/current/backup.html)

**Ubuntu/Linux:**
- [Ubuntu Server Documentation](https://ubuntu.com/server/docs)
- [Systemctl Reference](https://man7.org/linux/man-pages/man1/systemctl.1.html)

## M. Migration Checklist Template

Use this checklist for your migration project:

```
PRE-MIGRATION
[ ] Stakeholder approval obtained
[ ] Teams identified for migration
[ ] Migration schedule defined
[ ] Teams backup created
[ ] Mattermost server prepared
[ ] Administrator training completed

EXTRACTION
[ ] Azure AD app registered
[ ] Permissions granted
[ ] Credentials stored securely
[ ] Extraction script tested
[ ] Full extraction completed
[ ] Data validated

TRANSFORMATION
[ ] Transformation script reviewed
[ ] Sample data tested
[ ] Full transformation completed
[ ] Transformation report reviewed
[ ] File attachment manifest reviewed

IMPORT
[ ] JSONL validated
[ ] ZIP archive created
[ ] PostgreSQL backup created
[ ] Import completed
[ ] Import logs reviewed
[ ] No critical errors found

POST-IMPORT
[ ] Verification checklist completed
[ ] Admin roles assigned
[ ] Users notified
[ ] Support plan documented
[ ] Monitoring configured

DECOMMISSION
[ ] Teams accessed by users confirmed
[ ] Teams data exported for archives
[ ] Teams service disabled
[ ] Migration completed
```

---

**Document Version:** 1.0
**Last Updated:** January 2024
**Maintained By:** DevOps Team
