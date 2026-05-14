#!/bin/bash
# Example: List channels for a team using curl

MATTERMOST_URL="https://mattermost.example.com"
TEAM_ID="your-team-id"
TOKEN="your-access-token"

curl -s \
  -H "Authorization: Bearer ${TOKEN}" \
  "${MATTERMOST_URL}/api/v4/teams/${TEAM_ID}/channels" | jq .
