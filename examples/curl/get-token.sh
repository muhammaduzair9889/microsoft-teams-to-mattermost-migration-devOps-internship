#!/bin/bash
# Example: Get OAuth 2.0 bearer token using curl

TENANT_ID="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
CLIENT_ID="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
CLIENT_SECRET="client_secret_value_here"

echo "Requesting token from Azure AD..."

RESPONSE=$(curl -s -X POST \
  "https://login.microsoftonline.com/${TENANT_ID}/oauth2/v2.0/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=${CLIENT_ID}" \
  -d "client_secret=${CLIENT_SECRET}" \
  -d "scope=https://graph.microsoft.com/.default" \
  -d "grant_type=client_credentials")

echo "Full response:"
echo "$RESPONSE" | jq .

TOKEN=$(echo "$RESPONSE" | jq -r '.access_token')

echo ""
echo "Token (first 50 chars): ${TOKEN:0:50}..."
echo ""
echo "Export token for use in subsequent requests:"
echo "export TOKEN='$TOKEN'"
