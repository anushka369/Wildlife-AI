# Deployment Guide

## Overview

This guide covers deploying WildGuard AI to edge devices and setting up the complete system infrastructure.

## Prerequisites

### Hardware Requirements

**Edge Device (Raspberry Pi 4 Recommended):**
- Raspberry Pi 4 (4GB RAM minimum)
- MicroSD card (32GB+ Class 10)
- USB microphone or I2S microphone
- Raspberry Pi Camera Module or USB camera
- Power supply (5V 3A)
- Optional: Solar panel + battery for remote deployment

**Alternative Edge Devices:**
- Raspberry Pi 3B+ (limited performance)
- NVIDIA Jetson Nano
- ESP32-CAM (vision only, limited)

**Server Infrastructure:**
- Server for backend API (2GB RAM minimum)
- PostgreSQL database
- MQTT broker
- Optional: AWS S3 for data storage

### Software Requirements

- Python 3.8+
- Node.js 16+
- Docker & Docker Compose
- Edge Impulse CLI
- Git

## Deployment Steps

### 1. Prepare Edge Device

#### Raspberry Pi Setup

1. **Flash Raspberry Pi OS**
   ```bash
   # Download Raspberry Pi Imager
   # Flash Raspberry Pi OS Lite (64-bit) to SD card
   # Enable SSH before first boot
   ```

2. **Initial Configuration**
   ```bash
   # SSH into Raspberry Pi
   ssh pi@raspberrypi.local
   
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Configure timezone, locale, etc.
   sudo raspi-config
   ```

3. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/wildguard-ai.git
   cd wildguard-ai/edge-device/raspberry-pi
   ```

4. **Run Setup Script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

5. **Configure Environment**
   ```bash
   # Edit .env file
   nano .env
   
   # Set device ID, MQTT broker, etc.
   DEVICE_ID=wildguard-001
   DEVICE_LOCATION=Conservation_Area_North
   MQTT_BROKER=your-server-ip
   ```

### 2. Deploy Edge Impulse Models

#### Export Models from Edge Impulse Studio

1. **Audio Model**
   - Go to Edge Impulse project
   - Navigate to "Deployment"
   - Select "Linux (ARM64)" or "Linux (ARMv7)"
   - Download `.eim` file
   - Name it `audio-model.eim`

2. **Vision Model**
   - Repeat for vision project
   - Download `.eim` file
   - Name it `vision-model.eim`

#### Transfer Models to Device

```bash
# From your computer
scp audio-model.eim pi@raspberrypi.local:~/wildguard-ai/edge-device/raspberry-pi/models/
scp vision-model.eim pi@raspberrypi.local:~/wildguard-ai/edge-device/raspberry-pi/models/
```

### 3. Test Edge Device

```bash
# On Raspberry Pi
cd ~/wildguard-ai/edge-device/raspberry-pi

# Test audio capture
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Test camera
raspistill -o test.jpg

# Run detector
python3 wildlife_detector.py
```

### 4. Setup Backend Infrastructure

#### Using Docker Compose (Recommended)

1. **Configure Environment**
   ```bash
   cd wildguard-ai
   cp .env.example .env
   nano .env
   
   # Set database passwords, API keys, etc.
   ```

2. **Start Services**
   ```bash
   docker-compose up -d
   ```

3. **Verify Services**
   ```bash
   # Check running containers
   docker-compose ps
   
   # Check logs
   docker-compose logs -f
   
   # Test API
   curl http://localhost:3000/health
   ```

#### Manual Setup (Alternative)

1. **Install PostgreSQL**
   ```bash
   sudo apt install postgresql postgresql-contrib
   sudo -u postgres createdb wildguard
   sudo -u postgres createuser wildguard_user
   ```

2. **Install MQTT Broker**
   ```bash
   sudo apt install mosquitto mosquitto-clients
   sudo systemctl enable mosquitto
   sudo systemctl start mosquitto
   ```

3. **Setup Backend**
   ```bash
   cd backend
   npm install
   npm start
   ```

4. **Setup Frontend**
   ```bash
   cd frontend
   npm install
   npm run build
   
   # Serve with nginx or serve
   npx serve -s build -p 80
   ```

### 5. Configure Networking

#### Port Forwarding

If deploying on local network:
- Backend API: Port 3000
- Frontend: Port 80
- MQTT: Port 1883
- PostgreSQL: Port 5432 (internal only)

#### Firewall Rules

```bash
# Allow MQTT
sudo ufw allow 1883/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow API
sudo ufw allow 3000/tcp

# Enable firewall
sudo ufw enable
```

#### SSL/TLS (Production)

```bash
# Install certbot
sudo apt install certbot

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com

# Configure nginx with SSL
```

### 6. Setup as System Service

#### Create Systemd Service

```bash
# On Raspberry Pi
sudo nano /etc/systemd/system/wildguard.service
```

```ini
[Unit]
Description=WildGuard AI Wildlife Detector
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/wildguard-ai/edge-device/raspberry-pi
ExecStart=/usr/bin/python3 wildlife_detector.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable wildguard
sudo systemctl start wildguard

# Check status
sudo systemctl status wildguard

# View logs
sudo journalctl -u wildguard -f
```

### 7. Remote Deployment Considerations

#### Power Management

1. **Solar Power Setup**
   - Solar panel (20W+)
   - Charge controller
   - Battery (12V 20Ah+)
   - DC-DC converter (12V to 5V)

2. **Power Optimization**
   ```python
   # In wildlife_detector.py
   # Adjust detection intervals
   DETECTION_INTERVAL = 60  # seconds
   
   # Sleep between detections
   time.sleep(DETECTION_INTERVAL)
   ```

#### Connectivity

1. **4G/LTE Module**
   - USB 4G dongle
   - SIM card with data plan
   - Configure network interface

2. **LoRaWAN (Long Range)**
   - LoRa HAT for Raspberry Pi
   - LoRaWAN gateway
   - Reduced data transmission

3. **Offline Mode**
   - Store detections locally
   - Sync when connectivity available
   - SQLite local database

#### Weatherproofing

- IP65+ rated enclosure
- Desiccant packets
- Cable glands
- Ventilation for heat

### 8. Monitoring and Maintenance

#### Health Checks

```bash
# Create monitoring script
nano ~/monitor.sh
```

```bash
#!/bin/bash
# Check if service is running
if ! systemctl is-active --quiet wildguard; then
    echo "WildGuard service is down!"
    sudo systemctl restart wildguard
fi

# Check disk space
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 90 ]; then
    echo "Disk usage is high: ${DISK_USAGE}%"
    # Clean old logs
    find ~/wildguard-ai/logs -type f -mtime +7 -delete
fi

# Check temperature
TEMP=$(vcgencmd measure_temp | cut -d= -f2 | cut -d\' -f1)
if (( $(echo "$TEMP > 70" | bc -l) )); then
    echo "Temperature is high: ${TEMP}°C"
fi
```

```bash
# Add to crontab
crontab -e
# Add: */5 * * * * ~/monitor.sh
```

#### Log Rotation

```bash
sudo nano /etc/logrotate.d/wildguard
```

```
/home/pi/wildguard-ai/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

#### Remote Access

```bash
# Setup SSH key authentication
ssh-copy-id pi@raspberrypi.local

# Or use VPN for secure access
# Install WireGuard or OpenVPN
```

### 9. Scaling Deployment

#### Multiple Devices

1. **Device Management**
   - Unique device IDs
   - Centralized configuration
   - Ansible for deployment automation

2. **Load Balancing**
   - Multiple backend instances
   - Nginx load balancer
   - Database replication

3. **Data Aggregation**
   - Centralized data warehouse
   - Analytics pipeline
   - Visualization dashboards

### 10. Troubleshooting

#### Common Issues

**Issue: Camera not detected**
```bash
# Check camera
vcgencmd get_camera

# Enable camera
sudo raspi-config
# Interface Options > Camera > Enable
```

**Issue: Audio not working**
```bash
# List audio devices
arecord -l

# Test recording
arecord -d 5 test.wav
aplay test.wav
```

**Issue: MQTT connection failed**
```bash
# Test MQTT broker
mosquitto_sub -h localhost -t test

# Check firewall
sudo ufw status
```

**Issue: High CPU usage**
```bash
# Monitor processes
htop

# Reduce detection frequency
# Adjust DETECTION_INTERVAL in code
```

**Issue: Out of memory**
```bash
# Check memory
free -h

# Increase swap
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# Set CONF_SWAPSIZE=2048
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

## Production Checklist

- [ ] Edge devices configured and tested
- [ ] Models deployed and validated
- [ ] Backend services running
- [ ] Database backups configured
- [ ] Monitoring and alerts setup
- [ ] SSL/TLS certificates installed
- [ ] Firewall rules configured
- [ ] Documentation updated
- [ ] Team trained on system
- [ ] Incident response plan ready

## Security Best Practices

1. **Change Default Passwords**
   - Raspberry Pi user password
   - Database passwords
   - MQTT credentials

2. **Keep Systems Updated**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

3. **Use SSH Keys**
   - Disable password authentication
   - Use key-based auth only

4. **Network Segmentation**
   - Separate IoT network
   - VLANs for different services

5. **Regular Backups**
   - Database backups
   - Configuration backups
   - Model versioning

## Support and Resources

- Edge Impulse Documentation: https://docs.edgeimpulse.com
- Raspberry Pi Documentation: https://www.raspberrypi.org/documentation
- Project Repository: https://github.com/yourusername/wildguard-ai
- Issue Tracker: https://github.com/yourusername/wildguard-ai/issues
