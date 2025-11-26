const express = require('express');
const cors = require('cors');
const mqtt = require('mqtt');
const { Pool } = require('pg');
require('dotenv').config();

const app = express();
const PORT = process.env.API_PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Database connection
const pool = new Pool({
  host: process.env.DB_HOST,
  port: process.env.DB_PORT,
  database: process.env.DB_NAME,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
});

// MQTT connection
const mqttClient = mqtt.connect(`mqtt://${process.env.MQTT_BROKER}:${process.env.MQTT_PORT}`, {
  username: process.env.MQTT_USERNAME,
  password: process.env.MQTT_PASSWORD,
});

mqttClient.on('connect', () => {
  console.log('✅ Connected to MQTT broker');
  mqttClient.subscribe('wildguard/+/alerts', (err) => {
    if (!err) {
      console.log('📡 Subscribed to wildguard alerts');
    }
  });
});

mqttClient.on('message', async (topic, message) => {
  try {
    const alert = JSON.parse(message.toString());
    console.log('🚨 Alert received:', alert);
    
    // Store alert in database
    await storeAlert(alert);
    
    // Broadcast to connected WebSocket clients (if implemented)
    // io.emit('new-alert', alert);
  } catch (error) {
    console.error('Error processing MQTT message:', error);
  }
});

// Store alert in database
async function storeAlert(alert) {
  const query = `
    INSERT INTO alerts (device_id, detection_type, detection_class, confidence, location, timestamp, data)
    VALUES ($1, $2, $3, $4, $5, $6, $7)
    RETURNING id
  `;
  
  const detection = alert.detection;
  const detectionType = detection.type;
  const detectionClass = detection.class || (detection.detections && detection.detections[0]?.class);
  const confidence = detection.confidence || (detection.detections && detection.detections[0]?.confidence);
  
  const values = [
    alert.device_id,
    detectionType,
    detectionClass,
    confidence,
    alert.location,
    detection.timestamp,
    JSON.stringify(detection)
  ];
  
  try {
    const result = await pool.query(query, values);
    console.log(`✅ Alert stored with ID: ${result.rows[0].id}`);
  } catch (error) {
    console.error('Error storing alert:', error);
  }
}

// Routes

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

// Get all alerts
app.get('/api/alerts', async (req, res) => {
  try {
    const { limit = 100, offset = 0, device_id, type } = req.query;
    
    let query = 'SELECT * FROM alerts WHERE 1=1';
    const params = [];
    let paramCount = 1;
    
    if (device_id) {
      query += ` AND device_id = $${paramCount}`;
      params.push(device_id);
      paramCount++;
    }
    
    if (type) {
      query += ` AND detection_type = $${paramCount}`;
      params.push(type);
      paramCount++;
    }
    
    query += ` ORDER BY timestamp DESC LIMIT $${paramCount} OFFSET $${paramCount + 1}`;
    params.push(limit, offset);
    
    const result = await pool.query(query, params);
    res.json({
      alerts: result.rows,
      total: result.rowCount
    });
  } catch (error) {
    console.error('Error fetching alerts:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Get alert by ID
app.get('/api/alerts/:id', async (req, res) => {
  try {
    const { id } = req.params;
    const result = await pool.query('SELECT * FROM alerts WHERE id = $1', [id]);
    
    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'Alert not found' });
    }
    
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error fetching alert:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Get statistics
app.get('/api/stats', async (req, res) => {
  try {
    const { period = '24h' } = req.query;
    
    // Calculate time range
    const now = new Date();
    let startTime = new Date();
    
    switch (period) {
      case '1h':
        startTime.setHours(now.getHours() - 1);
        break;
      case '24h':
        startTime.setHours(now.getHours() - 24);
        break;
      case '7d':
        startTime.setDate(now.getDate() - 7);
        break;
      case '30d':
        startTime.setDate(now.getDate() - 30);
        break;
      default:
        startTime.setHours(now.getHours() - 24);
    }
    
    // Get statistics
    const totalQuery = 'SELECT COUNT(*) as total FROM alerts WHERE timestamp >= $1';
    const byTypeQuery = 'SELECT detection_type, COUNT(*) as count FROM alerts WHERE timestamp >= $1 GROUP BY detection_type';
    const byClassQuery = 'SELECT detection_class, COUNT(*) as count FROM alerts WHERE timestamp >= $1 GROUP BY detection_class ORDER BY count DESC LIMIT 10';
    const byDeviceQuery = 'SELECT device_id, COUNT(*) as count FROM alerts WHERE timestamp >= $1 GROUP BY device_id';
    
    const [total, byType, byClass, byDevice] = await Promise.all([
      pool.query(totalQuery, [startTime]),
      pool.query(byTypeQuery, [startTime]),
      pool.query(byClassQuery, [startTime]),
      pool.query(byDeviceQuery, [startTime])
    ]);
    
    res.json({
      period,
      total: parseInt(total.rows[0].total),
      by_type: byType.rows,
      by_class: byClass.rows,
      by_device: byDevice.rows
    });
  } catch (error) {
    console.error('Error fetching statistics:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Get devices
app.get('/api/devices', async (req, res) => {
  try {
    const query = `
      SELECT 
        device_id,
        MAX(timestamp) as last_seen,
        COUNT(*) as alert_count
      FROM alerts
      GROUP BY device_id
      ORDER BY last_seen DESC
    `;
    
    const result = await pool.query(query);
    res.json({ devices: result.rows });
  } catch (error) {
    console.error('Error fetching devices:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Initialize database
async function initDatabase() {
  const createTableQuery = `
    CREATE TABLE IF NOT EXISTS alerts (
      id SERIAL PRIMARY KEY,
      device_id VARCHAR(255) NOT NULL,
      detection_type VARCHAR(50) NOT NULL,
      detection_class VARCHAR(100) NOT NULL,
      confidence FLOAT,
      location VARCHAR(255),
      timestamp TIMESTAMP NOT NULL,
      data JSONB,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    CREATE INDEX IF NOT EXISTS idx_alerts_device_id ON alerts(device_id);
    CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp);
    CREATE INDEX IF NOT EXISTS idx_alerts_detection_class ON alerts(detection_class);
  `;
  
  try {
    await pool.query(createTableQuery);
    console.log('✅ Database initialized');
  } catch (error) {
    console.error('Error initializing database:', error);
  }
}

// Start server
app.listen(PORT, async () => {
  console.log('=' .repeat(60));
  console.log('🐾 WildGuard AI Backend Server');
  console.log('=' .repeat(60));
  console.log(`🚀 Server running on port ${PORT}`);
  console.log(`📊 API: http://localhost:${PORT}/api`);
  
  await initDatabase();
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('⏹️  SIGTERM received, shutting down gracefully');
  mqttClient.end();
  pool.end();
  process.exit(0);
});
