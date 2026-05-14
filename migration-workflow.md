# Migration Workflow

This document provides a step-by-step walkthrough of the complete migration process, from initial setup through final verification.

## Prerequisites

Before starting, ensure you have:

1. **Azure AD Application Registration**
   - Tenant ID, Client ID, Client Secret
   - Granted permissions: Team.ReadBasic.All, Channel.ReadBasic.All, ChannelMessage.Read.All, User.Read.All
   - Admin consent confirmed

2. **Python Environment**
   - Python 3.8+
   - Virtual environment created
   - Dependencies installed (`pip install -r requirements.txt`)

3. **Mattermost Server**
   - Installed and running on Ubuntu 22.04
   - PostgreSQL database configured
   - Accessible via HTTP(S)

4. **mmctl Tool**
   - Installed on Mattermost server
   - Administrator credentials available

## Step 1: Configure Environment

Create a `.env` file with your Azure AD credentials:

```bash
cp config/sample.env .env
```

Edit `.env`:

```
TENANT_ID=12345678-1234-1234-1234-123456789012
CLIENT_ID=87654321-4321-4321-4321-210987654321
CLIENT_SECRET=your-client-secret-here
GRAPH_API_TIMEOUT=30
GRAPH_API_RETRY_ATTEMPTS=3
```

Secure the file:

```bash
chmod 600 .env
```

## Step 2: Extract Teams Data

### 2.1 Obtain an Access Token

```bash
source .env
./scripts/export/get_token.sh
```

This will output your access token. Store it in a variable:

```bash
TOKEN=$(./scripts/export/get_token.sh | grep -oP '(?<="access_token":")[^"]+')
```

Tokens expire after 1 hour. If extraction takes longer, regenerate the token.

### 2.2 Export Teams and Channels

```bash
mkdir -p teams_export

python3 scripts/export/export_channels.py \
  --output teams_export/ \
  --verbose
```

This creates `teams_export/channels.json` containing all teams and channels. Check the output:

```bash
cat teams_export/channels.json | python3 -m json.tool | head -50
```

Expected output structure:

```json
{
  "teams": [
    {
      "id": "...",
      "displayName": "IT Department",
      "description": "IT team communications",
      "channels": [
        {
          "id": "...",
          "name": "general",
          "displayName": "General",
          "description": "General discussions",
          "messages": []
        }
      ]
    }
  ],
  "users": [...]
}
```

### 2.3 Export Messages

This step can take several minutes depending on message volume:

```bash
python3 scripts/export/export_messages.py \
  --teams-file teams_export/channels.json \
  --output teams_export/ \
  --verbose
```

The script fetches messages for each channel. Progress is displayed:

```
[INFO] Processing team: IT Department (1 of 3)
[INFO] Processing channel: general (1 of 4)
[INFO] Fetched 847 messages from #general
[INFO] Processing channel: announcements (2 of 4)
[INFO] Fetched 156 messages from #announcements
...
[INFO] Total messages extracted: 1847
```

Check the result:

```bash
wc -l teams_export/channels.json
cat teams_export/channels.json | python3 -c "import sys, json; data = json.load(sys.stdin); print(f'Teams: {len(data[\"teams\"])}, Channels: {sum(len(t[\"channels\"]) for t in data[\"teams\"])}, Messages: {sum(sum(len(c[\"messages\"]) for c in t[\"channels\"]) for t in data[\"teams\"])}')"
```

## Step 3: Transform to Mattermost Format

### 3.1 Run Transformation Script

```bash
mkdir -p mattermost_import

python3 scripts/transform/transform.py \
  --input teams_export/ \
  --output mattermost_import/ \
  --verbose
```

Expected output:

```
[INFO] Starting transformation pipeline
[INFO] Reading teams export from: teams_export/
[INFO] Processing team: IT Department
[INFO] Processing channel: general (1847 messages)
[INFO] Processing channel: announcements (156 messages)
[INFO] Processing team: HR Team
[INFO] Processing team: Finance
[INFO] Transformation complete
[INFO] Written 2,456 records to mattermost_import/import_data.jsonl
[SUCCESS] Transformation completed without errors
```

### 3.2 Review Transformation Report

The script generates a report listing any data that could not be converted:

```bash
cat mattermost_import/transformation_report.txt
```

Example report:

```
TRANSFORMATION REPORT
=====================
Total teams processed: 3
Total channels processed: 12
Total messages processed: 1847
Total users processed: 24

WARNINGS:
- Message ID msg-456: HTML content could not be fully parsed (message preserved as-is)
- User email@example.com: No valid email address (assigned placeholder)

FILE ATTACHMENTS:
- Channel: general, Message ID: msg-123, Filename: budget_2024.pdf
- Channel: announcements, Message ID: msg-456, Filename: org_chart.xlsx
- ... (142 total file references)

ERRORS: 0
WARNINGS: 3
```

### 3.3 Inspect the Import File

View the first few records:

```bash
head -20 mattermost_import/import_data.jsonl
```

Validate JSONL format (each line must be valid JSON):

```bash
python3 -c "
import sys
with open('mattermost_import/import_data.jsonl') as f:
    for i, line in enumerate(f, 1):
        try:
            __import__('json').loads(line)
        except:
            print(f'Line {i}: Invalid JSON')
            sys.exit(1)
print('JSONL validation passed')
"
```

## Step 4: Prepare for Import

### 4.1 Create ZIP Archive

```bash
./scripts/import/prepare_import.sh \
  --input mattermost_import/ \
  --output import_data.zip
```

Verify the ZIP contents:

```bash
unzip -l import_data.zip
```

Expected contents:

```
Archive:  import_data.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
   847623  2024-01-15 14:30   import_data.jsonl
---------                     -------
   847623                     1 file
```

### 4.2 Transfer to Mattermost Server

If Mattermost is on a remote server:

```bash
scp import_data.zip ubuntu@mattermost-server:/tmp/
```

Or if local:

```bash
cp import_data.zip /opt/mattermost/
cd /opt/mattermost
```

## Step 5: Import into Mattermost

### 5.1 Authenticate mmctl

On the Mattermost server:

```bash
cd /opt/mattermost

./bin/mmctl auth login http://localhost:8065 \
  --name local \
  --username admin \
  --password "your-admin-password"
```

Verify connection:

```bash
./bin/mmctl system status
```

### 5.2 Upload Import File

```bash
./bin/mmctl import upload import_data.zip
```

Output:

```
Import data successfully uploaded.
File name: import_data.zip
Size: 847 KB
Timestamp: 2024-01-15 14:31 UTC
```

### 5.3 List Available Imports

```bash
./bin/mmctl import list available
```

Output:

```
Name             Size        Uploaded
import_data.zip  847 KB      2024-01-15 14:31
```

### 5.4 Process the Import

```bash
./bin/mmctl import process import_data.zip
```

This step performs the actual import. Progress is displayed as a percentage. The process typically takes 5-15 minutes depending on data volume:

```
Uploading import file...
Processing import file (100%)
Import job completed successfully
- Teams created: 3
- Channels created: 12
- Users created: 24
- Posts created: 1847
- Errors: 0
```

### 5.5 Check Import Status

To view job details:

```bash
./bin/mmctl import job list
```

To get details of a specific job:

```bash
./bin/mmctl import job show {JOB_ID}
```

## Step 6: Verify Import Results

### 6.1 Check Teams

```bash
./bin/mmctl team list
```

Expected output:

```
ID                                    Name              Display Name
xyzabc123def456ghi789jkl012mno345pqr  it-department     IT Department
abc789def012ghi345jkl678mno901pqr123  hr-team           HR Team
pqr456mno789jkl012def345ghi678abc901  finance           Finance
```

### 6.2 Check Channels in a Team

```bash
./bin/mmctl channel list it-department
```

Expected output:

```
Name              Display Name          Type
general           General               open
announcements     Announcements         open
random            Random                open
dev-discussion    Dev Discussion        open
```

### 6.3 Check User Count

```bash
./bin/mmctl user list --per-page 1000 | wc -l
```

Expected output shows number of users (24 in this example).

### 6.4 Web Interface Verification

Log into Mattermost web interface: `http://mattermost-server:8065`

1. **Check sidebar:** Verify all teams and channels are visible
2. **Open a channel:** Verify messages appear in correct order
3. **Check timestamps:** Verify message timestamps are accurate
4. **Check sender names:** Verify username attribution is correct
5. **Search for content:** Verify messages are searchable

### 6.5 Automated Verification

Run the verification script:

```bash
./scripts/import/verify_import.sh \
  --server http://localhost:8065 \
  --output verification_report.txt
```

This generates a detailed report:

```bash
cat verification_report.txt
```

Expected report:

```
VERIFICATION REPORT
===================

TEAMS VERIFICATION:
✓ IT Department (id: xyzabc..., 4 channels, 21 members)
✓ HR Team (id: abc789..., 3 channels, 8 members)
✓ Finance (id: pqr456..., 2 channels, 6 members)

CHANNELS VERIFICATION:
✓ general: 847 messages, first message: 2024-01-10T08:00:00Z
✓ announcements: 156 messages, first message: 2024-01-12T09:30:00Z
...

USERS VERIFICATION:
✓ john-doe (john.doe@company.com)
✓ sarah-khan (sarah.khan@company.com)
...

MESSAGE VERIFICATION:
✓ Total imported: 1,847
✓ Total verified: 1,847
✓ No orphaned posts
✓ All timestamps in correct order

WARNINGS:
⚠ 3 users missing valid email addresses (assigned placeholders)
⚠ 142 file attachments referenced in messages (pending upload)

OVERALL RESULT: PASSED (with minor warnings)
```

## Step 7: Post-Import Tasks

### 7.1 Reassign Administrator Roles

The import does not automatically grant admin roles. Promote admins manually:

```bash
./bin/mmctl user promote admin-username
```

### 7.2 Review Channel Memberships

```bash
./bin/mmctl channel members it-department/general
```

Verify that the correct users are members of each channel.

### 7.3 Disable Email Notifications (Optional)

During the initial import, users may receive many notification emails. To suppress them temporarily:

1. Go to System Console > Site Configuration > Notifications
2. Disable email notifications temporarily
3. Re-enable after users have logged in once

### 7.4 Handle File Attachments

A manifest of missing file attachments was generated during transformation. File migration is a separate process:

1. Download each file from Teams/SharePoint
2. Upload to Mattermost using the API or web interface
3. Update message references if needed

Consult [docs/troubleshooting.md](docs/troubleshooting.md) for file migration strategies.

### 7.5 Update User Email Addresses

If some users were assigned placeholder emails, update them:

```bash
./bin/mmctl user update-email username newemail@company.com
```

## Rollback Procedure

If the import fails or produces unacceptable results:

1. **Backup the database** (if not already done):
   ```bash
   sudo -u postgres pg_dump -d mattermost > mattermost_backup.sql
   ```

2. **Restore from pre-import backup**:
   ```bash
   sudo systemctl stop mattermost
   sudo -u postgres psql -d mattermost < mattermost_backup.sql
   sudo systemctl start mattermost
   ```

3. **Re-run the import** after fixing the data source.

## Troubleshooting

For common issues, refer to [docs/troubleshooting.md](docs/troubleshooting.md).

## Performance Notes

- **Extraction:** 30-60 minutes for 1,847 messages (limited by Graph API rate limiting)
- **Transformation:** < 1 minute for 1,847 messages
- **Import:** 5-15 minutes depending on Mattermost server resources

For larger migrations, parallelize extraction across multiple machines or increase server resources.
