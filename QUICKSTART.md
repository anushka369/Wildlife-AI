# WildGuard AI - Quick Start Guide

Get WildGuard AI up and running in minutes!

## 🚀 Quick Setup (Development)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/wildguard-ai.git
cd wildguard-ai
```

### 2. Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your settings
nano .env
```

### 3. Start Backend Services (Docker)

```bash
# Start PostgreSQL and MQTT
docker-compose up -d postgres mqtt

# Wait for services to start
sleep 10

# Start backend
cd backend
npm install
npm start
```

### 4. Start Frontend (Optional)

```bash
# In a new terminal
cd frontend
npm install
npm start

# Open http://localhost:3000
```

## 📊 Dataset Preparation

### Audio Dataset

```bash
# Install dependencies
pip install -r requirements.txt

# Download audio samples
cd data/audio
python3 download_audio_dataset.py

# Preprocess audio
python3 preprocess_audio.py
```

### Vision Dataset

```bash
# Download images
cd data/vision
python3 download_vision_dataset.py

# Preprocess images
python3 preprocess_vision.py
```

## 🤖 Model Training (Edge Impulse)

### 1. Create Edge Impulse Account

Visit [Edge Impulse Studio](https://studio.edgeimpulse.com) and create an account.

### 2. Create Projects

- Create one project for audio classification
- Create another project for vision detection

### 3. Upload Data

```bash
# Install Edge Impulse CLI
npm install -g edge-impulse-cli

# Login
edge-impulse-login

# Upload datasets
python3 edge-impulse/upload_to_edge_impulse.py
```

### 4. Design Impulse

**Audio Project:**
1. Create Impulse
2. Add Processing Block: MFE
3. Add Learning Block: Classification
4. Configure parameters
5. Generate features
6. Train model

**Vision Project:**
1. Create Impulse
2. Add Processing Block: Image
3. Add Learning Block: Object Detection (FOMO)
4. Configure parameters
5. Generate features
6. Train model

### 5. Deploy Models

1. Go to Deployment tab
2. Select "Linux (ARM64)" for Raspberry Pi 4
3. Download `.eim` files
4. Save as `audio-model.eim` and `vision-model.eim`

## 🔧 Edge Device Setup (Raspberry Pi)

### 1. Prepare Raspberry Pi

```bash
# SSH into Raspberry Pi
ssh pi@raspberrypi.local

# Clone repository
git clone https://github.com/yourusername/wildguard-ai.git
cd wildguard-ai/edge-device/raspberry-pi

# Run setup
chmod +x setup.sh
./setup.sh
```

### 2. Transfer Models

```bash
# From your computer
scp audio-model.eim pi@raspberrypi.local:~/wildguard-ai/edge-device/raspberry-pi/models/
scp vision-model.eim pi@raspberrypi.local:~/wildguard-ai/edge-device/raspberry-pi/models/
```

### 3. Configure Device

```bash
# Edit configuration
nano .env

# Set your settings
DEVICE_ID=wildguard-001
MQTT_BROKER=your-server-ip
DEVICE_LOCATION=Conservation_Area_1
```

### 4. Run Detector

```bash
# Test run
python3 wildlife_detector.py

# Or install as service
sudo systemctl enable wildguard
sudo systemctl start wildguard
```

## 🎯 Testing

### Test Backend API

```bash
# Health check
curl http://localhost:3000/health

# Get alerts
curl http://localhost:3000/api/alerts

# Get statistics
curl http://localhost:3000/api/stats?period=24h
```

### Test Edge Device

```bash
# On Raspberry Pi

# Test camera
raspistill -o test.jpg

# Test microphone
arecord -d 5 test.wav
aplay test.wav

# Test detector
python3 wildlife_detector.py
```

## 📱 Access Dashboard

Open your browser and navigate to:
- Development: http://localhost:3000
- Production: http://your-server-ip

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check if ports are in use
sudo lsof -i :3000
sudo lsof -i :5432
sudo lsof -i :1883

# Check Docker containers
docker-compose ps
docker-compose logs
```

### Edge device issues

```bash
# Check camera
vcgencmd get_camera

# Check audio devices
arecord -l

# Check service status
sudo systemctl status wildguard

# View logs
sudo journalctl -u wildguard -f
```

### MQTT connection failed

```bash
# Test MQTT broker
mosquitto_sub -h localhost -t test

# Check if mosquitto is running
sudo systemctl status mosquitto
```

## 📚 Next Steps

1. **Collect More Data**: Improve models with custom data
2. **Optimize Models**: Fine-tune for better accuracy
3. **Deploy Multiple Devices**: Scale your monitoring
4. **Setup Alerts**: Configure email/SMS notifications
5. **Analyze Data**: Use dashboard for insights

## 🆘 Need Help?

- 📖 Read full documentation in `docs/`
- 🐛 Report issues on GitHub
- 💬 Join community discussions
- 📧 Contact maintainers

## ⚡ Quick Commands Reference

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart backend
docker-compose restart backend

# SSH to Raspberry Pi
ssh pi@raspberrypi.local

# Check edge device status
sudo systemctl status wildguard

# View edge device logs
sudo journalctl -u wildguard -f

# Update code on edge device
cd ~/wildguard-ai && git pull
```

## 🎉 Success!

If everything is working:
- ✅ Backend API responding
- ✅ Dashboard accessible
- ✅ Edge device detecting
- ✅ Alerts appearing in dashboard

You're ready to start monitoring wildlife! 🐾

---

**Time to complete**: 2-3 hours (including model training)

**Difficulty**: Intermediate

**Prerequisites**: Basic Linux, Python, and Node.js knowledge
