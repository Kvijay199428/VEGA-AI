# VEGA AI - Docker Deployment Guide

## Quick Start

### Prerequisites
- Docker Desktop installed and running
- Docker Compose installed (included with Docker Desktop)

### Deploy Application

1. **Build and start containers:**
   ```bash
   docker-compose up -d --build
   ```

2. **Access the application:**
   - Frontend: http://localhost:2808
   - Backend API: http://localhost:9991
   - API Docs: http://localhost:9991/docs

3. **View logs:**
   ```bash
   # All services
   docker-compose logs -f
   
   # Backend only
   docker-compose logs -f backend
   
   # Frontend only
   docker-compose logs -f frontend
   ```

4. **Stop containers:**
   ```bash
   docker-compose down
   ```

5. **Stop and remove volumes (fresh start):**
   ```bash
   docker-compose down -v
   ```

---

## Container Details

### Backend Container
- **Name:** `vega-ai-backend`
- **Port:** 9991 (host) → 9991 (container)
- **Technology:** Python 3.11 + FastAPI
- **Database:** SQLite (persisted in volume)
- **Health Check:** Enabled

### Frontend Container
- **Name:** `vega-ai-frontend`
- **Port:** 2808 (host) → 80 (container)
- **Technology:** React + Nginx
- **Build:** Multi-stage (Node.js build → Nginx serve)
- **Health Check:** Enabled

---

## Useful Commands

### Development

```bash
# Rebuild specific service
docker-compose build backend
docker-compose build frontend

# Restart specific service
docker-compose restart backend
docker-compose restart frontend

# View container status
docker-compose ps

# Execute command in  container
docker-compose exec backend python --version
docker-compose exec frontend sh
```

### Debugging

```bash
# Check backend logs
docker-compose logs backend --tail=100

# Check frontend logs
docker-compose logs frontend --tail=100

# Check container health
docker-compose ps

# Inspect network
docker network inspect ai-agent_vega-network
```

### Maintenance

```bash
# Prune unused Docker resources
docker system prune -a

# Remove specific containers
docker-compose rm -f backend frontend

# Rebuild from scratch
docker-compose down -v
docker-compose up -d --build --force-recreate
```

---

## Environment Variables

### Backend
- `PYTHONUNBUFFERED=1` - Enable Python output buffering
- `HOST=0.0.0.0` - Bind to all interfaces
- `PORT=9991` - Backend port

### Frontend
- `REACT_APP_BACKEND_URL=http://localhost:9991` - Backend API URL

To customize, edit `docker-compose.yml` or create `.env` file:

```env
BACKEND_PORT=9991
FRONTEND_PORT=2808
```

---

## Production Deployment

### Security Enhancements

1. **Use secrets for sensitive data:**
   ```yaml
   secrets:
     openrouter_key:
       external: true
   ```

2. **Enable HTTPS with Let's Encrypt:**
   - Add Certbot container
   - Configure SSL certificates

3. **Add rate limiting:**
   - Configure in nginx.conf

4. **Set resource limits:**
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '2'
         memory: 2G
   ```

### Scaling

```bash
# Scale backend (if stateless)
docker-compose up -d --scale backend=3

# Use load balancer (nginx/traefik)
```

---

## Troubleshooting

### Frontend can't connect to backend
- Check `REACT_APP_BACKEND_URL` in docker-compose.yml
- Verify backend is healthy: `docker-compose ps`
- Check network: `docker network inspect ai-agent_vega-network`

### Database errors
- Check permissions: `ls -la app/backend/DB/`
- Reset database: `docker-compose down -v && docker-compose up -d`

### Build failures
- Clear cache: `docker-compose build --no-cache`
- Check Dockerfile syntax
- Verify file paths in COPY commands

### Port already in use
- Change ports in docker-compose.yml
- Stop conflicting services: `netstat -ano | findstr :2808`

---

## File Structure

```
AI-AGENT/
├── docker-compose.yml          # Main orchestration file
├── Dockerfile.backend          # Backend container definition
├── Dockerfile.frontend         # Frontend container definition
├── .dockerignore               # Files to exclude from build
├── docker/
│   └── nginx.conf             # Nginx configuration
├── app/
│   ├── backend/               # Backend source
│   │   └── DB/               # Database (persisted volume)
│   └── frontend/             # Frontend source
│       └── build/            # Production build
└── DOCKER_DEPLOY.md          # This file
```

---

## Best Practices

1. **Always use docker-compose down before rebuilding**
2. **Monitor logs regularly**
3. **Backup database volume before updates**
4. **Use tagged images in production (not `latest`)**
5. **Enable health checks for all services**
6. **Set restart policies appropriately**
7. **Use multi-stage builds to minimize image size**
8. **Keep secrets out of docker-compose.yml**

---

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Verify health: `docker-compose ps`
3. Review this documentation
4. Check Docker documentation: https://docs.docker.com/

---

**VEGA AI** - Production-ready Docker deployment 🚀
