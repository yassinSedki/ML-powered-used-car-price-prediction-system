# Deployment Guide - Used Cars Price Prediction

This guide provides comprehensive instructions for deploying the Used Cars Price Prediction application in various environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Local Development](#local-development)
4. [Docker Deployment](#docker-deployment)
5. [Production Deployment](#production-deployment)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+), macOS, or Windows 10+
- **Memory**: Minimum 4GB RAM (8GB+ recommended for production)
- **Storage**: Minimum 10GB free space
- **CPU**: 2+ cores recommended

### Software Dependencies

- **Docker**: Version 20.10+
- **Docker Compose**: Version 2.0+
- **Git**: For cloning the repository
- **Node.js**: Version 18+ (for local development)
- **Python**: Version 3.11+ (for local development)

### Installation Commands

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install docker.io docker-compose git nodejs npm python3 python3-pip

# macOS (using Homebrew)
brew install docker docker-compose git node python@3.11

# Windows (using Chocolatey)
choco install docker-desktop git nodejs python
```

## Environment Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-repo/used-cars-prices.git
cd used-cars-prices
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env  # or use your preferred editor
```

### 3. Key Environment Variables

Update these critical variables in your `.env` file:

```bash
# Security
API_KEY=your-secure-api-key-here
JWT_SECRET=your-jwt-secret-here
SESSION_SECRET=your-session-secret-here

# Environment
ENVIRONMENT=production  # or development/staging

# URLs
API_BASE_URL=https://your-domain.com
VITE_API_URL=https://your-domain.com/api/v1

# CORS
CORS_ORIGINS=https://your-frontend-domain.com
```

## Local Development

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
python run_tests.py --all --coverage

# Frontend tests
cd frontend
npm test
```

## Docker Deployment

### Quick Start (Development)

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.yml build

# Start with production profile
docker-compose --profile production up -d

# Include monitoring stack
docker-compose --profile production --profile monitoring up -d
```

### Service Profiles

- **Default**: Backend + Frontend
- **Production**: + Nginx reverse proxy
- **Caching**: + Redis cache
- **Monitoring**: + Prometheus + Grafana

```bash
# Start with specific profiles
docker-compose --profile production --profile caching --profile monitoring up -d
```

## Production Deployment

### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. SSL Certificate Setup

```bash
# Using Let's Encrypt with Certbot
sudo apt install certbot
sudo certbot certonly --standalone -d your-domain.com

# Copy certificates to nginx directory
sudo mkdir -p nginx/ssl
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem nginx/ssl/
```

### 3. Nginx Configuration

Create `nginx/nginx.conf` for production:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    
    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    # Frontend
    location / {
        proxy_pass http://frontend:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 4. Production Deployment Script

Create `deploy.sh`:

```bash
#!/bin/bash
set -e

echo "🚀 Starting production deployment..."

# Pull latest changes
git pull origin main

# Build new images
docker-compose build --no-cache

# Stop existing services
docker-compose down

# Start services with production profile
docker-compose --profile production up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 30

# Check service health
docker-compose ps

# Run health checks
curl -f http://localhost:8000/api/v1/health || exit 1
curl -f http://localhost:3000/health || exit 1

echo "✅ Deployment completed successfully!"
```

### 5. Automated Deployment with GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to server
        uses: appleboy/ssh-action@v0.1.5
        with:
          host: ${{ secrets.HOST }}
          username: ${{ secrets.USERNAME }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /path/to/used-cars-prices
            ./deploy.sh
```

## Monitoring and Maintenance

### Health Checks

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs backend
docker-compose logs frontend

# Check API health
curl http://localhost:8000/api/v1/health

# Check frontend health
curl http://localhost:3000/health
```

### Monitoring Stack

1. **Prometheus**: Metrics collection (http://localhost:9090)
2. **Grafana**: Dashboards (http://localhost:3001)
3. **Application logs**: `docker-compose logs -f`

### Backup Strategy

```bash
# Backup models
docker-compose exec backend python -c "from app.services.model_manager import ModelManager; ModelManager().backup_version('active')"

# Backup application data
tar -czf backup-$(date +%Y%m%d).tar.gz models/ logs/ data/

# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups/used-cars-$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR
docker-compose exec backend cp -r /app/models $BACKUP_DIR/
docker-compose exec backend cp -r /app/logs $BACKUP_DIR/
tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR/
rm -rf $BACKUP_DIR
```

### Updates and Maintenance

```bash
# Update application
git pull origin main
docker-compose build --no-cache
docker-compose up -d

# Update system packages
sudo apt update && sudo apt upgrade -y

# Clean up Docker resources
docker system prune -f
docker volume prune -f
```

## Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Find process using port
sudo lsof -i :8000
sudo lsof -i :3000

# Kill process
sudo kill -9 <PID>
```

#### 2. Docker Permission Issues
```bash
# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

#### 3. Model Loading Errors
```bash
# Check model files
docker-compose exec backend ls -la /app/models/

# Check model service logs
docker-compose logs backend | grep -i model
```

#### 4. Frontend Build Issues
```bash
# Clear npm cache
npm cache clean --force

# Rebuild node_modules
rm -rf node_modules package-lock.json
npm install
```

#### 5. Database Connection Issues
```bash
# Check database connectivity
docker-compose exec backend python -c "from app.core.database import engine; print(engine.url)"
```

### Performance Optimization

#### 1. Backend Optimization
```bash
# Increase worker processes
export WORKERS=4
docker-compose up -d backend

# Enable Redis caching
docker-compose --profile caching up -d
```

#### 2. Frontend Optimization
```bash
# Enable gzip compression in nginx
# Add to nginx.conf:
gzip on;
gzip_types text/plain text/css application/json application/javascript;
```

#### 3. Database Optimization
```bash
# Add database indexes
# Optimize queries
# Use connection pooling
```

### Logs and Debugging

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Follow logs with timestamps
docker-compose logs -f -t

# View last 100 lines
docker-compose logs --tail=100 backend
```

### Security Checklist

- [ ] Change default passwords and API keys
- [ ] Enable HTTPS with valid SSL certificates
- [ ] Configure firewall rules
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Implement rate limiting
- [ ] Use non-root containers
- [ ] Scan images for vulnerabilities

### Support

For additional support:

1. Check the [GitHub Issues](https://github.com/your-repo/used-cars-prices/issues)
2. Review application logs
3. Consult the API documentation
4. Contact the development team

---
