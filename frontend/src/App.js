import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Chart as ChartJS, ArcElement, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Pie, Bar } from 'react-chartjs-2';
import { formatDistanceToNow } from 'date-fns';
import './App.css';

ChartJS.register(ArcElement, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:3000';

function App() {
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [devices, setDevices] = useState([]);
  const [period, setPeriod] = useState('24h');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000); // Refresh every 10 seconds
    return () => clearInterval(interval);
  }, [period]);

  const fetchData = async () => {
    try {
      const [alertsRes, statsRes, devicesRes] = await Promise.all([
        axios.get(`${API_URL}/api/alerts?limit=50`),
        axios.get(`${API_URL}/api/stats?period=${period}`),
        axios.get(`${API_URL}/api/devices`)
      ]);

      setAlerts(alertsRes.data.alerts);
      setStats(statsRes.data);
      setDevices(devicesRes.data.devices);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setLoading(false);
    }
  };

  const getDetectionIcon = (type) => {
    return type === 'audio' ? '🔊' : '📷';
  };

  const getThreatLevel = (detectionClass) => {
    const threats = ['gunshot', 'vehicle', 'chainsaw', 'human'];
    return threats.some(t => detectionClass.toLowerCase().includes(t)) ? 'high' : 'low';
  };

  // Prepare chart data
  const typeChartData = stats ? {
    labels: stats.by_type.map(item => item.detection_type),
    datasets: [{
      data: stats.by_type.map(item => item.count),
      backgroundColor: ['#4CAF50', '#2196F3'],
    }]
  } : null;

  const classChartData = stats ? {
    labels: stats.by_class.map(item => item.detection_class),
    datasets: [{
      label: 'Detections',
      data: stats.by_class.map(item => item.count),
      backgroundColor: '#4CAF50',
    }]
  } : null;

  if (loading) {
    return (
      <div className="App">
        <div className="loading">Loading WildGuard AI Dashboard...</div>
      </div>
    );
  }

  return (
    <div className="App">
      <header className="header">
        <h1>🐾 WildGuard AI</h1>
        <p>Wildlife Conservation Monitoring Dashboard</p>
      </header>

      <div className="container">
        {/* Statistics Overview */}
        <section className="stats-section">
          <div className="period-selector">
            <button onClick={() => setPeriod('1h')} className={period === '1h' ? 'active' : ''}>1 Hour</button>
            <button onClick={() => setPeriod('24h')} className={period === '24h' ? 'active' : ''}>24 Hours</button>
            <button onClick={() => setPeriod('7d')} className={period === '7d' ? 'active' : ''}>7 Days</button>
            <button onClick={() => setPeriod('30d')} className={period === '30d' ? 'active' : ''}>30 Days</button>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <h3>Total Detections</h3>
              <div className="stat-value">{stats?.total || 0}</div>
            </div>
            <div className="stat-card">
              <h3>Active Devices</h3>
              <div className="stat-value">{devices.length}</div>
            </div>
            <div className="stat-card">
              <h3>Audio Detections</h3>
              <div className="stat-value">
                {stats?.by_type.find(t => t.detection_type === 'audio')?.count || 0}
              </div>
            </div>
            <div className="stat-card">
              <h3>Vision Detections</h3>
              <div className="stat-value">
                {stats?.by_type.find(t => t.detection_type === 'vision')?.count || 0}
              </div>
            </div>
          </div>
        </section>

        {/* Charts */}
        <section className="charts-section">
          <div className="chart-container">
            <h3>Detection Types</h3>
            {typeChartData && <Pie data={typeChartData} />}
          </div>
          <div className="chart-container">
            <h3>Top Species Detected</h3>
            {classChartData && <Bar data={classChartData} options={{ indexAxis: 'y' }} />}
          </div>
        </section>

        {/* Recent Alerts */}
        <section className="alerts-section">
          <h2>Recent Alerts</h2>
          <div className="alerts-list">
            {alerts.length === 0 ? (
              <div className="no-alerts">No alerts in the selected period</div>
            ) : (
              alerts.map(alert => (
                <div key={alert.id} className={`alert-card ${getThreatLevel(alert.detection_class)}`}>
                  <div className="alert-icon">{getDetectionIcon(alert.detection_type)}</div>
                  <div className="alert-content">
                    <div className="alert-header">
                      <span className="alert-class">{alert.detection_class}</span>
                      <span className="alert-confidence">{(alert.confidence * 100).toFixed(1)}%</span>
                    </div>
                    <div className="alert-details">
                      <span>📍 {alert.location}</span>
                      <span>🔧 {alert.device_id}</span>
                      <span>🕐 {formatDistanceToNow(new Date(alert.timestamp), { addSuffix: true })}</span>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>

        {/* Devices */}
        <section className="devices-section">
          <h2>Active Devices</h2>
          <div className="devices-grid">
            {devices.map(device => (
              <div key={device.device_id} className="device-card">
                <h4>{device.device_id}</h4>
                <p>Alerts: {device.alert_count}</p>
                <p className="device-status">
                  Last seen: {formatDistanceToNow(new Date(device.last_seen), { addSuffix: true })}
                </p>
              </div>
            ))}
          </div>
        </section>
      </div>

      <footer className="footer">
        <p>WildGuard AI - Protecting Wildlife with Edge Intelligence</p>
      </footer>
    </div>
  );
}

export default App;
