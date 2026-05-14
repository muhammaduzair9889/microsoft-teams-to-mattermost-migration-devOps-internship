# Security Considerations

This document outlines security practices and risks associated with Teams-to-Mattermost migration.

## Credential Management

### Graph API Credentials

**Risk Level:** Critical

The client ID, tenant ID, and client secret grant access to all Teams data in your organization.

**Best Practices:**

1. **Store securely:**
   ```bash
   # Set file permissions to read-only for owner
   chmod 600 .env
   chown $USER:$USER .env
   ```

2. **Use environment variables instead of files:**
   ```bash
   export TENANT_ID="your-tenant-id"
   export CLIENT_ID="your-client-id"
   export CLIENT_SECRET="your-secret"
   ```

3. **Never commit to version control:**
   - `.env` is in `.gitignore`
   - Review git history for accidentally committed credentials:
     ```bash
     git log -p --all -S "client_secret" | head -100
     ```

4. **Rotate secrets regularly:**
   - Regenerate client secret every 6-12 months
   - Deactivate old secret immediately after updating

5. **Audit access:**
   - Monitor token requests in Azure AD logs
   - Set alerts for unusual patterns

### Mattermost Administrator Credentials

**Risk Level:** Critical

Mattermost admin credentials allow full system access.

**Best Practices:**

1. **Use strong passwords:**
   - Minimum 16 characters
   - Mix of upper, lower, numbers, special characters

2. **Use unique usernames:**
   - Avoid generic names like "admin"
   - Use something like "svc-mm-import" for service accounts

3. **Restrict admin access:**
   - Create a dedicated import admin account (temporary)
   - Delete or disable after import completes
   - Revoke all permissions

4. **Enable two-factor authentication:**
   - Require 2FA for all admin accounts
   - Use hardware tokens when possible

## Data Protection

### Sensitive Data in Export

**Risk Level:** High

Exported Teams data contains organizational communication, which may include:
- Confidential business information
- Personal employee information
- Financial data
- Legal discussions

**Mitigation:**

1. **Restrict export scope:**
   - Only export necessary teams/channels
   - Skip channels with highly sensitive content if possible

2. **Control access to export files:**
   ```bash
   # Secure directory with restricted permissions
   mkdir teams_export
   chmod 700 teams_export
   chown $USER:$USER teams_export
   ```

3. **Encrypt sensitive exports:**
   ```bash
   # Encrypt the export JSON
   gpg --symmetric --cipher-algo AES256 teams_export/channels.json
   
   # Decrypt when needed
   gpg --decrypt teams_export/channels.json.gpg
   ```

4. **Delete after processing:**
   ```bash
   # Securely remove export files
   shred -vfz -n 10 teams_export/channels.json
   ```

### JSONL File Security

**Risk Level:** High

The JSONL import file contains all messages and user information.

**Mitigation:**

1. **Restrict access:**
   ```bash
   chmod 600 mattermost_import/import_data.jsonl
   ```

2. **Transfer securely:**
   - Use SSH/SCP, not unencrypted transfers
   - Verify checksums after transfer:
     ```bash
     sha256sum import_data.jsonl > import_data.jsonl.sha256
     # On destination
     sha256sum -c import_data.jsonl.sha256
     ```

3. **Delete after import:**
   ```bash
   shred -vfz -n 10 mattermost_import/import_data.jsonl
   ```

## Network Security

### API Communications

**Risk Level:** Medium

Graph API and Mattermost API communication may be intercepted.

**Mitigation:**

1. **Use HTTPS/TLS:**
   - All Graph API calls use HTTPS
   - Configure Mattermost with SSL certificates:
     ```bash
     sudo certbot certonly --nginx -d mattermost.example.com
     ```

2. **Verify certificates:**
   ```python
   import requests
   response = requests.get(
       "https://graph.microsoft.com/v1.0/me",
       headers={"Authorization": f"Bearer {token}"},
       verify=True  # Verify SSL certificate
   )
   ```

3. **Use VPN for extraction:**
   - Run extraction from a secure network
   - Or use corporate VPN connection

### Database Access

**Risk Level:** Medium

PostgreSQL database contains all imported data.

**Mitigation:**

1. **Use local socket authentication:**
   ```bash
   # PostgreSQL should only be accessible via Unix socket
   # Edit /etc/postgresql/*/main/pg_hba.conf
   local   all             all                                     peer
   ```

2. **Use password authentication if remote:**
   ```bash
   # Use strong passwords
   # Use SSL connections
   sslmode=require in connection strings
   ```

3. **Restrict network access:**
   ```bash
   # Firewall rules to limit database access
   sudo ufw allow from 127.0.0.1 to any port 5432
   sudo ufw deny from any to any port 5432
   ```

## Compliance Considerations

### Data Retention

**Risk Level:** Medium

Migrated data includes historical communication that may be subject to retention policies.

**Requirements:**

1. **Verify retention policies:**
   - Know your industry's data retention requirements
   - Document retention periods for migrated data

2. **Document migration:**
   - Keep audit trail of what was migrated and when
   - Document any excluded data and why

3. **Schedule deletion:**
   - Set calendars to delete Teams data after retention period
   - Document deletion procedures

### Data Residency

**Risk Level:** High**

Some regulations require data to remain in specific geographic regions.

**Mitigation:**

1. **Choose Mattermost deployment location:**
   - Host Mattermost server in compliant region
   - Use local storage (not cloud)

2. **Document data flow:**
   - Graph API (Microsoft cloud) → Your machine → Mattermost (your server)
   - Ensure export is not stored in cloud services (AWS, Azure, etc.)

3. **Audit storage locations:**
   - Verify no copies of data remain in Teams/SharePoint
   - Confirm all data is in Mattermost only

### GDPR Compliance

If handling EU residents' data, additional considerations apply:

1. **Right to be forgotten:**
   - Document procedure to delete specific user's data from Mattermost
   - Test deletion procedures

2. **Data processing agreement:**
   - Ensure Mattermost hosting complies with DPA requirements
   - Document processor obligations

3. **Data breach notification:**
   - Establish breach response procedures
   - Know notification timelines (72 hours in EU)

## Access Control

### Script Execution

**Risk Level:** Medium

Scripts have access to credentials and execute system commands.

**Mitigation:**

1. **Review scripts before running:**
   ```bash
   # Read script contents
   cat scripts/export/get_token.sh
   # Verify no malicious commands
   ```

2. **Run with minimal privileges:**
   ```bash
   # Don't run scripts as root
   whoami  # Should not be "root"
   ```

3. **Audit file permissions:**
   ```bash
   ls -la scripts/
   # Scripts should not be world-writable
   # Permission should be 755 (rwxr-xr-x)
   ```

### Service Account Permissions

**Risk Level:** Medium**

The service principal account used for Graph API access should have minimal permissions.

**Current permissions:**
- Team.ReadBasic.All
- Channel.ReadBasic.All
- ChannelMessage.Read.All
- User.Read.All

These are read-only and appropriate. Do not add write permissions.

## Audit and Logging

### Extraction Logging

**Risk Level:** Low**

Enable detailed logging during extraction to detect problems:

```python
import logging

logging.basicConfig(
    filename="extraction.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

Review logs for:
- Unauthorized access attempts (401 errors)
- Suspicious API calls
- Rate limiting incidents

### Transformation Logging

Enable logging to detect data issues:

```bash
python3 scripts/transform/transform.py \
  --input teams_export/ \
  --output mattermost_import/ \
  --debug > transformation.log 2>&1
```

### Import Logging

Mattermost logs all import operations:

```bash
# View Mattermost logs
tail -100 /opt/mattermost/logs/mattermost.log

# Search for import-related entries
grep -i import /opt/mattermost/logs/mattermost.log
```

## Backup and Disaster Recovery

### PostgreSQL Backups

**Risk Level:** High**

Backups contain all migrated data and must be protected.

**Best Practices:**

1. **Create backups before import:**
   ```bash
   pg_dump -U mmuser -d mattermost > mattermost_pre_import.sql
   ```

2. **Encrypt backups:**
   ```bash
   gpg --symmetric --cipher-algo AES256 mattermost_pre_import.sql
   ```

3. **Store backups securely:**
   - Keep in a different location from the server
   - Use cold storage (offline drives)
   - Set expiration dates for old backups

4. **Test restore procedure:**
   ```bash
   # Test on a non-production server
   psql -d mattermost_test < mattermost_pre_import.sql
   ```

## Incident Response

### Data Breach Response

If credentials or sensitive data are compromised:

1. **Immediate actions:**
   - Revoke compromised credentials
   - Invalidate all active sessions
   - Change all passwords

2. **Investigation:**
   - Review audit logs
   - Identify what data was accessed
   - Document timeline of incident

3. **Notification:**
   - Notify affected users
   - Follow regulatory notification timelines
   - Document notifications

### Unauthorized Access

If unauthorized access is detected:

1. **Isolation:**
   - Restrict access to affected systems
   - Take detailed backups for forensics

2. **Investigation:**
   - Review access logs
   - Identify attacker's actions
   - Determine scope of compromise

3. **Recovery:**
   - Restore from clean backups
   - Patch vulnerabilities
   - Monitor for re-entry

## Checklist: Pre-Migration Security Review

Before starting migration:

- [ ] All credentials are stored securely (not in code)
- [ ] Graph API permissions are minimal and necessary
- [ ] Mattermost server is on a secure network
- [ ] PostgreSQL is not publicly accessible
- [ ] HTTPS/TLS is configured for Mattermost
- [ ] Database backups are tested and working
- [ ] Audit logging is enabled
- [ ] Access controls are in place
- [ ] Incident response procedures exist
- [ ] Compliance requirements are documented
- [ ] Data retention policies are understood
- [ ] GDPR/regulatory requirements are met
- [ ] Team is trained on security practices
- [ ] Security review is documented and approved

## References

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [Microsoft Graph API Security](https://docs.microsoft.com/en-us/graph/security-overview)
- [Mattermost Security](https://docs.mattermost.com/deployment/security.html)
- [PostgreSQL Security](https://www.postgresql.org/docs/current/sql-syntax.html)
- [GDPR Documentation](https://gdpr-info.eu/)
