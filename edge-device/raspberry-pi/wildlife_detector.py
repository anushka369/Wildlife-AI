#!/usr/bin/env python3
"""
WildGuard AI - Raspberry Pi Edge Device Implementation
Runs audio and vision ML models for wildlife detection
"""

import os
import sys
import time
import json
import cv2
import numpy as np
import sounddevice as sd
import soundfile as sf
from datetime import datetime
from pathlib import Path
import paho.mqtt.client as mqtt
from edge_impulse_linux.image import ImageImpulseRunner
from edge_impulse_linux.audio import AudioImpulseRunner


# Configuration
AUDIO_MODEL_PATH = os.getenv('AUDIO_MODEL_PATH', 'models/audio-model.eim')
VISION_MODEL_PATH = os.getenv('VISION_MODEL_PATH', 'models/vision-model.eim')
DEVICE_ID = os.getenv('DEVICE_ID', 'wildguard-001')
MQTT_BROKER = os.getenv('MQTT_BROKER', 'localhost')
MQTT_PORT = int(os.getenv('MQTT_PORT', 1883))
CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', 0))
AUDIO_SAMPLE_RATE = 16000
AUDIO_DURATION = 3  # seconds
DETECTION_THRESHOLD = 0.7
ALERT_COOLDOWN = 60  # seconds between alerts


class WildGuardDetector:
    """Main detector class"""
    
    def __init__(self):
        self.device_id = DEVICE_ID
        self.last_alert_time = {}
        self.detection_count = {}
        
        # Initialize MQTT
        self.mqtt_client = mqtt.Client(client_id=self.device_id)
        self.mqtt_client.on_connect = self.on_mqtt_connect
        self.mqtt_client.on_disconnect = self.on_mqtt_disconnect
        
        # Initialize models
        self.audio_runner = None
        self.vision_runner = None
        
        # Initialize camera
        self.camera = None
        
        print(f"🚀 WildGuard AI Detector initialized: {self.device_id}")
    
    def on_mqtt_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            print(f"✅ Connected to MQTT broker: {MQTT_BROKER}")
        else:
            print(f"❌ MQTT connection failed with code: {rc}")
    
    def on_mqtt_disconnect(self, client, userdata, rc):
        """MQTT disconnection callback"""
        print(f"⚠️  Disconnected from MQTT broker")
    
    def connect_mqtt(self):
        """Connect to MQTT broker"""
        try:
            self.mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.mqtt_client.loop_start()
            return True
        except Exception as e:
            print(f"❌ MQTT connection error: {e}")
            return False
    
    def load_models(self):
        """Load Edge Impulse models"""
        print("\n📦 Loading ML models...")
        
        # Load audio model
        if os.path.exists(AUDIO_MODEL_PATH):
            try:
                self.audio_runner = AudioImpulseRunner(AUDIO_MODEL_PATH)
                model_info = self.audio_runner.init()
                print(f"✅ Audio model loaded: {model_info['project']['name']}")
            except Exception as e:
                print(f"❌ Error loading audio model: {e}")
        else:
            print(f"⚠️  Audio model not found: {AUDIO_MODEL_PATH}")
        
        # Load vision model
        if os.path.exists(VISION_MODEL_PATH):
            try:
                self.vision_runner = ImageImpulseRunner(VISION_MODEL_PATH)
                model_info = self.vision_runner.init()
                print(f"✅ Vision model loaded: {model_info['project']['name']}")
            except Exception as e:
                print(f"❌ Error loading vision model: {e}")
        else:
            print(f"⚠️  Vision model not found: {VISION_MODEL_PATH}")
    
    def init_camera(self):
        """Initialize camera"""
        try:
            self.camera = cv2.VideoCapture(CAMERA_INDEX)
            if self.camera.isOpened():
                print(f"✅ Camera initialized: index {CAMERA_INDEX}")
                return True
            else:
                print(f"❌ Failed to open camera: index {CAMERA_INDEX}")
                return False
        except Exception as e:
            print(f"❌ Camera initialization error: {e}")
            return False
    
    def capture_audio(self, duration=AUDIO_DURATION):
        """Capture audio from microphone"""
        try:
            audio = sd.rec(
                int(duration * AUDIO_SAMPLE_RATE),
                samplerate=AUDIO_SAMPLE_RATE,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            return audio.flatten()
        except Exception as e:
            print(f"❌ Audio capture error: {e}")
            return None
    
    def capture_image(self):
        """Capture image from camera"""
        if not self.camera or not self.camera.isOpened():
            return None
        
        try:
            ret, frame = self.camera.read()
            if ret:
                return frame
            return None
        except Exception as e:
            print(f"❌ Image capture error: {e}")
            return None
    
    def process_audio(self, audio_data):
        """Process audio with ML model"""
        if not self.audio_runner:
            return None
        
        try:
            # Run inference
            result = self.audio_runner.classify(audio_data)
            
            # Get top prediction
            if result and 'result' in result:
                classifications = result['result']['classification']
                top_class = max(classifications, key=classifications.get)
                confidence = classifications[top_class]
                
                if confidence > DETECTION_THRESHOLD:
                    return {
                        'type': 'audio',
                        'class': top_class,
                        'confidence': confidence,
                        'timestamp': datetime.now().isoformat()
                    }
            
            return None
        except Exception as e:
            print(f"❌ Audio processing error: {e}")
            return None
    
    def process_image(self, image):
        """Process image with ML model"""
        if not self.vision_runner:
            return None
        
        try:
            # Resize image to model input size
            features, cropped = self.vision_runner.get_features_from_image(image)
            
            # Run inference
            result = self.vision_runner.classify(features)
            
            # Parse results
            detections = []
            if result and 'result' in result:
                if 'classification' in result['result']:
                    # Classification model
                    classifications = result['result']['classification']
                    top_class = max(classifications, key=classifications.get)
                    confidence = classifications[top_class]
                    
                    if confidence > DETECTION_THRESHOLD:
                        detections.append({
                            'class': top_class,
                            'confidence': confidence
                        })
                
                elif 'bounding_boxes' in result['result']:
                    # Object detection model
                    for bbox in result['result']['bounding_boxes']:
                        if bbox['value'] > DETECTION_THRESHOLD:
                            detections.append({
                                'class': bbox['label'],
                                'confidence': bbox['value'],
                                'bbox': {
                                    'x': bbox['x'],
                                    'y': bbox['y'],
                                    'width': bbox['width'],
                                    'height': bbox['height']
                                }
                            })
            
            if detections:
                return {
                    'type': 'vision',
                    'detections': detections,
                    'timestamp': datetime.now().isoformat()
                }
            
            return None
        except Exception as e:
            print(f"❌ Image processing error: {e}")
            return None
    
    def send_alert(self, detection):
        """Send detection alert via MQTT"""
        try:
            # Check cooldown
            detection_class = detection.get('class') or detection.get('detections', [{}])[0].get('class')
            current_time = time.time()
            
            if detection_class in self.last_alert_time:
                if current_time - self.last_alert_time[detection_class] < ALERT_COOLDOWN:
                    return  # Skip alert due to cooldown
            
            # Update alert time
            self.last_alert_time[detection_class] = current_time
            
            # Prepare alert message
            alert = {
                'device_id': self.device_id,
                'detection': detection,
                'location': os.getenv('DEVICE_LOCATION', 'Unknown')
            }
            
            # Publish to MQTT
            topic = f"wildguard/{self.device_id}/alerts"
            self.mqtt_client.publish(topic, json.dumps(alert))
            
            print(f"🚨 Alert sent: {detection_class}")
            
            # Update detection count
            self.detection_count[detection_class] = self.detection_count.get(detection_class, 0) + 1
            
        except Exception as e:
            print(f"❌ Alert sending error: {e}")
    
    def run(self):
        """Main detection loop"""
        print("\n" + "=" * 60)
        print("🐾 WildGuard AI - Starting Detection")
        print("=" * 60)
        
        # Connect MQTT
        if not self.connect_mqtt():
            print("⚠️  Running without MQTT connection")
        
        # Load models
        self.load_models()
        
        # Initialize camera
        self.init_camera()
        
        print("\n✅ System ready! Press Ctrl+C to stop.\n")
        
        try:
            while True:
                # Process audio
                if self.audio_runner:
                    print("🎤 Capturing audio...")
                    audio_data = self.capture_audio()
                    if audio_data is not None:
                        detection = self.process_audio(audio_data)
                        if detection:
                            print(f"🔊 Audio detection: {detection['class']} ({detection['confidence']:.2f})")
                            self.send_alert(detection)
                
                # Process vision
                if self.vision_runner and self.camera:
                    print("📷 Capturing image...")
                    image = self.capture_image()
                    if image is not None:
                        detection = self.process_image(image)
                        if detection:
                            for det in detection['detections']:
                                print(f"👁️  Vision detection: {det['class']} ({det['confidence']:.2f})")
                            self.send_alert(detection)
                
                # Small delay
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping detector...")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        print("\n🧹 Cleaning up...")
        
        if self.camera:
            self.camera.release()
        
        if self.mqtt_client:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
        
        print("✅ Cleanup complete")
        print("\n📊 Detection Summary:")
        for cls, count in self.detection_count.items():
            print(f"  {cls}: {count} detections")


def main():
    """Main entry point"""
    detector = WildGuardDetector()
    detector.run()


if __name__ == "__main__":
    main()
