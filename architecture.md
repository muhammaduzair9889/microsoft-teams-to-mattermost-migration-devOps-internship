# Migration Architecture

## System Overview

The migration system is designed as a three-phase pipeline that transforms Microsoft Teams data into a format compatible with Mattermost's bulk import tool.

```
┌─────────────────────┐
│  Microsoft Teams    │
│  (Azure AD + Graph) │
└──────────┬──────────┘
           │
    ┌──────▼──────┐
    │ EXTRACTION  │
    │  (Python)   │
    └──────┬──────┘
           │
    ┌──────▼──────────────┐
    │  teams_export.json  │
    │  (Hierarchical JSON)│
    └──────┬──────────────┘
           │
    ┌──────▼────────────┐
    │ TRANSFORMATION    │
    │ (Python pipeline) │
    └──────┬────────────┘
           │
    ┌──────▼──────────────┐
    │ import_data.jsonl   │
    │ (Mattermost format) │
    └──────┬──────────────┘
           │
    ┌──────▼──────────┐
    │  ZIP ARCHIVE    │
    │  (mmctl ready)  │
    └──────┬──────────┘
           │
    ┌──────▼──────────────┐
    │  Mattermost Server  │
    │  (mmctl import)     │
    └─────────────────────┘
```

## Phase 1: Extraction

### Data Source
The extraction phase reads from Microsoft Teams via the Microsoft Graph API. The API requires OAuth 2.0 authentication using the client credentials flow.

**Authentication Flow:**
1. Application is registered in Azure Active Directory
2. Admin grants application permissions (Team.ReadBasic.All, Channel.ReadBasic.All, etc.)
3. Client ID and Client Secret are used to request a bearer token
4. Token is used to make authenticated HTTP requests to Graph API endpoints

**Graph API Endpoints Used:**
- `GET /me/joinedTeams` - List all teams user has access to
- `GET /teams/{id}/channels` - List channels in a team
- `GET /teams/{id}/channels/{id}/messages` - List messages in a channel
- `GET /users` - List all users in the organization

**Pagination:**
The Graph API returns up to 50 items per page. Responses include an `@odata.nextLink` field containing the URL for the next page. The extraction script automatically follows this link until all pages are retrieved. Rate limiting (429 responses) is handled with exponential backoff.

### Output Structure
The extraction phase produces a hierarchical JSON structure:

```json
{
  "teams": [
    {
      "id": "team-uuid",
      "displayName": "IT Department",
      "description": "IT team communications",
      "channels": [
        {
          "id": "channel-uuid",
          "name": "general",
          "displayName": "General",
          "description": "General discussions",
          "messages": [
            {
              "id": "message-uuid",
              "sender": "john.doe@company.com",
              "timestamp": "2024-01-15T10:30:00Z",
              "body": "<div>Message content here</div>",
              "reactions": []
            }
          ]
        }
      ]
    }
  ],
  "users": [
    {
      "id": "user-uuid",
      "email": "john.doe@company.com",
      "displayName": "John Doe"
    }
  ]
}
```

## Phase 2: Transformation

The transformation phase converts Teams JSON structure to Mattermost JSONL bulk import format. This involves several sub-processes:

### 2.1 Data Mapping

| Teams Field | Mattermost Field | Transformation |
|------------|-----------------|-----------------|
| team.displayName | team.display_name | Direct copy |
| team.id | team.name | Sanitized (lowercase, alphanumeric + dash) |
| channel.name | channel.name | Sanitized (lowercase, alphanumeric + dash) |
| channel.displayName | channel.display_name | Direct copy |
| user.email | user.email | Direct copy |
| user.email | user.username | Extract part before @ |
| message.body (HTML) | post.message | Strip HTML tags, convert to plain text |
| message.timestamp (ISO 8601) | post.create_at | Convert to Unix timestamp (milliseconds) |
| message.sender | post.user | Map to corresponding username |

### 2.2 Text Processing Pipeline

**HTML Cleanup:** Teams stores message content as HTML. Before import, all HTML tags are stripped:

```
Input:  "<p>This is <strong>bold</strong> text</p>"
Output: "This is bold text"
```

**Whitespace Normalization:** Multiple newlines are collapsed, leading/trailing whitespace is trimmed:

```
Input:  "Message\n\n\n\nwith\n\n\nlines"
Output: "Message\nwith\nlines"
```

**Character Encoding:** All text is normalized to UTF-8 and invalid characters are replaced with substitution character (U+FFFD).

### 2.3 Timestamp Conversion

Teams uses ISO 8601 format with UTC timezone:
```
2024-01-15T10:30:45.123Z
```

Mattermost expects Unix timestamp in milliseconds (13-digit number):
```
1705318245123
```

The conversion process:
1. Parse ISO 8601 string to Python datetime object
2. Convert to Unix timestamp (seconds since epoch)
3. Multiply by 1000 to get milliseconds
4. Truncate to integer

### 2.4 User Mapping

The transformation script creates a mapping table from Teams email addresses to Mattermost usernames. Email format is preserved as the email field, but username is derived by:
1. Extracting the part before the @ sign
2. Converting to lowercase
3. Replacing dots with hyphens
4. Limiting to 64 characters

Example:
```
Teams Email:        john.doe@company.com
Mattermost Email:   john.doe@company.com
Mattermost Username: john-doe
```

### 2.5 Output Format: JSONL

The output is JSON Lines format (one JSON object per line). Order is critical for import:

1. **Version record** (required, must be first)
   ```json
   {"type": "version", "version": 1}
   ```

2. **Team records** (one per team)
   ```json
   {"type": "team", "team": {"name": "it-department", "display_name": "IT Department", "type": "O"}}
   ```

3. **Channel records** (one per channel, grouped by team)
   ```json
   {"type": "channel", "channel": {"team": "it-department", "name": "general", "display_name": "General", "type": "O"}}
   ```

4. **User records** (one per user, deduplicated)
   ```json
   {"type": "user", "user": {"username": "john-doe", "email": "john.doe@company.com", "nickname": "John Doe"}}
   ```

5. **Post records** (messages, in chronological order per channel)
   ```json
   {"type": "post", "post": {"team": "it-department", "channel": "general", "user": "john-doe", "message": "Message content", "create_at": 1705318245123}}
   ```

## Phase 3: Import

### Pre-Import Preparation

Before importing, the JSONL file is packaged into a ZIP archive suitable for the mmctl tool. If file attachments were included, they would be placed in a `data/` subdirectory within the ZIP.

```
import_data.zip
├── import_data.jsonl          (required)
└── data/                      (optional, for attachments)
    ├── file1.pdf
    └── file2.docx
```

### Import Process

The mmctl tool processes imports in stages:

1. **Upload:** The ZIP file is transmitted to the Mattermost server via mmctl
2. **Validation:** The file structure and JSONL format are validated
3. **Processing:** Records are processed in order:
   - Teams are created
   - Channels are created and assigned to teams
   - Users are created
   - Posts are created and linked to channels
   - Channel memberships are established
4. **Indexing:** Search indexes are updated for new content
5. **Notification:** Optional email notifications are sent (typically disabled during import)

### Error Handling

The import process does not stop at errors; instead, it logs problems and continues processing. Common errors include:

- **Duplicate records:** If a user or channel already exists, the import skips creation (depends on configuration)
- **Invalid timestamps:** Malformed create_at values are replaced with current timestamp
- **Missing references:** If a post references a non-existent user, the user field is left blank
- **Encoding errors:** Non-UTF-8 characters in messages are converted to substitution characters

A detailed error report is generated after import completion.

## Data Flow Example

This example traces a single message through the entire pipeline:

**Original Teams Message:**
```json
{
  "id": "msg-123",
  "sender": "sarah.khan@company.com",
  "timestamp": "2024-01-10T14:30:00Z",
  "body": "<p>Team meeting <strong>rescheduled</strong> to 3pm</p>",
  "reactions": ["👍"]
}
```

**After Extraction:** (saved in teams_export/channels.json)
```json
{
  "teams": [
    {
      "displayName": "IT Department",
      "channels": [
        {
          "name": "general",
          "messages": [
            {
              "sender": "sarah.khan@company.com",
              "timestamp": "2024-01-10T14:30:00Z",
              "body": "<p>Team meeting <strong>rescheduled</strong> to 3pm</p>"
            }
          ]
        }
      ]
    }
  ]
}
```

**After Transformation:** (line in import_data.jsonl)
```json
{"type": "post", "post": {"team": "it-department", "channel": "general", "user": "sarah-khan", "message": "Team meeting rescheduled to 3pm", "create_at": 1704886200000}}
```

**After Import:** (viewable in Mattermost UI)
- Team: IT Department
- Channel: #general
- User: sarah-khan
- Message: "Team meeting rescheduled to 3pm"
- Timestamp: Jan 10, 2:30 PM (displayed in user's timezone)

## Performance Characteristics

### Extraction Phase
- **Rate:** Approximately 100-200 messages per second (limited by Graph API rate limits)
- **Bottleneck:** Azure AD service throttling (10,000 requests per minute per app)
- **Optimization:** Split extraction across multiple machines or use higher-tier service plans

### Transformation Phase
- **Rate:** Approximately 1,000-5,000 messages per second (CPU-limited)
- **Bottleneck:** HTML parsing and text processing
- **Optimization:** Multi-threaded transformation (optional, not default)

### Import Phase
- **Rate:** Approximately 500-2,000 records per second
- **Bottleneck:** PostgreSQL write throughput and Mattermost indexing
- **Optimization:** Increase Mattermost server resources (CPU, RAM, SSD)

## Error Recovery

If the extraction process is interrupted, it can be resumed from the last successfully retrieved team/channel. The script maintains progress markers to avoid re-fetching data.

If the transformation fails, it can be re-run on the same export data without consequence.

If the import fails partway through, the import file can be re-processed. Mattermost's import is idempotent for most record types (duplicate team names are ignored, new channels are created, existing channels are skipped).

## Limitations and Design Decisions

**Why Messages Only, Not Attachments?**
File attachments stored in SharePoint require separate handling because:
1. They must be downloaded via separate SharePoint APIs (not Graph API)
2. They must be re-uploaded to Mattermost's file store
3. Message references must be updated post-import to point to new file IDs

This project treats file migration as a separate post-import task, with a manifest generated listing all file references.

**Why No Video/Call Logs?**
Teams call recordings are stored in OneDrive and are not accessible via the standard Teams/Graph API endpoints used in this project. They require special handling and should be archived separately.

**Why No Adaptive Cards or Rich Formatting?**
Mattermost's message format is plain text with Markdown support. Teams-specific rich formatting (Adaptive Cards, GIF reactions) are not translatable. A reference to these elements is preserved in the message text when encountered.

**Why New User Accounts Instead of LDAP Sync?**
The project creates new user accounts with the extracted Teams data. If the organization uses LDAP/Active Directory with Mattermost, the accounts will be duplicates. It's recommended to skip user creation in the JSONL and let LDAP sync instead.
