# Mattermost Platform Overview

This document describes Mattermost's data structures, bulk import format, and relevant API endpoints.

## Mattermost Architecture

### Deployment Model

Mattermost is deployed as self-hosted software running on an organization's own servers. A typical deployment includes:

- **Mattermost Server**: The core application (Go-based)
- **PostgreSQL/MySQL**: Relational database backend
- **File Storage**: Local disk or S3-compatible object storage
- **Reverse Proxy**: Nginx for SSL termination and load balancing
- **mmctl**: Command-line administration tool

The entire stack is deployed on Ubuntu Linux, CentOS, or similar distributions.

### Data Organization

Mattermost organizes communication in a two-level hierarchy:

```
Mattermost Instance
  └── Teams (Workspaces)
        └── Channels (Conversation spaces)
              └── Posts (Messages)
```

### Teams (Workspaces)

In Mattermost, a Team is a workspace containing channels and members.

**Team Properties:**
```json
{
  "name": "it-department",
  "display_name": "IT Department",
  "type": "O",
  "description": "IT team communications",
  "company_name": "ACME Corp",
  "allowed_domains": ""
}
```

**Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| name | string | Unique identifier (lowercase, alphanumeric, hyphens, underscores) |
| display_name | string | Human-readable team name |
| type | "O" or "I" | "O"=Open, "I"=Invite-only |
| description | string | Team purpose and description |

### Channels

Channels are conversation spaces within a Team.

**Channel Properties:**
```json
{
  "team": "it-department",
  "name": "general",
  "display_name": "General",
  "type": "O",
  "description": "General team discussions",
  "purpose": "General discussions"
}
```

**Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| team | string | Parent team name |
| name | string | Unique channel identifier within team |
| display_name | string | Human-readable channel name |
| type | "O" or "P" | "O"=Open, "P"=Private |

**Channel Types:**
- **Open channels**: Visible to all team members
- **Private channels**: Membership restricted
- **Direct message channels**: 1-to-1 conversations (typically not imported)

### Users

Users in Mattermost have local accounts with username, email, and optional profile information.

**User Properties:**
```json
{
  "username": "john-doe",
  "email": "john.doe@company.com",
  "auth_service": "ldap",
  "auth_data": "john.doe",
  "firstname": "John",
  "lastname": "Doe",
  "nickname": "jdoe",
  "password": "",
  "roles": "system_user",
  "locale": "en",
  "timezone": "America/Chicago"
}
```

**Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| username | string | Unique user identifier (alphanumeric, dot, dash, underscore) |
| email | string | Email address (must be unique within instance) |
| firstname | string | First name |
| lastname | string | Last name |
| nickname | string | Display nickname |
| password | string | Password hash (empty for LDAP users) |
| roles | string | User roles: "system_user", "system_admin", etc. |
| auth_service | string | "ldap", "oauth", "email", "username", etc. |

### Posts

Posts are messages within channels.

**Post Properties:**
```json
{
  "team": "it-department",
  "channel": "general",
  "user": "john-doe",
  "message": "This is a message about migration.",
  "type": "message",
  "create_at": 1705318245000,
  "edit_at": 0,
  "delete_at": 0
}
```

**Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| team | string | Parent team name |
| channel | string | Parent channel name |
| user | string | Author username |
| message | string | Message content (plain text or Markdown) |
| type | string | "message" for normal posts |
| create_at | number | Unix timestamp in milliseconds (13 digits) |
| edit_at | number | Timestamp of last edit (0 if never edited) |
| delete_at | number | Deletion timestamp (0 if not deleted) |

### Message Format

Mattermost supports:
- **Plain text**: Simple text messages
- **Markdown**: Bold, italic, code blocks, lists, links, etc.
- **Mentions**: @username references
- **Emoji**: Named emoji reactions

HTML is NOT supported; Teams HTML messages must be converted to plain text during migration.

## Bulk Import Format: JSONL

Mattermost's bulk import tool (mmctl) reads data from JSONL format (JSON Lines). Each line is a separate JSON object representing a record to import.

### Format Overview

The JSONL file must have records in this order:

1. **Version record** (required, must be first)
2. **Team records** (all teams first)
3. **Channel records** (per team)
4. **User records** (all users, deduped)
5. **Post records** (messages, per channel)

### Version Record

```json
{"type": "version", "version": 1}
```

This must be the first line. Version 1 is the current format.

### Team Records

```json
{"type": "team", "team": {"name": "it-department", "display_name": "IT Department", "type": "O"}}
{"type": "team", "team": {"name": "hr-team", "display_name": "HR Team", "type": "O"}}
```

Each team record creates a new Team in Mattermost.

### Channel Records

```json
{"type": "channel", "channel": {"team": "it-department", "name": "general", "display_name": "General", "type": "O"}}
{"type": "channel", "channel": {"team": "it-department", "name": "announcements", "display_name": "Announcements", "type": "O"}}
{"type": "channel", "channel": {"team": "hr-team", "name": "general", "display_name": "General", "type": "O"}}
```

Channels must be grouped by team. The "team" field must match a team name from the team records above.

### User Records

```json
{"type": "user", "user": {"username": "john-doe", "email": "john.doe@company.com", "firstname": "John", "lastname": "Doe"}}
{"type": "user", "user": {"username": "jane-smith", "email": "jane.smith@company.com", "firstname": "Jane", "lastname": "Smith"}}
```

Users are listed once, deduped by username. All users referenced in posts must be defined in user records.

### Post Records

```json
{"type": "post", "post": {"team": "it-department", "channel": "general", "user": "john-doe", "message": "Welcome to the migration!", "create_at": 1705318245000}}
{"type": "post", "post": {"team": "it-department", "channel": "general", "user": "jane-smith", "message": "Great to be here.", "create_at": 1705318260000}}
```

Posts are listed in chronological order. The create_at field must be a Unix timestamp in milliseconds (13-digit number).

## JSONL Validation Rules

The import tool validates records strictly:

1. **Version record** must be first
2. **Team records** must precede all references to those teams
3. **Channel records** must follow their parent team record
4. **User records** must precede post records that reference them
5. **Post records** must reference existing teams, channels, and users
6. **Duplicate names** within a team are skipped (no error)
7. **Missing references** cause the post to be created with empty fields

## Bulk Import Processing

### Upload Phase

The JSONL file is packaged into a ZIP archive and uploaded to the Mattermost server:

```bash
./bin/mmctl import upload import_data.zip
```

The file is stored on the server's filesystem, typically at `/opt/mattermost/imports/`.

### Processing Phase

The import is processed asynchronously:

```bash
./bin/mmctl import process import_data.zip
```

The server reads the JSONL file sequentially and creates records in the database. Processing typically completes in 1-15 minutes depending on data volume.

### Progress Monitoring

Check job status:

```bash
./bin/mmctl import job list
./bin/mmctl import job show {JOB_ID}
```

### Error Handling

If errors occur during import:
- The import continues (does not halt on error)
- Errors are logged and included in a report
- Some records may be partially created
- The import is idempotent for most record types (re-running doesn't create duplicates)

## Bulk Import Limitations

### What Can Be Imported

- Teams and channels (structure)
- User accounts (local or LDAP-synced)
- Messages and post history
- Channel memberships
- Basic user roles

### What Cannot Be Imported

- User profile pictures
- File attachments (require separate upload)
- Message reactions
- Message pins
- Bot accounts and integrations
- Custom emojis
- Webhooks and integrations

These items require manual setup or post-import scripting.

## Mattermost Post Object (REST API)

For reference, the REST API representation of a post:

```json
{
  "id": "post-id-12345",
  "create_at": 1705318245000,
  "update_at": 1705318245000,
  "edit_at": 0,
  "delete_at": 0,
  "is_pinned": false,
  "user_id": "user-id-12345",
  "channel_id": "channel-id-12345",
  "root_id": "",
  "parent_id": "",
  "original_id": "",
  "message": "Message content",
  "type": "message",
  "props": {},
  "hashtags": "",
  "pending_post_id": "",
  "reply_count": 0,
  "last_reply_at": 0,
  "first_inaccessible_post_time": 0,
  "participants": null
}
```

This is the internal representation. Bulk import uses a simplified format (see Post Records above).

## Channel Membership

Mattermost doesn't explicitly import channel membership in bulk import format. Instead:
1. Open channels are accessible to all team members by default
2. Private channels have membership lists (can be set via bulk import with extended syntax)
3. Users see channels in their team sidebar once imported

To explicitly set private channel membership, use the extended import format:

```json
{"type": "channel", "channel": {"team": "it-department", "name": "private-channel", "display_name": "Private Channel", "type": "P", "members": ["john-doe", "jane-smith"]}}
```

## Team Membership

Similarly, team membership is implied but not explicitly imported. All imported users become members of all teams in which they have a post or channel membership.

To limit team access, use extended import syntax:

```json
{"type": "team", "team": {"name": "it-department", "display_name": "IT Department", "type": "I", "members": ["john-doe", "jane-smith", "alice-johnson"]}}
```

## Timestamp Handling

Timestamps in Mattermost are **Unix time in milliseconds** (13-digit numbers):

```
1705318245000  (correct for Mattermost)
1705318245     (wrong - in seconds, not milliseconds)
```

Incorrect timestamps will cause import errors or messages to appear with wrong dates.

## Configuration Considerations

Before importing, configure Mattermost:
1. Set the Site URL in System Console
2. Configure file storage (local disk or S3)
3. Enable/disable email notifications
4. Set default user permissions
5. Configure LDAP/Active Directory if needed

Post-import, manually:
1. Assign system admins
2. Review team and channel permissions
3. Configure integrations and bots
4. Set up email and notification rules
