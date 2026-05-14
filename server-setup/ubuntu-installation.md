# Ubuntu 22.04 Server Installation Guide

This guide covers initial setup of Ubuntu 22.04 LTS for Mattermost hosting.

## System Prerequisites

- Ubuntu 22.04 LTS
- 2+ CPU cores (4+ recommended)
- 8+ GB RAM (32 GB for large deployments)
- 50+ GB SSD disk space
- Static IP address
- Root or sudo access

## Step 1: System Updates

```bash
sudo apt update
sudo apt upgrade -y
sudo apt autoremove -y
```

## Step 2: Install Essential Packages

```bash
sudo apt install -y \
  curl \
  wget \
  git \
  htop \
  net-tools \
  unzip \
  openssl \
  ca-certificates
```

## Step 3: Configure Firewall

```bash
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw status
```

## Step 4: Create Mattermost User

```bash
sudo useradd --system --user-group --home-dir /var/lib/mattermost \
  --shell /bin/false --comment "Mattermost application" mattermost
```

## Step 5: Create Directory Structure

```bash
sudo mkdir -p /opt/mattermost
sudo mkdir -p /opt/mattermost/config
sudo mkdir -p /opt/mattermost/logs
sudo mkdir -p /opt/mattermost/data

sudo chown -R mattermost:mattermost /opt/mattermost
sudo chmod -R 750 /opt/mattermost
```

## Step 6: Install PostgreSQL

```bash
sudo apt install -y postgresql postgresql-contrib

sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify installation
psql --version
```

## Step 7: Configure Hostname and Timezone

```bash
# Set hostname
sudo hostnamectl set-hostname mattermost-server

# Set timezone
sudo timedatectl set-timezone America/Chicago
timedatectl
```

## Step 8: Create Swap (if needed)

For servers with limited RAM, add swap space:

```bash
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

## Step 9: Configure System Limits

```bash
# Add to /etc/security/limits.conf
sudo tee -a /etc/security/limits.conf << EOF
mattermost soft nofile 65536
mattermost hard nofile 65536
mattermost soft nproc 8192
mattermost hard nproc 8192
EOF
```

## Step 10: SSL Certificate (for reverse proxy)

```bash
sudo apt install -y certbot python3-certbot-nginx

# Request certificate (requires domain and accessible port 80)
sudo certbot certonly --standalone -d mattermost.example.com
```

## Verification

After completing these steps, verify:

```bash
# Check system info
uname -a
lsb_release -a

# Check PostgreSQL
sudo systemctl status postgresql

# Check disk space
df -h

# Check RAM
free -h

# Check network
ip addr show
```

The server is now ready for Mattermost installation. Proceed to [mattermost-installation.md](mattermost-installation.md).
