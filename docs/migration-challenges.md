# Migration Challenges and Solutions

This document describes common technical challenges in Teams-to-Mattermost migration and the design decisions made to address them.

## Data Format Incompatibilities

### Challenge: HTML Content in Teams vs Plain Text in Mattermost

**Problem:**
Teams stores message content as HTML. Mattermost expects plain text or Markdown. Converting between them loses formatting information.

**Teams Message:**
```html
<div><p>This is <strong>bold</strong> and <em>italic</em> text.</p></div>
<ul><li>Item 1</li><li>Item 2</li></ul>
```

**Mattermost-Compatible:**
```
This is bold and italic text.
- Item 1
- Item 2
```

**Solution:**
Use regex-based HTML stripping to extract plain text. While formatting is lost, message content is preserved. For critical documentation, users can manually re-format post-import.

### Challenge: Emoji and Reactions

**Problem:**
Teams supports rich emoji reactions and GIF reactions. Mattermost supports named emoji reactions but not GIFs.

**Solution:**
Skip emoji reactions during migration. They represent metadata rather than content. Users can manually add reactions post-import if needed.

### Challenge: Rich Formatting (Adaptive Cards)

**Problem:**
Teams supports Adaptive Cards, which are interactive JSON structures that render as rich UI. Mattermost doesn't support this.

**Solution:**
Convert Adaptive Cards to plain text representation, e.g., "Adaptive Card: Poll - Choose your favorite feature". Include a comment in the message body noting that rich formatting was present.

## API and Authentication Challenges

### Challenge: Rate Limiting

**Problem:**
Graph API enforces rate limits (10,000 requests per minute). Large migrations exceed this limit.

**Status:** 429 Too Many Requests

**Solution:**
Implement exponential backoff with jitter:
```python
for attempt in range(5):
    try:
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        return resp
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            wait_time = 2 ** attempt + random.random()
            print(f"Rate limited. Waiting {wait_time} seconds...")
            time.sleep(wait_time)
        else:
            raise
```

### Challenge: Token Expiration

**Problem:**
Tokens expire after 1 hour. Long-running migrations exceed this limit.

**Solution:**
Implement token refresh logic that detects expiration and obtains a new token automatically.

### Challenge: Pagination Handling

**Problem:**
Large channels have thousands of messages spread across many pages. Missing pages means losing message history.

**Solution:**
Strictly follow `@odata.nextLink` URLs until all pages are exhausted. Verify item counts against API metadata.

## User Mapping Challenges

### Challenge: Email Address Conflicts

**Problem:**
Teams uses email addresses as unique user identifiers. Mattermost usernames can be arbitrary. If two users have the same email address (unusual but possible), mapping fails.

**Solution:**
Use email as the primary identifier. If duplicates exist, append a numeric suffix (john.doe, john.doe2, john.doe3). Document duplicates in the transformation report.

### Challenge: Invalid Email Addresses

**Problem:**
Some users may have invalid email addresses in Teams (e.g., "user@local" without a domain). Mattermost requires valid email format.

**Solution:**
Replace invalid emails with placeholders (user+invalid@migration.local) and flag in the report for manual correction.

### Challenge: External Guest Users

**Problem:**
Teams includes external (guest) users from partner organizations. These users may not have valid internal email addresses.

**Solution:**
Include guest users in the import with their Teams email addresses. Post-import, administrators can manually fix email addresses or remove if necessary.

## Timestamp Challenges

### Challenge: Timezone Conversion

**Problem:**
Teams stores timestamps in ISO 8601 UTC format. Mattermost expects Unix epoch in milliseconds. Incorrect conversion loses accuracy.

**Teams Format:**
```
2024-01-15T14:30:45.123Z
```

**Mattermost Format:**
```
1705338645123 (milliseconds)
```

**Solution:**
Use Python's `datetime` and `timestamp()` methods for accurate conversion:

```python
from datetime import datetime

iso_str = "2024-01-15T14:30:45.123Z"
dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
epoch_ms = int(dt.timestamp() * 1000)
```

### Challenge: Message Ordering

**Problem:**
If timestamps are incorrect, messages appear out of chronological order in Mattermost.

**Solution:**
Validate timestamp ordering in the transformation report. Flag messages with timestamps earlier than previous messages.

## File Attachment Challenges

### Challenge: SharePoint Storage

**Problem:**
Files in Teams are stored in SharePoint, not locally. Downloading requires SharePoint API access (more complex than Teams API).

**Solution:**
Out of scope for this project. Generate a manifest of file references and document manual re-upload process.

### Challenge: File References in Messages

**Problem:**
Message HTML includes file attachment references that need to be re-created post-import.

**Solution:**
Extract file references and create a JSON manifest for manual processing. Include instructions for re-uploading files and updating message references.

## Channel Membership Challenges

### Challenge: Private Channel Access

**Problem:**
Private channels have restricted membership. The bulk import format doesn't explicitly specify channel membership.

**Solution:**
Use the extended bulk import format with a "members" array. If not specified, private channels default to open membership post-import (admin must manually restrict).

### Challenge: Team Ownership

**Problem:**
Teams have owners (similar to admins). The bulk import doesn't preserve ownership.

**Solution:**
Document original team owners in a mapping file. Administrators manually promote owners post-import using mmctl.

## Data Validation Challenges

### Challenge: Incomplete Exports

**Problem:**
If extraction is interrupted, some teams/channels/messages are missing. How do we know what's missing?

**Solution:**
Generate summary statistics during extraction:
- Number of teams requested vs. extracted
- Number of channels requested vs. extracted
- Number of messages requested vs. extracted

Compare statistics to detect incomplete exports.

### Challenge: Duplicate Records

**Problem:**
If extraction is re-run, duplicate records could be created.

**Solution:**
Implement deduplication in the transformation script using user email and message ID as primary keys.

## Import Challenges

### Challenge: Import Idempotency

**Problem:**
If an import partially fails and is re-run, should duplicate records be created?

**Solution:**
Mattermost's import tool is idempotent for most record types. Re-importing the same JSONL skips existing records. Safe to retry.

### Challenge: Import Error Recovery

**Problem:**
If import fails, the database may be in an inconsistent state.

**Solution:**
Always backup the PostgreSQL database before import:
```bash
pg_dump mattermost > backup-before-import.sql
```

If import fails, restore:
```bash
psql mattermost < backup-before-import.sql
```

## Post-Import Challenges

### Challenge: User Role Verification

**Problem:**
The import doesn't preserve Teams ownership roles. Admins must be manually reassigned.

**Solution:**
Document team/channel owners in a CSV file during extraction. Provide script to re-promote admins post-import.

### Challenge: Notification Flooding

**Problem:**
When users log in post-import, they receive thousands of notification emails for all imported messages.

**Solution:**
Disable email notifications in Mattermost System Console before import. Re-enable after users have logged in once.

### Challenge: Integration Reconfiguration

**Problem:**
Teams integrations (bots, webhooks, apps) don't transfer to Mattermost.

**Solution:**
Document integrations during analysis phase. Recreate post-import if equivalent Mattermost apps exist.

## Partial Migration Strategy

If a complete Teams-to-Mattermost migration is not feasible, consider a phased approach:

### Phase 1: Historical Archive (Messages Only)
- Import message history into a read-only Mattermost instance
- Users reference this archive for context
- Live communication continues in Teams initially

### Phase 2: Parallel Operation
- Run Teams and Mattermost simultaneously
- Teams as legacy, Mattermost as primary
- New conversations in Mattermost, old history in Mattermost archive

### Phase 3: Teams Decommission
- Turn off Teams access
- All communication in Mattermost

## Mitigation Summary

| Challenge | Mitigation |
|-----------|-----------|
| HTML formatting | Strip to plain text |
| Rate limiting | Exponential backoff |
| Token expiration | Auto-refresh logic |
| Invalid emails | Placeholder replacement |
| File attachments | Manual re-upload (documented) |
| Channel membership | Extended JSONL format |
| Import failures | PostgreSQL backup/restore |
| User roles | Manual post-import assignment |

This project's design addresses each challenge with practical, tested solutions.
