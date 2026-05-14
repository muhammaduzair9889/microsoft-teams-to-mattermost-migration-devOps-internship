# Nginx Reverse Proxy Configuration

This guide sets up Nginx as a reverse proxy with SSL/TLS termination for Mattermost.

## Step 1: Install Nginx

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable nginx
sudo systemctl start nginx
```

## Step 2: Obtain SSL Certificate

Using Let's Encrypt with Certbot:

```bash
sudo apt install -y certbot python3-certbot-nginx

# Request certificate (domain must be accessible on port 80)
sudo certbot certonly --standalone -d mattermost.example.com -d www.mattermost.example.com

# Automatic renewal setup
sudo systemctl enable certbot.timer
```

## Step 3: Create Nginx Configuration

Create `/etc/nginx/sites-available/mattermost`:

```nginx
upstream mattermost {
    server 127.0.0.1:8065;
    keepalive 32;
}

server {
    listen 80;
    server_name mattermost.example.com www.mattermost.example.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name mattermost.example.com www.mattermost.example.com;

    # SSL Certificate Configuration
    ssl_certificate /etc/letsencrypt/live/mattermost.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/mattermost.example.com/privkey.pem;
    
    # SSL Security Settings
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Logging
    access_log /var/log/nginx/mattermost_access.log combined;
    error_log /var/log/nginx/mattermost_error.log warn;
    
    # Body size limit (for file uploads)
    client_max_body_size 50M;

    # Root location
    location / {
        proxy_pass http://mattermost;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Host $http_host;
        proxy_set_header Connection "upgrade";
        proxy_http_version 1.1;
        
        # WebSocket support
        proxy_set_header Upgrade $http_upgrade;
        proxy_read_timeout 86400;
        proxy_set_header Connection "Upgrade";
    }

    # Health check endpoint
    location /health {
        access_log off;
        proxy_pass http://mattermost;
    }
}
```

## Step 4: Enable Configuration

```bash
# Create symlink
sudo ln -s /etc/nginx/sites-available/mattermost /etc/nginx/sites-enabled/

# Remove default site
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Expected output: "syntax is ok" and "test is successful"

# Reload Nginx
sudo systemctl reload nginx
```

## Step 5: Verify Setup

```bash
# Test HTTPS connection
curl -I https://mattermost.example.com

# Check logs
sudo tail -f /var/log/nginx/mattermost_access.log
```

## Step 6: Monitor and Maintenance

```bash
# Check certificate expiry
sudo certbot certificates

# Renew certificates manually (usually automatic)
sudo certbot renew --dry-run

# Restart Nginx if needed
sudo systemctl restart nginx
```

## SSL Testing

```bash
# Test SSL grade (external service)
curl https://www.ssllabs.com/api/v3/analyze?host=mattermost.example.com

# View certificate details
openssl s_client -connect mattermost.example.com:443 -servername mattermost.example.com

# Check certificate expiry date
echo | openssl s_client -servername mattermost.example.com -connect mattermost.example.com:443 2>/dev/null | \
  openssl x509 -noout -dates
```

## Performance Optimization

### Enable Gzip Compression

Add to Nginx config:

```nginx
gzip on;
gzip_types text/plain text/css text/javascript application/json;
gzip_min_length 1000;
gzip_vary on;
```

### Enable Caching

Add to location block:

```nginx
# Cache static assets for 1 month
location ~* \.(js|css|gif|jpeg|jpg|png|svg|woff|woff2|ttf|eot)$ {
    expires 1M;
    add_header Cache-Control "public, immutable";
    proxy_pass http://mattermost;
}
```

## Troubleshooting

```bash
# Check Nginx status
sudo systemctl status nginx

# Restart Nginx
sudo systemctl restart nginx

# View error logs
sudo tail -f /var/log/nginx/mattermost_error.log

# Test configuration again
sudo nginx -t

# Monitor real-time traffic
sudo tail -f /var/log/nginx/mattermost_access.log
```

## Reference

- Nginx Documentation: https://nginx.org/en/docs/
- Let's Encrypt: https://letsencrypt.org/
- Mattermost Proxy Setup: https://docs.mattermost.com/deployment/nginx.html
