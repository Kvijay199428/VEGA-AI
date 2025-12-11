# VEGA SOL - Docker Deployment

## Quick Start

Deploy VEGA SOL using Docker on port **2808**:

```powershell
# Option 1: Automated deployment
.\deploy-docker.ps1

# Option 2: Manual deployment
docker-compose up -d --build
```

## Access Points

- **Frontend:** http://localhost:2808
- **Backend API:** http://localhost:9991  
- **API Documentation:** http://localhost:9991/docs

## Container Names

- **Backend:** `vega-sol-backend`
- **Frontend:** `vega-sol-frontend`

## Useful Commands

```bash
# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Stop containers
docker-compose down

# Rebuild
docker-compose up -d --build --force-recreate
```

## Troubleshooting

**Port 2808 already in use:**
```bash
# Find process using port
netstat -ano | findstr :2808

# Change port in docker-compose.yml
ports:
  - "YOUR_PORT:80"
```

**Containers won't start:**
```bash
# Check Docker status
docker info

# View detailed logs
docker-compose logs backend
docker-compose logs frontend
```

For complete documentation, see [DOCKER_DEPLOY.md](DOCKER_DEPLOY.md)
