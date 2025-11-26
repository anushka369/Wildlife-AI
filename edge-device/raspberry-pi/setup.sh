#!/bin/bash
# Setup script for Raspberry Pi deployment

echo "======================================"
echo "WildGuard AI - Raspberry Pi Setup"
echo "======================================"

# Update system
echo "📦 Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install system dependencies
echo "📦 Installing system dependencies..."
sudo apt-get install -y \
    python3-pip \
    python3-dev \
    libatlas-base-dev \
    libportaudio2 \
    libportaudiocpp0 \
    portaudio19-dev \
    libhdf5-dev \
    libhdf5-serial-dev \
    libharfbuzz0b \
    libwebp6 \
    libjasper1 \
    libilmbase23 \
    libopenexr23 \
    libgstreamer1.0-0 \
    libavcodec58 \
    libavformat58 \
    libswscale5 \
    libqtgui4 \
    libqt4-test

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
pip3 install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p models
mkdir -p logs
mkdir -p data/captures

# Download Edge Impulse models
echo "📥 Download your Edge Impulse models:"
echo "   1. Go to your Edge Impulse project"
echo "   2. Navigate to Deployment"
echo "   3. Select 'Linux (ARM64)' or 'Linux (ARMv7)'"
echo "   4. Download the .eim file"
echo "   5. Copy to the 'models/' directory"
echo ""
echo "   Example:"
echo "   scp your-model.eim pi@raspberrypi.local:~/wildguard-ai/edge-device/raspberry-pi/models/"

# Setup environment
echo "⚙️  Setting up environment..."
if [ ! -f .env ]; then
    cp ../../.env.example .env
    echo "✅ Created .env file - please configure it"
fi

# Enable camera
echo "📷 Enabling camera..."
sudo raspi-config nonint do_camera 0

# Setup systemd service (optional)
echo "🔧 Would you like to setup WildGuard as a system service? (y/n)"
read -r setup_service

if [ "$setup_service" = "y" ]; then
    sudo cp wildguard.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable wildguard.service
    echo "✅ Service installed. Start with: sudo systemctl start wildguard"
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Configure .env file with your settings"
echo "2. Download and place Edge Impulse models in models/"
echo "3. Run: python3 wildlife_detector.py"
echo ""
