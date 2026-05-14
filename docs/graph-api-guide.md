# Microsoft Graph API Guide

This document provides a technical guide to authentication and API usage for extracting Teams data.

## Azure Active Directory Setup

### Application Registration

Before using the Graph API, register an application in Azure AD:

1. Navigate to Azure Portal (https://portal.azure.com)
2. Go to Azure Active Directory > App registrations > New registration
3. Enter an app name: "Teams Migration Tool"
4. Select "Accounts in this organizational directory only"
5. Click Register

You'll receive:
- Application (client) ID
- Directory (tenant) ID
- Object ID

### API Permissions

Grant application permissions (not delegated permissions) for unattended script execution:

1. In the app registration, go to API permissions
2. Click "Add a permission"
3. Select "Microsoft Graph"
4. Select "Application permissions"
5. Add these permissions:
   - `Team.ReadBasic.All` - Read team information
   - `Channel.ReadBasic.All` - Read channel information
   - `ChannelMessage.Read.All` - Read messages in channels
   - `User.Read.All` - Read user information

6. Click "Grant admin consent" to grant these permissions organization-wide

### Client Secret

Create a client secret for server-to-server authentication:

1. Go to Certificates & secrets
2. Click "New client secret"
3. Set expiration (1 or 2 years recommended)
4. Note the value immediately (cannot be viewed again)

Store securely in `.env`:
```
CLIENT_SECRET=your-secret-value-here
```

## OAuth 2.0 Client Credentials Flow

The client credentials flow is used for unattended scripts:

### Step 1: Request Access Token

```bash
curl -X POST \
  https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id={CLIENT_ID}" \
  -d "client_secret={CLIENT_SECRET}" \
  -d "scope=https://graph.microsoft.com/.default" \
  -d "grant_type=client_credentials"
```

**Parameters:**
- `TENANT_ID`: Directory ID from app registration
- `CLIENT_ID`: Application ID
- `CLIENT_SECRET`: Client secret value

### Step 2: Token Response

Successful response (HTTP 200):

```json
{
  "token_type": "Bearer",
  "expires_in": 3599,
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIsIng1dCI6..."
}
```

**Fields:**
- `access_token`: Bearer token for API calls
- `expires_in`: Seconds until token expires (typically 3600 = 1 hour)
- `token_type`: Always "Bearer"

### Token Usage

Include the token in all API requests:

```bash
curl -X GET \
  https://graph.microsoft.com/v1.0/teams \
  -H "Authorization: Bearer {ACCESS_TOKEN}"
```

### Token Expiration

Tokens expire after the `expires_in` duration. Before expiration:
1. Request a new token
2. Update the token in memory
3. Continue making requests

For long-running scripts (> 1 hour), implement token refresh:

```python
import requests
import time

class GraphAPIClient:
    def __init__(self, tenant_id, client_id, client_secret):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.token = None
        self.token_expires_at = 0
        
    def get_token(self):
        """Fetch a new access token"""
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }
        resp = requests.post(url, data=data)
        resp.raise_for_status()
        result = resp.json()
        self.token = result["access_token"]
        self.token_expires_at = time.time() + result["expires_in"] - 60  # Refresh 60s before expiry
        return self.token
    
    def ensure_token(self):
        """Get token, refreshing if expired"""
        if time.time() >= self.token_expires_at:
            self.get_token()
        return self.token
    
    def request(self, method, endpoint, **kwargs):
        """Make authenticated request"""
        headers = kwargs.get("headers", {})
        headers["Authorization"] = f"Bearer {self.ensure_token()}"
        kwargs["headers"] = headers
        url = f"https://graph.microsoft.com/v1.0{endpoint}"
        return requests.request(method, url, **kwargs)
```

## API Endpoints

### List Teams

**Endpoint:** `GET /me/joinedTeams`

Lists all teams the authenticated service principal has access to. Note: For the client credentials flow, this typically returns all teams in the organization.

**Example:**

```bash
curl -X GET \
  "https://graph.microsoft.com/v1.0/me/joinedTeams" \
  -H "Authorization: Bearer {TOKEN}"
```

**Response:**

```json
{
  "value": [
    {
      "id": "48b6183d-ff12-458b-ae2b-37bef6628149",
      "displayName": "IT Department",
      "description": "Information Technology team",
      "createdDateTime": "2023-01-15T10:30:00Z"
    }
  ]
}
```

### List Channels in Team

**Endpoint:** `GET /teams/{team-id}/channels`

Lists all channels in a team.

**Parameters:**
- `team-id`: Team ID from previous call

**Example:**

```bash
curl -X GET \
  "https://graph.microsoft.com/v1.0/teams/48b6183d-ff12-458b-ae2b-37bef6628149/channels" \
  -H "Authorization: Bearer {TOKEN}"
```

**Response:**

```json
{
  "value": [
    {
      "id": "19:abc123def456ghi@thread.tacv2",
      "displayName": "General",
      "name": "general",
      "description": "General discussions",
      "membershipType": "standard"
    }
  ]
}
```

### List Messages in Channel

**Endpoint:** `GET /teams/{team-id}/channels/{channel-id}/messages`

Lists messages in a channel with pagination.

**Query Parameters:**
- `$top`: Number of messages per page (max 50, default 50)
- `$skip`: Number of messages to skip for pagination
- `$orderby`: Sort order (e.g., "createdDateTime desc")

**Example:**

```bash
curl -X GET \
  "https://graph.microsoft.com/v1.0/teams/48b6183d-ff12-458b-ae2b-37bef6628149/channels/19:abc123def456ghi@thread.tacv2/messages?$top=50" \
  -H "Authorization: Bearer {TOKEN}"
```

**Response:**

```json
{
  "value": [
    {
      "id": "1689089968293",
      "createdDateTime": "2024-01-10T14:30:00.000Z",
      "from": {
        "user": {
          "id": "user-uuid",
          "displayName": "John Doe"
        }
      },
      "body": {
        "contentType": "html",
        "content": "<div>Message content</div>"
      }
    }
  ],
  "@odata.nextLink": "https://graph.microsoft.com/v1.0/teams/.../messages?$skip=50"
}
```

### List Users

**Endpoint:** `GET /users`

Lists all users in the organization.

**Query Parameters:**
- `$top`: Number of users per page
- `$filter`: Filter criteria (e.g., `userType eq 'Member'`)

**Example:**

```bash
curl -X GET \
  "https://graph.microsoft.com/v1.0/users?$top=50" \
  -H "Authorization: Bearer {TOKEN}"
```

**Response:**

```json
{
  "value": [
    {
      "id": "user-uuid-12345",
      "displayName": "John Doe",
      "mail": "john.doe@company.com",
      "userPrincipalName": "john.doe@company.com"
    }
  ]
}
```

## Pagination

The Graph API returns large result sets across multiple pages.

### Following NextLink

Each page response includes `@odata.nextLink` if more results exist:

```json
{
  "value": [...],
  "@odata.nextLink": "https://graph.microsoft.com/v1.0/teams/.../channels?$skip=50"
}
```

Follow this URL to get the next page. Continue until `@odata.nextLink` is absent.

### Python Pagination Example

```python
def paginate(self, endpoint, params=None):
    """Iterate through all pages of results"""
    url = f"https://graph.microsoft.com/v1.0{endpoint}"
    while url:
        resp = self.request("GET", url, params=params)
        data = resp.json()
        for item in data.get("value", []):
            yield item
        # Get next page URL
        url = data.get("@odata.nextLink")
        params = None  # Only use params on first request
```

## Rate Limiting

The Graph API enforces rate limits to prevent abuse.

### Rate Limit Headers

Each response includes rate limit information:

```
X-Rate-Limit-Limit: 10000
X-Rate-Limit-Remaining: 9999
X-Rate-Limit-Reset: 2024-01-10T15:30:00Z
```

- `Remaining`: How many requests are left
- `Reset`: When the limit resets

### Handling 429 Responses

If rate limited, the API returns HTTP 429:

```
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
Retry-After: 30

{
  "error": {
    "code": "ThrottlingNotice",
    "message": "Service busy; retry after 30 seconds"
  }
}
```

**Handling strategy:**

```python
import time
import random

def request_with_retry(self, method, endpoint, **kwargs):
    """Make request with exponential backoff on rate limit"""
    for attempt in range(5):
        resp = requests.request(method, url, **kwargs)
        if resp.status_code != 429:
            return resp
        
        # Extract retry delay
        retry_after = int(resp.headers.get("Retry-After", 60))
        # Add jitter to prevent thundering herd
        wait_time = retry_after + random.randint(1, 10)
        
        print(f"Rate limited. Waiting {wait_time} seconds...")
        time.sleep(wait_time)
    
    raise Exception("Max retries exceeded")
```

## Common Errors

### 401 Unauthorized

**Cause:** Invalid or expired token, insufficient permissions

**Solution:**
1. Regenerate token
2. Verify client credentials in `.env`
3. Confirm admin consent was granted for permissions

### 403 Forbidden

**Cause:** Authenticated but not authorized for the resource

**Solution:**
1. Verify permissions are granted in Azure AD
2. Check that app has access to the specific team/channel
3. Ensure admin consent was granted

### 404 Not Found

**Cause:** Team, channel, or message doesn't exist

**Solution:**
1. Verify team/channel IDs are correct
2. Confirm the resource exists in Teams
3. Check for deleted items (may still appear but cause 404)

### 429 Too Many Requests

**Cause:** Rate limit exceeded

**Solution:**
1. Implement exponential backoff (see above)
2. Add delays between requests
3. Parallelize across multiple instances with lower request rates

## Security Best Practices

1. **Store credentials securely:**
   - Use `.env` files with `chmod 600`
   - Use environment variables in production
   - Never hardcode credentials in scripts

2. **Use application permissions only:**
   - Client credentials flow for unattended scripts
   - Delegated permissions for interactive apps

3. **Minimize permission scope:**
   - Only request permissions needed for the task
   - Review permissions periodically

4. **Monitor token usage:**
   - Log token requests
   - Alert on suspicious patterns
   - Rotate client secrets periodically

5. **Secure the exported data:**
   - Treat JSON export files as confidential
   - Encrypt during transit
   - Delete after processing
