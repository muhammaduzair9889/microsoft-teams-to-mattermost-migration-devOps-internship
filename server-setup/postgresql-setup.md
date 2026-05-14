# PostgreSQL Setup for Mattermost

## Create Database and User

```bash
# Switch to postgres user
sudo -u postgres psql

# Inside PostgreSQL shell
CREATE DATABASE mattermost;
CREATE USER mmuser WITH PASSWORD 'your-secure-password-here';
ALTER ROLE mmuser SET client_encoding TO 'utf8';
ALTER ROLE mmuser SET default_transaction_isolation TO 'read committed';
ALTER ROLE mmuser SET default_transaction_deferrable TO on;
ALTER ROLE mmuser SET default_timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE mattermost TO mmuser;
\q
```

## Verify Connection

```bash
psql -h localhost -U mmuser -d mattermost -c "SELECT version();"
```

## Backup

```bash
# Full database backup
pg_dump -U mmuser -d mattermost > mattermost_backup.sql

# Compress backup
gzip mattermost_backup.sql
```

## Restore

```bash
# Restore from backup
gunzip mattermost_backup.sql.gz
psql -U mmuser -d mattermost < mattermost_backup.sql
```

## Connection String for Mattermost

Use this in mattermost config.json:

```
postgres://mmuser:your-password@localhost:5432/mattermost?sslmode=disable
```
