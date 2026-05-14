# mmctl Configuration Guide

The `mmctl` utility is the command-line interface for managing Mattermost.

## Installation

### Linux/macOS

```bash
# Download latest mmctl
wget https://releases.mattermost.com/mmctl/v7.10.0-linux-amd64
chmod +x mmctl

# Move to PATH
sudo mv mmctl /usr/local/bin/

# Verify installation
mmctl version
```

### With Mattermost Server

mmctl is included in Mattermost Server installation:

```bash
# Navigate to Mattermost bin directory
cd /opt/mattermost/bin

# Make mmctl executable
chmod +x mmctl

# Create symbolic link
sudo ln -s /opt/mattermost/bin/mmctl /usr/local/bin/mmctl
```

## Authentication

### Login to Server

```bash
# Interactive login
mmctl auth login https://mattermost.example.com

# This will prompt for:
# - URL: https://mattermost.example.com
# - Username: admin@example.com
# - Password: (will not echo)
# - Login name: mylogin (for local reference)
```

### Save Credentials

Credentials are saved in:
- Linux: `~/.config/mmctl/config`
- macOS: `~/.mmctl/config`

The config file contains authentication tokens for convenience.

## Configuration File Example

`~/.config/mmctl/config`:

```yaml
CurrentLogin: production
Logins:
  production:
    Active: true
    AuthToken: somerandomtoken123456789
    User: admin@example.com
    InstanceUrl: https://mattermost.example.com
  staging:
    Active: false
    AuthToken: stagingtoken987654321
    User: admin@staging.example.com
    InstanceUrl: https://mattermost-staging.example.com
```

## Switch Between Servers

```bash
# Add new login
mmctl auth login https://staging.mattermost.example.com --name staging

# List available logins
mmctl auth list

# Switch active login
mmctl auth switch staging

# Verify which server you're logged into
mmctl status
```

## Common Tasks

### List Resources

```bash
# List teams
mmctl team list

# List channels in team
mmctl channel list myteam

# List users
mmctl user list --all

# Count users
mmctl user list --all | wc -l
```

### Create Resources

```bash
# Create team
mmctl team create --name newteam --display-name "New Team"

# Create channel
mmctl channel create --name newchannel myteam

# Create user
mmctl user create --username newuser newuser@example.com
```

### Manage Users

```bash
# Reset user password
mmctl user reset-password john.doe@example.com --password NewPassword123

# Make user system admin
mmctl user make-admin john.doe@example.com

# Remove system admin
mmctl user remove-admin john.doe@example.com

# Delete user
mmctl user delete john.doe@example.com
```

## Batch Operations

```bash
# Get all teams in JSON
mmctl team list --all --json > teams.json

# Parse teams
jq '.[] | {name, display_name}' teams.json

# Get all channels
mmctl channel list --all-teams --json > channels.json

# Count teams and channels
echo "Teams: $(mmctl team list --all --json | jq length)"
echo "Channels: $(mmctl channel list --all-teams --json | jq length)"
```

## Troubleshooting mmctl

```bash
# Test connection
mmctl auth login https://mattermost.example.com

# Check logs if connection fails
sudo tail -f /var/log/syslog | grep mattermost

# Verify server is running
curl https://mattermost.example.com/api/v4/system/ping

# Logout and re-login
mmctl auth logout
mmctl auth login https://mattermost.example.com
```

## Environment Variables

```bash
# Set server URL
export MATTERMOST_URL=https://mattermost.example.com

# Set auth token
export MATTERMOST_AUTH_TOKEN=somerandomtoken

# Set username
export MATTERMOST_USER=admin@example.com

# Set password (not recommended - use auth login instead)
export MATTERMOST_PASSWORD=password
```

## API Integration

mmctl communicates with Mattermost API v4:

```bash
# Manual API calls with auth token
TOKEN=$(cat ~/.config/mmctl/config | grep AuthToken | head -1 | cut -d' ' -f2)

curl -H "Authorization: Bearer $TOKEN" \
  https://mattermost.example.com/api/v4/teams

# List teams
curl -H "Authorization: Bearer $TOKEN" \
  https://mattermost.example.com/api/v4/teams | jq .
```
