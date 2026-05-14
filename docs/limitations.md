# Migration Limitations and Workarounds

This document describes what cannot be migrated automatically and suggests workarounds.

## File Attachments

**Limitation:** Files shared in Teams channels cannot be automatically downloaded and re-uploaded to Mattermost.

**Why:**
- Files are stored in SharePoint, not in Teams directly
- Downloading requires SharePoint API access (separate from Teams API)
- Files are large and numerous (100+ GB in some organizations)
- File references in messages need post-upload URL updates

**What's Provided:**
- A manifest listing all file attachments: names, sizes, locations
- Instructions for manual re-upload
- Instructions for updating message references

**Workaround Options:**

1. **Manual Re-upload (Recommended for small migrations):**
   - Download files from Teams/SharePoint
   - Upload to Mattermost via web interface
   - Update message references manually

2. **Scripted Re-upload (For large migrations):**
   - Create Python script to download from SharePoint
   - Upload to Mattermost via REST API
   - Update post message content with new file URLs

3. **Archive Instead:**
   - Leave files in Teams temporarily
   - Provide SharePoint links in Mattermost messages
   - Gradually migrate files as accessed
   - Decommission Teams after retention period

4. **Exclude Large Files:**
   - Only migrate recent files (past 1 year)
   - Provide instructions for accessing archived files
   - Reduces migration scope and data volume

## Video Call Recordings

**Limitation:** Teams call recordings stored in OneDrive cannot be migrated.

**Why:**
- Recordings are in OneDrive, not in Teams messages
- Require OneDrive API access
- Often very large (multiple GB per recording)
- May have licensing/retention restrictions

**What Happens:**
- Recordings remain in Teams/OneDrive
- Users can still access original recordings

**Workaround Options:**

1. **Archive Recordings:**
   ```bash
   # Download all recordings from OneDrive
   # Store on network drive or cloud storage
   # Provide archive location to users
   ```

2. **Reference Strategy:**
   - In Mattermost, post links to archived recordings
   - Keep archive accessible for 30-90 days
   - Then delete

3. **Exclude from Migration:**
   - Document that recording access is not migrated
   - Users must access via Teams temporarily
   - Plan Teams sunsetting based on recording retention needs

## Rich Formatting and Adaptive Cards

**Limitation:** Teams-specific formatting (Adaptive Cards, GIFs, embedded content) cannot be rendered in Mattermost.

**Examples:**
- Adaptive Cards (interactive polls, forms)
- GIF reactions
- LaTeX equations
- Teams-specific apps rendered as cards

**What Happens:**
- Content is converted to text references
- Users see: "Adaptive Card: Poll - Choose your option" instead of interactive card
- Rich content is lost

**Workaround Options:**

1. **Plain Text Conversion:**
   - Include textual representation of card content
   - Users can re-create cards manually if needed

2. **Mattermost Plugins:**
   - Some Mattermost plugins provide similar functionality
   - Polls plugin can create Mattermost-compatible polls
   - Create equivalent content post-migration

3. **Accept Loss:**
   - Rich formatting is not critical for most migrations
   - Users adapt to Mattermost's Markdown-based approach

## User Roles and Administration

**Limitation:** Team owners, channel moderators, and admin roles are not automatically preserved.

**Why:**
- Teams and Mattermost have different role models
- Role assignment requires administrative action
- Roles cannot be reliably inferred from message data

**What Happens:**
- All users are imported as regular members
- No one is promoted to admin automatically
- Channel moderators are not assigned

**Workaround:**

1. **Document Original Roles:**
   - During extraction, record team owners and moderators
   - Create CSV with user mappings

2. **Manual Post-Import Assignment:**
   ```bash
   # Identify original admins
   grep "role: owner" teams_export/roles.json
   
   # Promote in Mattermost
   ./bin/mmctl user promote john-doe
   ./bin/mmctl team modify-members {team-name} --add-members john-doe --roles admin
   ```

3. **Batch Script for Assignment:**
   ```python
   # Script to read CSV and promote users
   import csv
   import subprocess
   
   with open("admins.csv") as f:
       for row in csv.DictReader(f):
           username = row["username"]
           subprocess.run([
               "./bin/mmctl", "user", "promote", username
           ])
   ```

## Direct Messages and Private Chats

**Limitation:** Direct messages (1-to-1 chats) and group chats are not migrated.

**Why:**
- Direct messages are personal communication
- Bulk import format doesn't support DM channels
- Users may prefer not to migrate personal chats

**What Happens:**
- Direct messages remain in Teams temporarily
- Can be accessed until Teams is decommissioned

**Workaround:**

1. **Export Manually:**
   - Users can screenshot important DMs
   - Or export conversations via Teams web app

2. **Create New DMs:**
   - Once migrated to Mattermost, create new direct message conversations
   - Historical DMs available in archived Teams

## Integrations and Bots

**Limitation:** Third-party integrations, bots, and custom apps don't automatically migrate.

**Examples:**
- Slack/Teams apps
- Custom bots
- Webhooks
- Power Automate workflows
- Power Platform solutions

**What Happens:**
- Integrations stop working after Teams decommission
- Bots don't appear in Mattermost
- Need equivalent Mattermost solutions

**Workaround:**

1. **Audit Integrations:**
   - During planning, document all integrations
   - Note which ones are critical

2. **Find Mattermost Equivalents:**
   - Mattermost has plugin ecosystem
   - Check for equivalent apps/bots
   - Many popular tools have Mattermost support

3. **Recreate Critical Integrations:**
   - For custom bots, migrate to Mattermost webhook syntax
   - Reconfigure external tools to point to Mattermost
   - Test integrations before Teams shutdown

## Wiki Pages and Tabs

**Limitation:** Wiki pages and custom tabs in Teams channels are not migrated.

**Why:**
- Stored separately in SharePoint/OneNote
- Not accessible via Teams API

**What Happens:**
- Wiki content remains in Teams temporarily
- Users can access if Teams is kept running
- Lost if Teams is immediately decommissioned

**Workaround:**

1. **Document Wikis:**
   - Export Team wikis to PDF
   - Store in Mattermost file area

2. **Recreate in Mattermost:**
   - Use Mattermost plugins for wiki functionality
   - Migrate content manually if critical

## Channel Moderation History

**Limitation:** Channel moderation actions (deletion, pinning, etc.) are not migrated.

**Why:**
- Moderation logs are not exported via Teams API
- Not included in message exports

**What Happens:**
- Moderation history is lost
- Deleted messages don't appear in migration

**Workaround:**

1. **Accept Data Loss:**
   - Moderation history is operational data, not content
   - Users don't need access to it in new system

2. **Document Important Actions:**
   - If critical, manually document post-migration
   - Create posts referencing important moderation decisions

## Reactions and Emojis

**Limitation:** Message reactions and custom emoji are not automatically migrated.

**Why:**
- Reactions add minimal informational value
- Custom emoji sets are organization-specific
- Large list of reactions requires separate API calls

**What Happens:**
- Messages appear without reactions
- Custom emoji don't exist in Mattermost
- Users can re-add reactions post-migration

**Workaround:**

1. **Custom Emoji:**
   - Upload custom emoji to Mattermost pre-migration
   - Users can use them on imported messages

2. **Recreate Popular Reactions:**
   - Identify most common reactions
   - Encourage users to re-add them

## System Events and Notifications

**Limitation:** Teams system events (user joined, channel created, etc.) are not migrated.

**Why:**
- System events are operational metadata
- Not part of user-generated content

**What Happens:**
- Message history starts without system context
- Users appear to join channels without event notifications

**Impact:** Low. Users understand that system events weren't migrated.

## External and Guest Users

**Limitation:** External (guest) users from partner organizations require special handling.

**Issues:**
- Guest users may not have valid internal email addresses
- External organization's Azure AD is different
- Guest credentials may not work in new system

**Workaround:**

1. **Reassign External Users:**
   - Create internal email addresses for external users
   - Configure access permissions appropriately
   - May need partner organization coordination

2. **External Account Strategy:**
   - Keep external collaboration in Teams temporarily
   - Create equivalent external users in Mattermost
   - Re-invite partners to Mattermost

## Large File Support

**Limitation:** Very large files may cause issues.

**Issues:**
- Teams support files up to 250 GB
- Mattermost (community) typically maxes at 2 GB per file (configurable)
- Network transfer of very large files is slow

**Workaround:**

1. **Compress or Split:**
   - Compress large archives
   - Split multi-GB files into smaller chunks
   - Re-assemble post-upload

2. **Use Alternative Storage:**
   - For very large files, keep in SharePoint
   - Provide Mattermost links to SharePoint documents

3. **Exclude from Migration:**
   - Don't migrate files over 500 MB
   - Provide alternative access method
   - Document explicitly

## Message Search Across Teams

**Limitation:** In Teams, search spans all teams. In Mattermost, search is team-scoped.

**Workaround:**

1. **Accept Limitation:**
   - Teams each have their own message index
   - Users learn new search patterns

2. **Global Search Plugin:**
   - Mattermost Enterprise supports cross-team search
   - Consider upgrade if needed

## Performance at Scale

**Limitation:** Very large migrations (1M+ messages) may experience performance issues.

**Issues:**
- Extraction takes many hours
- Transformation may be slow
- Import may require multiple attempts
- Search indexing takes time

**Workaround:**

1. **Parallelize:**
   - Run extraction on multiple machines
   - Each handles different teams
   - Merge results

2. **Phased Import:**
   - Import teams in batches
   - Start with critical teams first
   - Add teams incrementally

3. **Server Resources:**
   - Allocate maximum resources (32+ GB RAM)
   - Use SSD for database
   - Disable unnecessary services during import

## Summary of Known Gaps

| Feature | Migrated | Workaround |
|---------|----------|-----------|
| Messages | ✓ | - |
| Channels | ✓ | - |
| Teams | ✓ | - |
| Users | ✓ | - |
| Message timestamps | ✓ | - |
| Files | ✗ | Manual re-upload |
| Integrations | ✗ | Recreate manually |
| Bots | ✗ | Recreate in Mattermost |
| Reactions | ✗ | Re-add manually |
| Roles/Admins | ✗ | Assign post-import |
| Video recordings | ✗ | Keep in Teams |
| Adaptive Cards | ✗ | Convert to text |
| Direct messages | ✗ | Export separately |
| Wiki pages | ✗ | Migrate manually |

This project focuses on the core communication content (messages, structure, users) and provides tooling to address the remaining items manually or via alternative approaches.
