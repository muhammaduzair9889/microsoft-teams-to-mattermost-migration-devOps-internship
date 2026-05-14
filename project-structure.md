# Project Structure

## Directory Organization

The repository is organized to separate concerns and maintain clarity for different user roles (developers, DevOps engineers, system administrators).

### Root Level Files

| File | Purpose |
|------|---------|
| `README.md` | Main project overview and quick start guide |
| `LICENSE` | MIT license for open-source usage |
| `requirements.txt` | Python package dependencies |
| `architecture.md` | Technical architecture and data flow |
| `migration-workflow.md` | Step-by-step migration process with commands |
| `.gitignore` | Version control exclusions |

### `/docs` - Documentation

Complete reference documentation for all aspects of the project.

| File | Audience | Content |
|------|----------|---------|
| `introduction.md` | Everyone | Background on Teams, Mattermost, and migration rationale |
| `teams-overview.md` | Architects | Teams platform structure and data model |
| `mattermost-overview.md` | Architects | Mattermost architecture and import capabilities |
| `graph-api-guide.md` | Developers | Azure AD setup and Graph API authentication |
| `migration-challenges.md` | Project Leads | Common issues and design decisions |
| `troubleshooting.md` | Operators | Debugging and error resolution |
| `verification-checklist.md` | QA/Ops | Post-import validation checklist |
| `security-considerations.md` | Security/Compliance | Data protection and credential management |
| `limitations.md` | Planners | Known gaps and workarounds |
| `appendix.md` | Reference | Additional resources and references |

### `/scripts` - Executable Code

Organized by migration phase for clarity.

#### `/scripts/export` - Teams Data Extraction

| Script | Purpose |
|--------|---------|
| `get_token.sh` | Obtain OAuth 2.0 bearer token from Azure AD |
| `export_channels.py` | Extract teams and channels from Graph API |
| `export_messages.py` | Extract message history from Graph API |
| `pagination_helper.py` | Shared utility for handling API pagination |

#### `/scripts/transform` - Data Transformation

| Script | Purpose |
|--------|---------|
| `transform.py` | Main transformation orchestrator (Teams JSON → Mattermost JSONL) |
| `sanitize.py` | Text normalization and HTML stripping |
| `timestamp_converter.py` | ISO 8601 to Unix epoch conversion |
| `html_cleanup.py` | HTML tag removal and entity decoding |
| `user_mapper.py` | Email to username mapping |

#### `/scripts/import` - Mattermost Import

| Script | Purpose |
|--------|---------|
| `prepare_import.sh` | Create ZIP archive from JSONL file |
| `upload_import.sh` | Upload archive to Mattermost server via mmctl |
| `process_import.sh` | Trigger import processing on Mattermost |
| `verify_import.sh` | Validate import results |

#### `/scripts/utilities` - Shared Libraries

| Script | Purpose |
|--------|---------|
| `logger.py` | Centralized logging configuration |
| `validators.py` | Data validation functions for JSON/JSONL |
| `file_helpers.py` | File I/O utility functions |

### `/config` - Configuration Files

| File | Purpose |
|------|---------|
| `sample.env` | Environment variables template for credentials |
| `graph_api_config.json` | Graph API endpoints and parameters |
| `mattermost_config.json` | Mattermost server settings |
| `logging.conf` | Python logging configuration |

### `/sample-data` - Example Data

Demonstrates expected data formats and structures at each stage.

#### `/sample-data/teams_export`

Raw Teams export in hierarchical JSON format:

| File | Content |
|------|---------|
| `channels.json` | Sample extracted teams, channels, and messages |
| `users.json` | Sample user accounts from Teams |
| `messages.json` | Sample message records with metadata |

#### `/sample-data/transformed`

Data after transformation to Mattermost format:

| File | Content |
|------|---------|
| `import_data.jsonl` | Sample JSONL output ready for import (one record per line) |

#### `/sample-data/reports`

Documentation of migration results:

| File | Content |
|------|---------|
| `migration_summary.md` | Summary statistics and overview |
| `validation_report.md` | Detailed validation results post-import |

### `/server-setup` - Server Configuration Guides

Step-by-step setup instructions for the Mattermost infrastructure.

| File | Topic |
|------|-------|
| `ubuntu-installation.md` | Ubuntu 22.04 initial setup and OS hardening |
| `postgresql-setup.md` | PostgreSQL database initialization |
| `mattermost-installation.md` | Mattermost server installation from packages |
| `mmctl-configuration.md` | mmctl CLI tool setup and authentication |
| `nginx-reverse-proxy.md` | Nginx reverse proxy and SSL configuration |

### `/tests` - Automated Testing

Unit and integration tests for transformation and validation logic.

| Test | Validates |
|------|-----------|
| `test_transform.py` | Transformation script core logic |
| `test_sanitization.py` | HTML stripping and text normalization |
| `test_timestamp_conversion.py` | ISO 8601 to Unix epoch conversion |
| `test_jsonl_validation.py` | JSONL format compliance |

Run tests:
```bash
pytest tests/ -v
```

### `/examples` - Code Samples

Example commands and payloads for reference and learning.

#### `/examples/curl`

Raw HTTP examples using curl:

| File | Content |
|------|---------|
| `get-token.sh` | Sample curl command to obtain OAuth token |
| `get-channels.sh` | Sample curl command to list channels via Graph API |

#### `/examples/json`

Sample JSON payloads showing expected formats:

| File | Content |
|------|---------|
| `teams-message-example.json` | Typical Teams message from Graph API |
| `mattermost-post-example.json` | Corresponding Mattermost post format |

#### `/examples/commands`

Command references and walkthroughs:

| File | Content |
|------|---------|
| `mmctl-commands.md` | Complete mmctl command reference |
| `troubleshooting-commands.md` | Diagnostic and debugging commands |

## Data Flow Through Directories

A typical migration workflow uses files in this sequence:

```
1. User runs extraction scripts in /scripts/export
   ↓
   Output: teams_export/channels.json (custom directory)
           /sample-data/teams_export/ (for reference)
   
2. User runs transformation scripts in /scripts/transform
   ↓
   Input: teams_export/channels.json
   Output: mattermost_import/import_data.jsonl (custom directory)
           /sample-data/transformed/import_data.jsonl (for reference)
   
3. User runs import scripts in /scripts/import
   ↓
   Input: mattermost_import/import_data.jsonl
   Output: import_data.zip
   
4. User uploads and processes import on Mattermost server
   ↓
   mmctl processes import_data.zip
   
5. Verification reports generated in /sample-data/reports
```

## Important Notes

**Working Directories:**
The scripts create working directories outside the repository structure (teams_export/, mattermost_import/). These are listed in `.gitignore` to prevent accidental commit of credentials or large data files.

**Configuration:**
Sensitive credentials are stored in `.env` files, which are excluded from git. Use the `sample.env` template as a reference.

**Sample Data:**
The `/sample-data` directory contains small, anonymized samples for testing and reference. Production data files are not included.

**Documentation vs Code:**
All documentation uses Markdown in `/docs`. Code comments are kept minimal and pragmatic (explaining "why" not "what"). Complex logic is documented at the function level with docstrings.

**Testing:**
Tests in `/tests` are designed to run independently without production data. They use fixtures and mock data to validate logic.
