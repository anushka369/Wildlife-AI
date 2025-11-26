# WildGuard AI - Project Structure

## Directory Overview

```
wildguard-ai/
├── data/                          # Dataset management
│   ├── audio/                     # Audio dataset scripts
│   │   ├── download_audio_dataset.py
│   │   └── preprocess_audio.py
│   ├── vision/                    # Vision dataset scripts
│   │   ├── download_vision_dataset.py
│   │   └── preprocess_vision.py
│   ├── raw/                       # Raw downloaded data (gitignored)
│   └── processed/                 # Preprocessed data (gitignored)
│
├── edge-impulse/                  # Edge Impulse integration
│   ├── upload_to_edge_impulse.py  # Upload datasets to EI
│   ├── audio-model/               # Audio model exports
│   └── vision-model/              # Vision model exports
│
├── edge-device/                   # Edge device deployment
│   ├── raspberry-pi/              # Raspberry Pi implementation
│   │   ├── wildlife_detector.py   # Main detector script
│   │   ├── requirements.txt       # Python dependencies
│   │   ├── setup.sh              # Setup script
│   │   ├── wildguard.service     # Systemd service file
│   │   └── models/               # Model files (.eim)
│   └── esp32/                     # ESP32 implementation (future)
│
├── backend/                       # Backend API server
│   ├── server.js                  # Main server file
│   ├── package.json               # Node.js dependencies
│   ├── Dockerfile                 # Docker configuration
│   ├── api/                       # API routes
│   ├── mqtt/                      # MQTT configuration
│   │   └── mosquitto.conf
│   └── database/                  # Database models
│
├── frontend/                      # Web dashboard
│   ├── src/                       # React source code
│   │   ├── App.js                # Main app component
│   │   ├── App.css               # Styles
│   │   ├── index.js              # Entry point
│   │   └── index.css             # Global styles
│   ├── public/                    # Static assets
│   │   └── index.html
│   ├── package.json               # Node.js dependencies
│   ├── Dockerfile                 # Docker configuration
│   └── nginx.conf                 # Nginx configuration
│
├── docs/                          # Documentation
│   ├── dataset-preparation.md     # Dataset guide
│   ├── model-training.md          # Training documentation
│   ├── deployment-guide.md        # Deployment instructions
│   └── demo/                      # Demo materials
│       └── README.md
│
├── tests/                         # Test suites
│   ├── test_audio_processing.py
│   └── test_vision_processing.py
│
├── .env.example                   # Environment template
├── .gitignore                     # Git ignore rules
├── docker-compose.yml             # Docker Compose config
├── requirements.txt               # Python dependencies
├── README.md                      # Main documentation
├── QUICKSTART.md                  # Quick start guide
├── CONTRIBUTING.md                # Contribution guidelines
├── LICENSE                        # MIT License
├── EDGE_IMPULSE_PROJECT.md       # EI project summary
└── PROJECT_STRUCTURE.md          # This file

```

## Key Files Description

### Root Level

- **README.md**: Main project documentation with overview, setup, and usage
- **QUICKSTART.md**: Fast-track guide to get started quickly
- **CONTRIBUTING.md**: Guidelines for contributing to the project
- **LICENSE**: MIT License for open-source distribution
- **EDGE_IMPULSE_PROJECT.md**: Comprehensive project summary for Edge Impulse submission
- **.env.example**: Template for environment variables
- **requirements.txt**: Python dependencies for data processing
- **docker-compose.yml**: Multi-container Docker setup

### Data Processing (`data/`)

**Audio Scripts:**
- `download_audio_dataset.py`: Downloads wildlife and threat sounds from Xeno-canto and FreeSound
- `preprocess_audio.py`: Converts, normalizes, segments, and splits audio data

**Vision Scripts:**
- `download_vision_dataset.py`: Downloads wildlife images from iNaturalist and LILA BC
- `preprocess_vision.py`: Resizes, augments, and splits image data

### Edge Impulse Integration (`edge-impulse/`)

- `upload_to_edge_impulse.py`: Uploads processed datasets to Edge Impulse Studio
- Model export directories for storing trained models

### Edge Device (`edge-device/raspberry-pi/`)

- `wildlife_detector.py`: Main detection script that runs ML models
- `setup.sh`: Automated setup for Raspberry Pi
- `wildguard.service`: Systemd service for auto-start
- `requirements.txt`: Python dependencies for edge device

### Backend (`backend/`)

- `server.js`: Express.js API server with MQTT integration
- `package.json`: Node.js dependencies
- `Dockerfile`: Container configuration
- `mosquitto.conf`: MQTT broker configuration

### Frontend (`frontend/`)

- `src/App.js`: Main React dashboard component
- `src/App.css`: Dashboard styling
- `package.json`: React dependencies
- `Dockerfile`: Container configuration
- `nginx.conf`: Web server configuration

### Documentation (`docs/`)

- `dataset-preparation.md`: Detailed dataset documentation
- `model-training.md`: Training process and iterations
- `deployment-guide.md`: Complete deployment instructions
- `demo/`: Demo materials and guidelines

### Tests (`tests/`)

- `test_audio_processing.py`: Unit tests for audio processing
- `test_vision_processing.py`: Unit tests for vision processing

## Data Flow

```
1. Data Collection
   ├── Audio: Xeno-canto, FreeSound → data/raw/audio/
   └── Vision: iNaturalist, LILA BC → data/raw/vision/

2. Preprocessing
   ├── Audio: WAV, 16kHz, 3s segments → data/processed/audio/
   └── Vision: JPEG, 320x320, augmented → data/processed/vision/

3. Edge Impulse
   ├── Upload datasets → Edge Impulse Studio
   ├── Train models → Audio & Vision projects
   └── Export models → .eim files

4. Edge Device
   ├── Deploy models → Raspberry Pi
   ├── Run detection → wildlife_detector.py
   └── Send alerts → MQTT broker

5. Backend
   ├── Receive alerts → MQTT subscription
   ├── Store data → PostgreSQL
   └── Serve API → REST endpoints

6. Frontend
   ├── Fetch data → API calls
   ├── Display dashboard → React components
   └── Show alerts → Real-time updates
```

## Development Workflow

### 1. Setup Development Environment

```bash
# Clone repository
git clone https://github.com/yourusername/wildguard-ai.git
cd wildguard-ai

# Setup Python environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup backend
cd backend && npm install

# Setup frontend
cd frontend && npm install
```

### 2. Prepare Datasets

```bash
# Download and preprocess audio
cd data/audio
python3 download_audio_dataset.py
python3 preprocess_audio.py

# Download and preprocess vision
cd data/vision
python3 download_vision_dataset.py
python3 preprocess_vision.py
```

### 3. Train Models (Edge Impulse)

```bash
# Upload to Edge Impulse
python3 edge-impulse/upload_to_edge_impulse.py

# Then use Edge Impulse Studio to:
# - Design Impulse
# - Generate features
# - Train models
# - Export models
```

### 4. Deploy to Edge Device

```bash
# Transfer to Raspberry Pi
scp -r edge-device/raspberry-pi pi@raspberrypi.local:~/wildguard-ai/

# SSH and setup
ssh pi@raspberrypi.local
cd wildguard-ai/edge-device/raspberry-pi
./setup.sh

# Copy models
# Place .eim files in models/ directory

# Run detector
python3 wildlife_detector.py
```

### 5. Start Backend Services

```bash
# Using Docker Compose
docker-compose up -d

# Or manually
cd backend && npm start
cd frontend && npm start
```

## Configuration Files

### Environment Variables (`.env`)

```
# Edge Impulse
EDGE_IMPULSE_API_KEY=your_key
EDGE_IMPULSE_PROJECT_ID=your_project_id

# MQTT
MQTT_BROKER=localhost
MQTT_PORT=1883

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=wildguard

# Device
DEVICE_ID=wildguard-001
DEVICE_LOCATION=Conservation_Area_1
```

### Docker Compose Services

- **postgres**: PostgreSQL database
- **mqtt**: Mosquitto MQTT broker
- **backend**: Node.js API server
- **frontend**: React dashboard with Nginx

## Port Mapping

- **3000**: Backend API
- **80**: Frontend dashboard
- **1883**: MQTT broker
- **9001**: MQTT WebSocket
- **5432**: PostgreSQL (internal)

## Dependencies

### Python
- numpy, pandas, scikit-learn
- tensorflow, edge-impulse-linux
- opencv-python, librosa
- paho-mqtt

### Node.js
- express, cors, mqtt
- pg (PostgreSQL client)
- react, chart.js

### System
- Docker & Docker Compose
- PostgreSQL
- Mosquitto MQTT
- Nginx

## Testing

```bash
# Python tests
pytest tests/

# Backend tests
cd backend && npm test

# Frontend tests
cd frontend && npm test
```

## Deployment Targets

### Development
- Local machine
- Docker containers
- Test Raspberry Pi

### Production
- Multiple Raspberry Pi devices
- Cloud backend (AWS/Azure/GCP)
- Load-balanced frontend
- Distributed MQTT

## Security Considerations

- Change default passwords
- Use SSH keys for device access
- Enable MQTT authentication
- Use HTTPS for frontend
- Regular security updates
- Network segmentation

## Monitoring

- System logs: `journalctl -u wildguard`
- Docker logs: `docker-compose logs -f`
- MQTT monitoring: `mosquitto_sub -t wildguard/#`
- API health: `curl http://localhost:3000/health`

## Backup Strategy

- Database: Daily PostgreSQL dumps
- Models: Version control in git
- Configuration: Backup .env files
- Data: Optional S3 backup

## Support

- Documentation: `docs/` directory
- Issues: GitHub issue tracker
- Community: GitHub Discussions
- Email: Project maintainers

---

**Last Updated:** 2025-11-26

**Version:** 1.0.0
