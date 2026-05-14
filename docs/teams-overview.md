# Microsoft Teams Data Structures

This document describes the data structures and APIs used to extract information from Microsoft Teams.

## Teams Organizational Model

### Teams (Workspaces)

A Team in Microsoft Teams is a collection of people, conversations, files, and tools within a single organizational unit.

**Team Properties:**
```json
{
  "id": "48b6183d-ff12-458b-ae2b-37bef6628149",
  "displayName": "IT Department",
  "description": "Information Technology team workspace",
  "internalId": "19:abc123def456ghi@thread.tacv2",
  "mailNickname": "itdepartment",
  "resourceProvisioningOptions": ["Team"],
  "createdDateTime": "2023-01-15T10:30:00Z",
  "visibility": "Private",
  "isMembershipLimitedToOwners": false
}
```

Key fields:
- **id**: Unique identifier (UUID)
- **displayName**: Human-readable team name
- **description**: Team purpose and scope
- **visibility**: "Private" or "Public"
- **createdDateTime**: Team creation timestamp

### Channels

Channels organize conversations within a Team by topic, project, or function.

**Channel Properties:**
```json
{
  "id": "19:abc123def456ghi@thread.tacv2",
  "displayName": "General",
  "name": "general",
  "description": "General team discussions",
  "isFavoriteByDefault": true,
  "email": "team+general@company.onmicrosoft.com",
  "webUrl": "https://teams.microsoft.com/l/channel/19:abc123def456ghi@thread.tacv2/General",
  "createdDateTime": "2023-01-15T10:30:00Z",
  "membershipType": "standard"
}
```

Key fields:
- **id**: Unique channel identifier
- **displayName**: Human-readable channel name
- **name**: URL-safe channel identifier (lowercase, no spaces)
- **membershipType**: "standard" or "private"
- **email**: Email address for external integrations

**Channel Types:**
- **Standard channels**: Open to all team members
- **Private channels**: Restricted membership (acts like a closed group within the team)
- **Shared channels**: Shared with teams outside the organization (special handling required)

## Messages

Messages are the fundamental unit of communication in Teams. Each message belongs to a channel and has metadata about the sender, timestamp, and content.

### Message Structure

```json
{
  "id": "1689089968293",
  "etag": "1689089968293",
  "messageType": "message",
  "createdDateTime": "2024-01-10T14:30:00.000Z",
  "lastModifiedDateTime": "2024-01-10T14:30:00.000Z",
  "deletedDateTime": null,
  "subject": null,
  "summary": null,
  "importance": "normal",
  "locale": "en-us",
  "webUrl": "https://teams.microsoft.com/l/message/19:abc123def456ghi@thread.tacv2/1689089968293",
  "from": {
    "application": null,
    "device": null,
    "conversation": null,
    "user": {
      "id": "user-uuid-12345",
      "displayName": "John Doe",
      "userIdentityType": "aadUser",
      "tenantId": "tenant-uuid"
    }
  },
  "body": {
    "contentType": "html",
    "content": "<div><p>This is a message about <strong>migration</strong>.</p></div>"
  },
  "mentions": [
    {
      "id": 0,
      "mentionText": "Jane Smith",
      "mentioned": {
        "user": {
          "id": "user-uuid-67890",
          "displayName": "Jane Smith"
        }
      }
    }
  ],
  "reactions": [
    {
      "reactionType": "like",
      "createdDateTime": "2024-01-10T14:31:00Z",
      "user": {
        "user": {
          "id": "user-uuid-11111",
          "displayName": "Alice Johnson"
        }
      }
    }
  ],
  "replies": [
    {
      "id": "1689089990000",
      "createdDateTime": "2024-01-10T14:32:00Z",
      "from": {
        "user": {
          "id": "user-uuid-67890",
          "displayName": "Jane Smith"
        }
      },
      "body": {
        "contentType": "html",
        "content": "<div><p>Yes, I agree!</p></div>"
      }
    }
  ]
}
```

**Key Message Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| id | string | Unique message identifier |
| messageType | string | "message", "systemEventMessage", "unknownFutureValue" |
| createdDateTime | ISO 8601 | When message was posted |
| from.user.id | string | User who posted the message |
| from.user.displayName | string | Sender's display name |
| body.contentType | string | "html" or "text" |
| body.content | string | Message body, possibly HTML-formatted |
| mentions | array | Users mentioned in message |
| reactions | array | Emoji reactions to message |
| replies | array | Replies within the message thread |

### Threaded Replies

Teams supports threaded conversations. Replies are nested within a root message:

```
Root Message (message ID: 1689089968293)
  ├── Reply 1 (reply ID: 1689089990000)
  ├── Reply 2 (reply ID: 1689090012000)
  └── Reply 3 (reply ID: 1689090034000)
```

When exporting, threaded replies must be handled specially. Options include:
1. Import replies as separate posts with parent references
2. Flatten replies into standalone messages
3. Exclude replies entirely (not recommended)

This project imports replies as separate posts with timestamps preserved.

### Message Content Encoding

Messages with `body.contentType: "html"` contain HTML markup:
```html
<div><p>This is <strong>bold</strong> and <em>italic</em> text.</p></div>
```

Messages with `body.contentType: "text"` are plain text (rare):
```
This is a plain text message.
```

For migration, HTML content is stripped to plain text. Markdown formatting is lost; only the text content is preserved.

## Users

Users in Teams are represented by their Azure Active Directory identity.

### User Properties

```json
{
  "id": "user-uuid-12345",
  "displayName": "John Doe",
  "givenName": "John",
  "surname": "Doe",
  "mail": "john.doe@company.com",
  "userPrincipalName": "john.doe@company.com",
  "mailNickname": "johndoe",
  "mobilePhone": "+1-555-123-4567",
  "jobTitle": "Senior Engineer",
  "department": "Information Technology",
  "officeLocation": "Building A, Room 201",
  "userType": "Member",
  "accountEnabled": true,
  "createdDateTime": "2020-06-15T00:00:00Z",
  "lastPasswordChangeDateTime": "2024-01-01T00:00:00Z"
}
```

**Key User Fields:**

| Field | Purpose |
|-------|---------|
| id | Unique user identifier (UUID) |
| displayName | User's full name |
| mail | User's email address (primary identifier) |
| userPrincipalName | Azure AD principal name (usually matches email) |
| userType | "Member" or "Guest" |
| accountEnabled | Whether account is active |

### Guest Users

Teams supports guest users from external organizations. Guest users have:
```json
{
  "id": "guest-uuid-99999",
  "displayName": "Jane External",
  "mail": "jane.external@partner.com",
  "userType": "Guest"
}
```

Guest users may not have all properties (jobTitle, department, etc.) filled in.

## Files and Attachments

Files shared in Teams are stored in SharePoint. The Graph API provides access to file metadata and download URLs.

### File Reference in Message

When a file is shared in Teams, the message body includes a reference:

```html
<div>
  <p>Here's the budget spreadsheet:</p>
  <attachment id="123">
    <object type="reference">
      <objectID>share:abc123def456</objectID>
    </object>
  </attachment>
</div>
```

The actual file URL is obtained separately via the Graph API `/drives` endpoint.

### File Properties

```json
{
  "id": "file-id-12345",
  "name": "2024_Budget.xlsx",
  "size": 245678,
  "createdDateTime": "2024-01-10T10:30:00Z",
  "lastModifiedDateTime": "2024-01-15T14:30:00Z",
  "webUrl": "https://company.sharepoint.com/sites/team/2024_Budget.xlsx",
  "parentReference": {
    "driveId": "drive-uuid",
    "id": "folder-uuid"
  }
}
```

## Graph API Data Models

### GET /teams/{id}

Returns a single Team object.

### GET /teams/{id}/channels

Returns array of Channel objects for a team.

### GET /teams/{id}/channels/{channelId}/messages

Returns array of Message objects. Supports:
- `$top=50` - Limit results to 50 per page (default)
- `$skip=100` - Skip first 100 results
- `$orderby=createdDateTime` - Sort by timestamp
- `@odata.nextLink` - URL for next page (automatic pagination)

### GET /users

Returns array of User objects. Supports same pagination parameters.

### GET /me/joinedTeams

Returns array of Teams the authenticated user is a member of.

## Data Extraction Considerations

### Rate Limiting

The Graph API enforces rate limits:
- 10,000 requests per minute per application
- Responses include `x-ms-throttle-limit-remaining` header

Exceeded limits return HTTP 429 (Too Many Requests). Implementation should include exponential backoff:

```
Wait 1 second → retry
Wait 2 seconds → retry
Wait 4 seconds → retry
Wait 8 seconds → retry
```

### Pagination

Large datasets are split across pages. Follow `@odata.nextLink` until it's absent (null or missing).

### Deleted Items

Deleted messages, channels, or users may appear in the data with `deletedDateTime` set to a timestamp. These should be filtered out during extraction or transformation.

### External Users

Messages from external (non-organization) users need special handling. Their user objects may have limited information.

## Data Volume Estimates

For planning purposes, typical data volumes:

| Entity | Typical Size | Storage |
|--------|--------------|---------|
| Team record | 1 KB | Negligible |
| Channel record | 2 KB | Negligible |
| User record | 3 KB | Negligible |
| Message record | 2-10 KB | 1,847 messages = 2-10 MB |
| File attachment | 100 KB - 100 MB | Highly variable |

A migration of 3 teams, 12 channels, 24 users, and 1,847 messages produces roughly 10-50 MB of JSON data (excluding files).

## API Response Examples

### Teams List Response

```json
{
  "value": [
    {
      "id": "48b6183d-ff12-458b-ae2b-37bef6628149",
      "displayName": "IT Department",
      "description": "Information Technology team workspace"
    },
    {
      "id": "5f52ae34-7e92-4f7b-84f3-c4f1b8e2d5a1",
      "displayName": "HR Team",
      "description": "Human Resources team workspace"
    }
  ]
}
```

### Channels List Response

```json
{
  "value": [
    {
      "id": "19:abc123def456ghi@thread.tacv2",
      "displayName": "General",
      "name": "general"
    },
    {
      "id": "19:xyz789abc123def@thread.tacv2",
      "displayName": "Announcements",
      "name": "announcements"
    }
  ]
}
```

### Messages List Response

```json
{
  "value": [
    {
      "id": "1689089968293",
      "createdDateTime": "2024-01-10T14:30:00.000Z",
      "from": {
        "user": {
          "displayName": "John Doe"
        }
      },
      "body": {
        "contentType": "html",
        "content": "<div><p>Message content</p></div>"
      }
    }
  ],
  "@odata.nextLink": "https://graph.microsoft.com/v1.0/teams/.../messages?$skip=50"
}
```
