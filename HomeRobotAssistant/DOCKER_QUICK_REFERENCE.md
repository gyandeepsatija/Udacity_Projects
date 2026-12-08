# Docker Quick Reference - Home Robot Assistant

**One-page cheat sheet for Docker commands**

---

## 🚀 Getting Started

```bash
# Navigate to project
cd HomeRobotAssistant

# Build Docker image (first time only)
docker-compose build

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Then open**: `http://localhost:5000`

---

## 📋 Essential Commands

| Task | Command |
|------|---------|
| **Start system** | `docker-compose up -d` |
| **Stop system** | `docker-compose down` |
| **View status** | `docker-compose ps` |
| **View logs** | `docker-compose logs -f` |
| **Logs for service** | `docker-compose logs -f coordinator` |
| **Restart service** | `docker-compose restart coordinator` |
| **Run command in container** | `docker-compose exec coordinator bash` |
| **Remove everything** | `docker-compose down -v` |
| **Rebuild images** | `docker-compose build --no-cache` |

---

## 🔧 Service-Specific Commands

```bash
# Coordinator Node
docker-compose logs -f coordinator

# Weather Service
docker-compose logs -f weather_service

# Transit Service
docker-compose logs -f transit_service

# Trip Planning Service
docker-compose logs -f trip_service

# Notes & Reminders Service
docker-compose logs -f notes_service

# Web Dashboard
docker-compose logs -f web_dashboard

# ROS Master
docker-compose logs -f rosmaster
```

---

## 🐚 Shell Access

```bash
# Access coordinator container
docker-compose exec coordinator bash

# Access web dashboard container
docker-compose exec web_dashboard bash

# Access notes service container
docker-compose exec notes_service bash

# Inside container, useful commands:
rosnode list           # List ROS nodes
rostopic list          # List ROS topics
rosservice list        # List ROS services
```

---

## 🧪 Testing

```bash
# Run tests
docker-compose exec coordinator python3 tests/test_coordinator.py

# Run individual test
docker-compose exec coordinator python3 -m pytest tests/test_coordinator.py -v

# Check database
docker-compose exec notes_service sqlite3 /home/robot/.homebot/notes.db ".tables"
```

---

## 🔍 Debugging

```bash
# View all logs with timestamps
docker-compose logs --timestamps -f

# Show last 100 lines
docker-compose logs --tail=100 coordinator

# Follow specific container in real-time
docker-compose logs -f --tail=20 coordinator

# Check system resources
docker stats

# Inspect container
docker inspect home_robot_coordinator
```

---

## 🔄 Lifecycle Management

```bash
# Full restart
docker-compose down
docker-compose up -d

# Restart specific service
docker-compose restart weather_service

# Stop all (keep containers)
docker-compose stop

# Start all (resume containers)
docker-compose start

# Pause/Resume
docker-compose pause
docker-compose unpause
```

---

## 🗑️ Cleanup

```bash
# Remove stopped containers
docker-compose down

# Remove everything including volumes
docker-compose down -v

# Remove only images
docker image prune

# Deep clean (remove all unused Docker resources)
docker system prune -a

# Remove specific image
docker rmi home_robot_assistant_coordinator
```

---

## 🐛 Troubleshooting

```bash
# Container won't start?
docker-compose logs coordinator

# Port already in use? (Change in docker-compose.yml)
# Then:
docker-compose down
docker-compose up -d

# Out of memory?
docker system prune -a

# Want fresh start?
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d

# Check resource usage
docker stats --no-stream
```

---

## 📊 Monitoring

```bash
# Real-time resource monitoring
docker stats

# Container info
docker-compose ps

# View images
docker images | grep robot

# View volumes
docker volume ls | grep robot

# Check network
docker network ls | grep robot
```

---

## 🔌 Network & Ports

```bash
# View network
docker network inspect home_robot_assistant_robot_network

# Port mapping (defined in docker-compose.yml)
ROS Master:      11311 -> 11311
Web Dashboard:   5000 -> 5000

# Connect from host:
# - ROS: localhost:11311
# - Web: http://localhost:5000
```

---

## 📦 Working with Images & Volumes

```bash
# Save image to file
docker save home_robot_assistant_coordinator > robot.tar

# Load image from file
docker load < robot.tar

# List all volumes
docker volume ls

# Inspect volume
docker volume inspect robot_home

# Backup volume
docker run --rm -v robot_home:/data -v $(pwd):/backup alpine tar czf /backup/backup.tar.gz -C /data .

# Restore volume
docker run --rm -v robot_home:/data -v $(pwd):/backup alpine tar xzf /backup/backup.tar.gz -C /data
```

---

## 📝 Example Workflows

### Quick Test
```bash
docker-compose up -d
sleep 5
docker-compose exec coordinator python3 tests/test_coordinator.py
```

### Check System Health
```bash
docker-compose ps
docker stats --no-stream
docker-compose logs --tail=50 coordinator
```

### Full Restart
```bash
docker-compose down
docker-compose up -d
sleep 10
docker-compose ps
```

### Development (Live Reload)
```bash
# Edit src files locally
# Rebuild:
docker-compose up -d --build

# Or hot-reload (modify docker-compose.yml to mount ./src)
docker-compose down
# ... edit docker-compose.yml to add volume mount ...
docker-compose up -d
```

---

## 🆘 Quick Help

```bash
# List all containers
docker ps -a

# Show container logs
docker logs home_robot_coordinator

# Check if container is healthy
docker ps | grep home_robot

# Get container IP
docker inspect home_robot_coordinator | grep IPAddress

# Stop all containers
docker-compose stop

# Remove all stopped containers
docker container prune
```

---

## 💡 Pro Tips

1. **Speed up development**: Add volume mounts for live code reloading
2. **Debug services**: Use `docker-compose logs -f service_name`
3. **Data persistence**: Volumes automatically persist across restarts
4. **Resource limits**: Set CPU/memory limits in docker-compose.yml
5. **Multi-stage builds**: Use to reduce image size
6. **Networking**: Services communicate via service names (coordinator, weather_service, etc.)

---

## 🚨 Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| Port 5000 in use | Change port in docker-compose.yml |
| ROS can't connect | Wait 10s, restart containers |
| High memory usage | `docker system prune -a` |
| Permission denied | Use `sudo` or add user to docker group |
| Container crashes | Check logs: `docker-compose logs service` |
| Volumes lost | Use `docker-compose down` (not `docker-compose rm`) |

---

## 📚 Full Documentation

See [DOCKER_SETUP.md](DOCKER_SETUP.md) for comprehensive Docker guide.

---

**Print this page or keep it as reference! 🚀**
