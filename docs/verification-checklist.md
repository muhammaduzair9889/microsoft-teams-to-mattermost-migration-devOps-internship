# Verification Checklist

Use this checklist after importing data into Mattermost to verify the migration was successful.

## Pre-Verification Setup

- [ ] Mattermost server is running
- [ ] Administrative access is available
- [ ] All users have logged in at least once (post-import notification emails sent)
- [ ] Email notifications have been re-enabled if they were disabled during import
- [ ] PostgreSQL backups have been verified

## Team Verification

### System Console Checks

- [ ] All expected teams appear in System Console > Teams
- [ ] Team display names are correct
- [ ] Team descriptions are intact (if provided in original data)
- [ ] Team type (open/private) is correct

**Command:**
```bash
./bin/mmctl team list
```

Expected output should show all teams from the export.

### Team Access Verification

- [ ] All team members can see their respective teams in the sidebar
- [ ] Team icons are visible (if custom icons were set)
- [ ] Guest users (if any) can access appropriate teams

## Channel Verification

### Channel Listing

- [ ] All expected channels are present in each team
- [ ] Channel names are lowercase and URL-safe
- [ ] Channel display names match the original data
- [ ] Channel types (open/private) are correct

**Command:**
```bash
./bin/mmctl channel list {team-name}
```

### Channel Content

For each channel, verify:

- [ ] Channel appears in sidebar
- [ ] Channel description matches original data
- [ ] Channel topic/header is set correctly
- [ ] Channel members list is complete
- [ ] Private channels have restricted membership

**Manual Check:**
Click each channel in the web interface and verify content.

## Message Verification

### Message Count

- [ ] Total number of messages matches expected count
- [ ] Message count is consistent across teams and channels
- [ ] No messages are missing

**Command:**
```bash
# Count posts in database
psql -h localhost -U mmuser -d mattermost -c "SELECT COUNT(*) FROM Posts;"
```

Expected: Should match the number of records in the original JSONL.

### Message Content

For a sample of messages, verify:

- [ ] Message text is complete and readable
- [ ] HTML has been stripped properly (no <div> tags visible)
- [ ] Mentions (@username) are preserved
- [ ] Links are intact
- [ ] Line breaks and formatting are preserved

**Manual Check:**
Open several channels and read through messages.

### Message Attribution

- [ ] Sender names are correct (match original Teams users)
- [ ] Usernames are properly formatted (lowercase, hyphens for dots)
- [ ] No messages show "System" or empty sender
- [ ] External users (if any) are properly identified

### Message Timestamps

- [ ] Message timestamps are displayed correctly
- [ ] Messages appear in chronological order (oldest first)
- [ ] Timestamp timezone is consistent
- [ ] No messages appear with future dates

**Manual Check:**
Open a channel and verify timestamps progress chronologically.

### Threaded Replies

If the original data includes threaded replies:

- [ ] Replies are present (as separate posts or in threads, depending on implementation)
- [ ] Reply timestamps are correct
- [ ] Reply attribution is correct
- [ ] Reply order is chronological

## User Verification

### User Account Creation

- [ ] All expected users exist in System Console > Users
- [ ] User count matches expected total
- [ ] No duplicate accounts were created

**Command:**
```bash
./bin/mmctl user list --per-page 1000 | wc -l
```

### User Properties

For a sample of users, verify:

- [ ] Username is correct format
- [ ] Email address is correct and complete
- [ ] First and last names are populated (if available in source)
- [ ] User status is "active" (not suspended)
- [ ] No placeholder emails remain (except documented exceptions)

**Manual Check:**
System Console > Users > Search for a user > View details

### User Roles and Permissions

- [ ] System admins are correctly assigned (manual post-import task)
- [ ] Team owners are correctly assigned (manual post-import task)
- [ ] Channel moderators are correctly assigned (if applicable)
- [ ] Guest users have restricted permissions

**Note:** User role assignment from Teams is not automatic; this requires manual verification.

## Channel Membership Verification

### Private Channel Membership

For each private channel, verify:

- [ ] Member list is complete and accurate
- [ ] Users have appropriate permissions
- [ ] No unauthorized users have access

**Command:**
```bash
./bin/mmctl channel members {team-name}/{channel-name}
```

### Open Channel Accessibility

- [ ] All team members can access open channels
- [ ] Guest users can access guest channels (if applicable)
- [ ] Membership count is correct

## Attachment and File Verification

### File References in Messages

- [ ] File attachment placeholders are visible in messages
- [ ] File names are preserved
- [ ] File descriptions are intact

**Note:** Actual files are not migrated automatically. See limitations section.

### Missing Attachment Report

- [ ] Manifest of missing files has been generated
- [ ] File count in manifest matches expected total
- [ ] File manifest includes file names and source locations

**Command:**
```bash
cat mattermost_import/file_attachments_manifest.json | python3 -m json.tool | head -20
```

## Search and Indexing Verification

- [ ] Full-text search works on messages
- [ ] Searching for specific words returns correct results
- [ ] Search results include users
- [ ] Search results include channels

**Manual Check:**
Use the search box in Mattermost to find known messages.

## Integration and Configuration Verification

- [ ] Email notifications are working
- [ ] Integrations that existed pre-migration need manual recreation
- [ ] System console settings are correct
- [ ] Timezone settings are appropriate

## Automated Verification Script

Run the included verification script:

```bash
python3 scripts/import/verify_import.sh \
  --server http://mattermost.example.com \
  --output verification_report.txt \
  --admin-token {ADMIN_TOKEN}
```

This generates a comprehensive report including:
- Team/channel/user/message counts
- Sampling of message content
- Verification of data consistency
- Warning flags for potential issues

## Post-Import Configuration Tasks

After verification, complete these manual configuration tasks:

- [ ] Assign system administrators
- [ ] Assign team owners
- [ ] Assign channel moderators
- [ ] Configure LDAP/Active Directory sync (if applicable)
- [ ] Set up email notifications and preferences
- [ ] Configure integrations and bots
- [ ] Set up webhooks for external systems
- [ ] Configure mobile app settings
- [ ] Enable/disable specific features per team

## Rollback Criteria

If verification reveals critical issues, consider rollback:

**Proceed with rollback if:**
- [ ] More than 1% of messages are corrupted or unreadable
- [ ] User data is systematically incorrect
- [ ] Channel structure is fundamentally broken
- [ ] Critical files/attachments are missing entirely

**Rollback procedure:**
```bash
# Restore PostgreSQL from backup
sudo systemctl stop mattermost
sudo -u postgres psql -d mattermost < mattermost_backup.sql
sudo systemctl start mattermost
```

**Proceed with migration if:**
- [ ] All critical data is present and readable
- [ ] User and channel structure is correct
- [ ] Message content is preserved accurately
- [ ] Minor formatting issues are acceptable

## Sign-Off

- [ ] Verification checklist completed by: _______________
- [ ] Date: _______________
- [ ] Migration approved for production use: _______________
- [ ] Notes and findings: _______________

## Verification Metrics Summary

Document the following for historical records:

- **Total teams imported:** ___
- **Total channels imported:** ___
- **Total users imported:** ___
- **Total messages imported:** ___
- **Messages with warnings:** ___
- **Files pending re-upload:** ___
- **Users requiring email fix:** ___
- **Overall success rate:** ____%

## Known Issues Identified During Verification

Document any issues found:

| Issue | Severity | Resolution | Status |
|-------|----------|-----------|--------|
| | | | |
| | | | |

## Next Steps

After verification and sign-off:

1. Schedule Teams decommission date
2. Notify users of migration completion
3. Begin Teams service shutdown
4. Archive Teams data for compliance
5. Monitor Mattermost for issues
6. Perform periodic backups
