# Mattermost Installation Guide

This guide covers installing Mattermost Server on Ubuntu 22.04 with PostgreSQL.

## Prerequisites

- Ubuntu 22.04 LTS with PostgreSQL installed (see [postgresql-setup.md](postgresql-setup.md))
- PostgreSQL database and user created
- mattermost user account created (see [ubuntu-installation.md](ubuntu-installation.md))

## Step 1: Download Mattermost

```bash
# Download latest Mattermost Server
cd /tmp
wget https://releases.mattermost.com/mattermost-server-7.10.0-linux-amd64.tar.gz

# Verify download (optional)
sha256sum mattermost-server-7.10.0-linux-amd64.tar.gz
```

## Step 2: Extract and Install

```bash
# Extract to /opt/mattermost
sudo tar -xzf mattermost-server-7.10.0-linux-amd64.tar.gz -C /opt/

# Set proper permissions
sudo chown -R mattermost:mattermost /opt/mattermost
sudo chmod -R 750 /opt/mattermost
```

## Step 3: Configure Database Connection

Edit `/opt/mattermost/config/config.json`:

```json
{
  "SqlSettings": {
    "DriverName": "postgres",
    "DataSource": "postgres://mmuser:your-password@localhost:5432/mattermost?sslmode=disable",
    "MaxIdleConns": 20,
    "MaxOpenConns": 300,
    "ConnMaxLifetimeMilliseconds": 3600000,
    "LogSqlStatements": false
  }
}
```

## Step 4: Initialize Database

```bash
# Run database migrations
cd /opt/mattermost
sudo -u mattermost ./bin/mattermost db init

# Expected output: "Database initialized successfully"
```

## Step 5: Create Systemd Service

Create `/etc/systemd/system/mattermost.service`:

```ini
[Unit]
Description=Mattermost
Documentation=https://docs.mattermost.com
After=network.target
PartOf=mattermost.service

[Service]
Type=notify
ExecStart=/opt/mattermost/bin/mattermost
TimeoutStartSec=3600s
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=mattermost
User=mattermost
Group=mattermost
ProtectSystem=full
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

Then enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable mattermost
sudo systemctl start mattermost

# Check status
sudo systemctl status mattermost
```

## Step 6: Configure SSL/TLS

Use Nginx as reverse proxy with SSL termination (see [nginx-reverse-proxy.md](nginx-reverse-proxy.md)).

## Step 7: Initial Admin Setup

```bash
# Create initial admin user
cd /opt/mattermost
sudo -u mattermost ./bin/mattermost user create \
  --username admin \
  --email admin@example.com \
  --password Admin@123 \
  --system_admin

# Make user active
sudo -u mattermost ./bin/mattermost user activate admin
```

## Step 8: Verify Installation

```bash
# Check logs
sudo journalctl -u mattermost -f

# Test connectivity
curl http://localhost:8065/api/v4/system/ping

# Expected response: {"StatusOK":true}
```

## Step 9: Web UI Setup

1. Visit `https://mattermost.example.com` (after Nginx/SSL setup)
2. Complete initial setup wizard
3. Create organization
4. Invite users

## Troubleshooting

```bash
# Check database connection
psql -h localhost -U mmuser -d mattermost -c "SELECT version();"

# Check Mattermost logs
tail -f /var/log/syslog | grep mattermost

# Check if port 8065 is listening
sudo netstat -tlnp | grep 8065

# Restart service
sudo systemctl restart mattermost
```

## Next Steps

1. Proceed to [mmctl-configuration.md](mmctl-configuration.md) for CLI setup
2. Configure [nginx-reverse-proxy.md](nginx-reverse-proxy.md) for HTTPS
3. Setup backups
4. Proceed with data import

See main README for migration workflow.
