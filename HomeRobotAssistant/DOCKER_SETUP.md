# Docker Setup - Home Robot Assistant

Run the complete Home Robot Assistant in Docker containers without installing ROS locally!

---

## Prerequisites

- ✅ **Docker** installed ([Install Docker Desktop](https://www.docker.com/products/docker-desktop))
- ✅ **Docker Compose** installed (included with Docker Desktop)
- ✅ 3-4 GB free disk space
- ✅ 2+ CPU cores available

---

## Quick Start (5 minutes)

### 1. Build the Docker Image

```bash
cd HomeRobotAssistant
docker-compose build
```

**First build takes 5-10 minutes** (downloads ROS base image and installs everything).

### 2. Start All Services

```bash
docker-compose up -d
```

This starts all 7 containers:
- ✅ ROS Master (roscore)
- ✅ Coordinator Node
- ✅ Weather Service
- ✅ Transit Service
- ✅ Trip Planning Service
- ✅ Notes & Reminders Service
- ✅ Web Dashboard

### 3. Access the Web Dashboard

Open in your browser:
```
http://localhost:5000
```

### 4. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f coordinator

# Follow coordinator node
docker-compose logs -f coordinator
```

---

## Common Commands

### Start the System
```bash
docker-compose up -d
```

### Stop the System
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### View Running Containers
```bash
docker-compose ps
```

### Stop Specific Service
```bash
docker-compose stop weather_service
```

### Start Specific Service
```bash
docker-compose start weather_service
```

### Execute Command in Container
```bash
docker-compose exec coordinator bash
```

### Remove Everything (Clean Slate)
```bash
docker-compose down -v
```

---

## Testing

### Test via Web Dashboard
1. Open `http://localhost:5000`
2. Type a command in the text field
3. Examples:
   - "What's the weather?"
   - "When's the next train?"
   - "Save a note: Remember milk"

### Test via Logs
```bash
docker-compose logs -f coordinator
```

Watch for "Detected intent" messages showing successful parsing.

### Run Full Test Suite
```bash
docker-compose exec coordinator python3 tests/test_coordinator.py
```

---

## Configuration

### Set API Keys

Edit `config/robot_config.yaml` **before** building:

```yaml
api_keys:
  weather:
    key: "YOUR_OPENWEATHERMAP_API_KEY"
  maps:
    key: "YOUR_GOOGLE_MAPS_API_KEY"
  transit:
    key: "YOUR_TRANSIT_API_KEY"
```

Get free keys:
- Weather: https://openweathermap.org/api
- Maps: https://console.cloud.google.com
- Transit: https://transit.land

### Set Home Location

Edit `config/robot_config.yaml`:

```yaml
location:
  home:
    latitude: 40.7128  # Your latitude
    longitude: -74.0060  # Your longitude
    name: "Your City, State"
```

### Rebuild After Config Changes

```bash
docker-compose down
docker-compose up -d
```

---

## Troubleshooting

### "Port 5000 already in use"

Change port in `docker-compose.yml`:

```yaml
web_dashboard:
  ports:
    - "5001:5000"  # Use 5001 instead
```

Then access: `http://localhost:5001`

### "Cannot connect to ROS master"

Wait 10 seconds for ROS to initialize, then:

```bash
docker-compose restart
```

### "Container exits immediately"

Check logs:

```bash
docker-compose logs coordinator
```

### "Permission denied"

On Linux, use sudo:

```bash
sudo docker-compose up -d
```

Or add your user to docker group:

```bash
sudo usermod -aG docker $USER
newgrp docker
```

### "Out of disk space"

Clean up Docker:

```bash
docker system prune -a
```

### Rebuild from Scratch

```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

## Architecture

```
┌─────────────────────────────────────┐
│   Docker Container Network          │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐  │
│  │   ROS Master (roscore)       │  │
│  │   Port: 11311                │  │
│  └──────────────────────────────┘  │
│              ▲                      │
│              │ ROS Communication   │
│  ┌───────────┼───────────────────┐ │
│  │           │                   │ │
│  ▼           ▼                   ▼ │
│  Coordinator Weather Transit Trip  │
│  Node       Service  Service  Service
│                                   │
│  ┌──────────────────────────────┐ │
│  │   Notes Service              │ │
│  │   (SQLite Database)          │ │
│  └──────────────────────────────┘ │
│              ▲                      │
│              │                      │
│  ┌──────────┴──────────────────┐  │
│  │   Web Dashboard (Flask)     │  │
│  │   Port: 5000                │  │
│  └──────────────────────────────┘  │
│              ▲                      │
└──────────────┼──────────────────────┘
               │
        Browser/Client
        localhost:5000
```

---

## Performance Notes

- **First build**: 5-10 minutes (downloads ROS image)
- **Subsequent builds**: <1 minute
- **Container startup**: 10-15 seconds
- **CPU usage**: ~5-15% when idle
- **Memory usage**: ~500 MB total
- **Database location**: `/home/robot/.homebot/notes.db` (persisted)

---

## Advanced: Modify Services

### Add a New Service

1. Create service script in `src/`
2. Add to `docker-compose.yml`:

```yaml
my_service:
  build:
    context: .
    dockerfile: Dockerfile
  container_name: home_robot_myservice
  command: bash -c "source /opt/ros/noetic/setup.bash && source /home/robot/catkin_ws/devel/setup.bash && rosrun home_robot_assistant my_service.py"
  environment:
    - ROS_MASTER_URI=http://rosmaster:11311
    - ROS_HOSTNAME=my_service
  depends_on:
    - rosmaster
  networks:
    - robot_network
  volumes:
    - robot_home:/home/robot/.homebot
  stdin_open: true
  tty: true
```

3. Rebuild:

```bash
docker-compose up -d --build
```

### Access Container Shell

```bash
docker-compose exec coordinator bash
```

Then you can run commands inside:

```bash
cd /home/robot/catkin_ws
source devel/setup.bash
rosnode list
rostopic list
```

### View ROS Nodes

```bash
docker-compose exec rosmaster rosnode list
```

### View ROS Topics

```bash
docker-compose exec rosmaster rostopic list
```

---

## Deployment to Production

### Option 1: Docker Swarm

```bash
docker swarm init
docker stack deploy -c docker-compose.yml home_robot
```

### Option 2: Kubernetes

Convert to Kubernetes manifests:

```bash
kompose convert -f docker-compose.yml
kubectl apply -f .
```

### Option 3: Cloud Deployment

Deploy to:
- AWS ECS
- Google Cloud Run
- Azure Container Instances
- DigitalOcean

---

## Stopping & Cleanup

### Stop All Services
```bash
docker-compose down
```

### Remove Everything (Volumes Too)
```bash
docker-compose down -v
```

### Remove Only Containers (Keep Volumes)
```bash
docker-compose down
```

### View Volumes
```bash
docker volume ls | grep robot
```

### Inspect Database
```bash
docker-compose exec notes_service sqlite3 /home/robot/.homebot/notes.db ".tables"
```

---

## Development Workflow

### For Debugging

1. Start services:
```bash
docker-compose up -d
```

2. Connect to specific service:
```bash
docker-compose logs -f coordinator
```

3. Modify code locally
4. Rebuild:
```bash
docker-compose up -d --build
```

### For Development

Mount source code for live editing:

1. Edit `docker-compose.yml` for coordinator:

```yaml
coordinator:
  # ... other settings ...
  volumes:
    - ./src:/home/robot/catkin_ws/src/home_robot_assistant/src
    - robot_home:/home/robot/.homebot
```

2. Changes to source code automatically reflect in container

---

## Health Checks

Check if services are running:

```bash
docker-compose ps
```

Expected output:
```
NAME                        STATUS
home_robot_rosmaster        Up
home_robot_coordinator      Up
home_robot_weather          Up
home_robot_transit          Up
home_robot_trip             Up
home_robot_notes            Up
home_robot_web              Up
```

---

## Backing Up Data

Your notes and reminders are stored in Docker volumes:

```bash
# List volumes
docker volume ls | grep robot

# Backup volume
docker run --rm -v robot_home:/data -v $(pwd):/backup alpine tar czf /backup/robot_backup.tar.gz -C /data .

# Restore volume
docker run --rm -v robot_home:/data -v $(pwd):/backup alpine tar xzf /backup/robot_backup.tar.gz -C /data
```

---

## Next Steps

1. ✅ **Build**: `docker-compose build`
2. ✅ **Start**: `docker-compose up -d`
3. ✅ **Configure**: Edit `config/robot_config.yaml`
4. ✅ **Test**: Open `http://localhost:5000`
5. ✅ **Customize**: Modify services as needed

---

## Support

- **Docker Docs**: https://docs.docker.com/
- **ROS Docs**: http://wiki.ros.org/
- **Docker Compose**: https://docs.docker.com/compose/

---

**Happy containerized robot development! 🐳🤖**
