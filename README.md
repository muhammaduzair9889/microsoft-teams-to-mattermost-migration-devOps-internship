# Microsoft Teams to Mattermost Migration

Migration toolkit for moving team workspaces, channels, users, and message history from Microsoft Teams to Mattermost. This project provides scripts, documentation, and guidance for organizations evaluating or executing a Teams-to-Mattermost transition.

## Overview

This repository contains a complete, tested workflow for exporting data from Microsoft Teams via the Microsoft Graph API, transforming it to Mattermost-compatible format, and importing it into a self-hosted Mattermost instance. The project is based on a real migration of 3 teams, 12 channels, 24 users, and 1,847 messages.

**Key capabilities:**
- Automated Teams data extraction using Graph API with pagination support
- Transformation of Teams JSON to Mattermost JSONL bulk import format
- User account creation and channel membership mapping
- Message timestamp and content conversion
- Verification and validation tooling
- Comprehensive documentation and troubleshooting guides

**Not included in automated migration:**
- File attachments (flagged for manual processing)
- Video call recordings and OneDrive content
- Rich formatting such as Teams Adaptive Cards
- User role promotion (admins must be reassigned post-import)

## Architecture

The migration follows a three-phase pipeline:

```
Teams (Graph API) → Extract → Transform → Mattermost (mmctl import)
```

**Phase 1: Extraction**
- OAuth 2.0 authentication to Azure AD
- Paginated requests to /teams, /channels, /messages endpoints
- JSON serialization with error handling and rate limit backoff

**Phase 2: Transformation**
- HTML stripping and plain text normalization
- ISO 8601 → Unix epoch timestamp conversion
- Email → Mattermost username mapping
- JSONL record generation in correct import sequence

**Phase 3: Import**
- ZIP archive preparation with JSONL content
- File upload to Mattermost server via mmctl
- Bulk processing with error reporting
- Post-import validation and verification

See [architecture.md](architecture.md) for detailed data flow diagrams and technical specifications.

## Requirements

**System Requirements:**
- Python 3.8 or later
- Bash shell (for wrapper scripts)
- Access to Microsoft Teams organization with Graph API permissions
- Ubuntu 22.04 LTS or similar Linux server for Mattermost
- PostgreSQL 13+ for Mattermost database
- Network access from export workstation to both Teams and Mattermost APIs

**Microsoft 365 Setup:**
- Azure Active Directory application registration
- Application permissions: `Team.ReadBasic.All`, `Channel.ReadBasic.All`, `ChannelMessage.Read.All`, `User.Read.All`
- Admin consent granted for all permissions
- Tenant ID, Client ID, and Client Secret available

**Mattermost Setup:**
- Mattermost Team Edition 7.0+ installed and running
- PostgreSQL database configured
- mmctl command-line tool installed on server
- Administrator credentials for import operations

## Installation

### 1. Clone and Setup Python Environment

```bash
git clone https://github.com/your-org/teams-to-mattermost-migration.git
cd teams-to-mattermost-migration

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Graph API Access

Create a `.env` file from the sample configuration:

```bash
cp config/sample.env .env
```

Edit `.env` with your Azure AD credentials:
```
TENANT_ID=your-tenant-id
CLIENT_ID=your-client-id
CLIENT_SECRET=your-client-secret
```

### 3. Install Mattermost

Follow the server setup guides:
- [Ubuntu Installation](server-setup/ubuntu-installation.md)
- [PostgreSQL Setup](server-setup/postgresql-setup.md)
- [Mattermost Installation](server-setup/mattermost-installation.md)

## Usage

### Export Teams Data

```bash
# Generate Teams Graph API token
source config/sample.env
./scripts/export/get_token.sh

# Export all teams and channels
python3 scripts/export/export_channels.py --output teams_export/

# Export messages (may take several minutes for large histories)
python3 scripts/export/export_messages.py \
  --teams-file teams_export/channels.json \
  --output teams_export/
```

### Transform to Mattermost Format

```bash
# Run transformation pipeline
python3 scripts/transform/transform.py \
  --input teams_export/ \
  --output mattermost_import/

# Review transformation report
cat mattermost_import/transformation_report.txt
```

### Import into Mattermost

```bash
# Prepare import archive
./scripts/import/prepare_import.sh --input mattermost_import/

# Upload to Mattermost server
./scripts/import/upload_import.sh \
  --server http://mattermost.example.com \
  --admin-token your-token

# Process the import
./scripts/import/process_import.sh \
  --server http://mattermost.example.com \
  --import-file import_data.zip

# Verify results
./scripts/import/verify_import.sh --server http://mattermost.example.com
```

## Example Commands

### Query Teams via Graph API

```bash
# List all teams
curl -X GET https://graph.microsoft.com/v1.0/me/joinedTeams \
  -H "Authorization: Bearer $TOKEN"

# List channels in a team
curl -X GET https://graph.microsoft.com/v1.0/teams/{team-id}/channels \
  -H "Authorization: Bearer $TOKEN"

# Get messages in a channel
curl -X GET https://graph.microsoft.com/v1.0/teams/{team-id}/channels/{channel-id}/messages \
  -H "Authorization: Bearer $TOKEN"
```

### Mattermost mmctl Commands

```bash
# Authenticate mmctl to Mattermost server
./bin/mmctl auth login http://localhost:8065 \
  --name local --username admin --password your-password

# Upload import file
./bin/mmctl import upload import_data.zip

# Start import processing
./bin/mmctl import process import_data.zip

# List all teams
./bin/mmctl team list

# List channels in a team
./bin/mmctl channel list team-name

# Count users
./bin/mmctl user list --per-page 1000
```

See [examples/commands/mmctl-commands.md](examples/commands/mmctl-commands.md) for a complete reference.

## Repository Structure

```
teams-to-mattermost-migration/
├── README.md                          # This file
├── LICENSE                            # MIT License
├── requirements.txt                   # Python dependencies
├── architecture.md                    # Technical architecture
├── migration-workflow.md              # Step-by-step process
├── .gitignore                         # Version control exclusions
│
├── docs/
│   ├── introduction.md                # Background and concepts
│   ├── teams-overview.md              # Teams structure and APIs
│   ├── mattermost-overview.md         # Mattermost architecture
│   ├── graph-api-guide.md             # Graph API authentication
│   ├── migration-challenges.md        # Common issues and solutions
│   ├── troubleshooting.md             # Debugging guide
│   ├── verification-checklist.md      # Post-import validation
│   ├── security-considerations.md     # Data protection and compliance
│   ├── limitations.md                 # Known gaps
│   └── appendix.md                    # Additional resources
│
├── scripts/
│   ├── export/
│   │   ├── get_token.sh               # OAuth token retrieval
│   │   ├── export_channels.py         # Teams and channels export
│   │   ├── export_messages.py         # Message history export
│   │   └── pagination_helper.py       # Pagination utilities
│   │
│   ├── transform/
│   │   ├── transform.py               # JSON to JSONL conversion
│   │   ├── sanitize.py                # Text normalization
│   │   ├── timestamp_converter.py     # ISO 8601 to epoch conversion
│   │   ├── html_cleanup.py            # HTML tag stripping
│   │   └── user_mapper.py             # Email to username mapping
│   │
│   ├── import/
│   │   ├── prepare_import.sh          # Archive preparation
│   │   ├── upload_import.sh           # File upload to server
│   │   ├── process_import.sh          # Trigger import processing
│   │   └── verify_import.sh           # Validation after import
│   │
│   └── utilities/
│       ├── logger.py                  # Logging configuration
│       ├── validators.py              # Data validation functions
│       └── file_helpers.py            # File I/O utilities
│
├── config/
│   ├── sample.env                     # Environment variables template
│   ├── graph_api_config.json          # Graph API settings
│   ├── mattermost_config.json         # Mattermost settings
│   └── logging.conf                   # Python logging configuration
│
├── sample-data/
│   ├── teams_export/
│   │   ├── channels.json              # Sample Teams export
│   │   ├── users.json                 # User accounts
│   │   └── messages.json              # Message samples
│   │
│   ├── transformed/
│   │   └── import_data.jsonl          # Mattermost import format
│   │
│   └── reports/
│       ├── migration_summary.md       # Summary report
│       └── validation_report.md       # Validation results
│
├── server-setup/
│   ├── ubuntu-installation.md         # OS setup guide
│   ├── postgresql-setup.md            # Database configuration
│   ├── mattermost-installation.md     # Server installation
│   ├── mmctl-configuration.md         # CLI tool setup
│   └── nginx-reverse-proxy.md         # Reverse proxy setup
│
├── tests/
│   ├── test_transform.py              # Transformation unit tests
│   ├── test_sanitization.py           # Text cleaning tests
│   ├── test_timestamp_conversion.py   # Time conversion tests
│   └── test_jsonl_validation.py       # JSONL format validation
│
└── examples/
    ├── curl/
    │   ├── get-token.sh               # Token request curl
    │   └── get-channels.sh            # Channel listing curl
    │
    ├── json/
    │   ├── teams-message-example.json # Teams message format
    │   └── mattermost-post-example.json # Mattermost post format
    │
    └── commands/
        ├── mmctl-commands.md          # mmctl command reference
        └── troubleshooting-commands.md # Diagnostic commands
```

## Validation Process

After importing data into Mattermost, verify the migration using the checklist in [verification-checklist.md](docs/verification-checklist.md):

- [ ] All teams are present in the System Console
- [ ] All channels exist with correct names and descriptions
- [ ] User accounts created with correct email addresses
- [ ] Channel memberships match the original Teams
- [ ] Messages appear in correct chronological order
- [ ] Message timestamps match the original data
- [ ] Sender attribution is accurate for all messages
- [ ] No truncated or corrupted message content

Run the automated verification script:

```bash
python3 scripts/import/verify_import.sh --server http://mattermost.example.com
```

This will generate a detailed report comparing expected vs. actual imported data.

## Known Limitations

- **File Attachments**: SharePoint files referenced in messages are not automatically downloaded or re-uploaded. A manifest of 142 file references is generated during transformation for manual follow-up.

- **Video Content**: Teams call recordings stored in OneDrive cannot be migrated. These should be archived separately before sunsetting Teams.

- **Rich Formatting**: Teams-specific formatting such as Adaptive Cards and GIF reactions are rendered as plain text references.

- **Call Logs**: Voice and video call history is not included in the export.

- **Wiki Tabs**: Wiki pages attached to channels are not included in the export.

- **User Roles**: Team owners and channel moderators are not automatically promoted to admin roles in Mattermost. These must be assigned manually post-import.

For a complete list of limitations and possible workarounds, see [docs/limitations.md](docs/limitations.md).

## Performance Notes

Migration performance depends on the volume of data:

- **Small migration** (< 100 channels): 15-30 minutes end-to-end
- **Medium migration** (100-500 channels): 1-3 hours
- **Large migration** (> 500 channels): 4-8 hours or more

Extraction is the longest phase due to Graph API rate limiting. To speed up large migrations, you can:

1. Parallelize extraction across multiple machines (each handling different teams)
2. Increase the timeout and batch sizes in the extraction script
3. Run the import on a dedicated Mattermost instance with adequate CPU and RAM (8+ cores, 32GB RAM recommended)

## Security Considerations

- Store Graph API credentials in `.env` files secured with appropriate file permissions (`chmod 600 .env`)
- Use application permissions, not delegated permissions, for unattended extraction
- Sanitize all exported data before sharing with third parties
- Ensure PostgreSQL backups are taken before running imports
- Consider encrypting the JSONL file during transit if transferring over untrusted networks
- Review user accounts and permissions post-import before granting general access

See [docs/security-considerations.md](docs/security-considerations.md) for detailed recommendations.

## Troubleshooting

Common issues and solutions are documented in [docs/troubleshooting.md](docs/troubleshooting.md). Some frequent problems:

- **401 Unauthorized**: Token has expired or permissions were not granted. Regenerate the token.
- **429 Rate Limited**: Graph API rate limit exceeded. Increase sleep time between requests.
- **Timestamp Errors**: Ensure timestamps are converted to milliseconds, not seconds.
- **Channel Name Conflicts**: Mattermost channel names must be unique within a team.
- **User Email Duplicates**: Each user must have a unique email address.

## Contribution

This project is provided as-is for educational and operational purposes. For bug reports or improvements, please open an issue or submit a pull request.

## License

MIT License. See [LICENSE](LICENSE) for details.

## References

- [Microsoft Graph API Documentation](https://docs.microsoft.com/en-us/graph/api/overview)
- [Mattermost Bulk Import](https://docs.mattermost.com/manage/import-data.html)
- [mmctl CLI Reference](https://docs.mattermost.com/manage/command-line-tools.html)
- [Mattermost Installation Guide](https://docs.mattermost.com/install/install-ubuntu.html)

## Contact

For questions about this repository, consult the documentation in the `docs/` directory or refer to the official project resources above.
