import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import axios from 'axios';
import SystemHealth from './components/SystemHealth';
import MetricsChart from './components/MetricsChart';
import AnomaliesList from './components/AnomaliesList';
import IncidentsList from './components/IncidentsList';
import LogsViewer from './components/LogsViewer';

const API_BASE = '/observability';

const App: React.FC = () => {
  const [activeView, setActiveView] = useState<'overview' | 'metrics' | 'logs' | 'incidents'>('overview');

  const { data: healthData, isLoading: healthLoading } = useQuery({
    queryKey: ['health'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE}/health`);
      return response.data;
    },
  });

  const { data: anomaliesData } = useQuery({
    queryKey: ['anomalies'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE}/anomalies?minutes=60&limit=10`);
      return response.data;
    },
  });

  const { data: incidentsData } = useQuery({
    queryKey: ['incidents'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE}/incidents?limit=10`);
      return response.data;
    },
  });

  const { data: metricsData } = useQuery({
    queryKey: ['metrics'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE}/metrics?minutes=60&limit=1000`);
      return response.data;
    },
  });

  const runAnalysis = async () => {
    try {
      await axios.post(`${API_BASE}/analysis/run`);
      alert('AI analysis triggered successfully!');
    } catch (error) {
      alert('Failed to trigger analysis');
    }
  };

  if (healthLoading) {
    return <div className="loading">Loading observability platform...</div>;
  }

  return (
    <div className="container">
      <div className="header">
        <h1>🤖 AI Observability Platform</h1>
        <p>Infrastructure monitoring with intelligent anomaly detection and predictive alerting</p>
      </div>

      <div className="nav">
        <button
          className={`nav-button ${activeView === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveView('overview')}
        >
          Overview
        </button>
        <button
          className={`nav-button ${activeView === 'metrics' ? 'active' : ''}`}
          onClick={() => setActiveView('metrics')}
        >
          Metrics
        </button>
        <button
          className={`nav-button ${activeView === 'logs' ? 'active' : ''}`}
          onClick={() => setActiveView('logs')}
        >
          Logs
        </button>
        <button
          className={`nav-button ${activeView === 'incidents' ? 'active' : ''}`}
          onClick={() => setActiveView('incidents')}
        >
          Incidents
        </button>
        <button className="refresh-button" onClick={runAnalysis} style={{ marginLeft: 'auto' }}>
          🔄 Run AI Analysis
        </button>
      </div>

      {activeView === 'overview' && (
        <>
          <div className="dashboard-grid">
            <SystemHealth data={healthData} />
            
            <div className="card">
              <h2>Active Anomalies</h2>
              <div className="stat-value" style={{ color: '#ef4444' }}>
                {healthData?.active_anomalies || 0}
              </div>
              <div className="stat-label">Detected in last hour</div>
            </div>

            <div className="card">
              <h2>Open Incidents</h2>
              <div className="stat-value" style={{ color: '#f59e0b' }}>
                {healthData?.active_incidents || 0}
              </div>
              <div className="stat-label">Requiring attention</div>
            </div>

            <div className="card">
              <h2>Risk Score</h2>
              <div
                className="stat-value"
                style={{
                  color:
                    (healthData?.risk_score || 0) > 0.7
                      ? '#ef4444'
                      : (healthData?.risk_score || 0) > 0.4
                      ? '#f59e0b'
                      : '#10b981',
                }}
              >
                {((healthData?.risk_score || 0) * 100).toFixed(0)}%
              </div>
              <div className="stat-label">Overall system risk</div>
            </div>
          </div>

          <div className="dashboard-grid">
            <div className="card" style={{ gridColumn: 'span 2' }}>
              <h2>Recent Anomalies</h2>
              <AnomaliesList data={anomaliesData} />
            </div>

            <div className="card">
              <h2>Active Incidents</h2>
              <IncidentsList data={incidentsData} />
            </div>
          </div>

          {healthData?.recommendations && healthData.recommendations.length > 0 && (
            <div className="card">
              <h2>💡 Recommendations</h2>
              <ul style={{ listStyle: 'none', padding: 0 }}>
                {healthData.recommendations.map((rec: string, idx: number) => (
                  <li key={idx} style={{ padding: '8px 0', color: '#94a3b8' }}>
                    • {rec}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}

      {activeView === 'metrics' && (
        <div className="card">
          <h2>Metrics Over Time</h2>
          <MetricsChart data={metricsData} />
        </div>
      )}

      {activeView === 'logs' && (
        <div className="card">
          <h2>Recent Logs</h2>
          <LogsViewer />
        </div>
      )}

      {activeView === 'incidents' && (
        <div className="card">
          <h2>Incident Management</h2>
          <IncidentsList data={incidentsData} detailed={true} />
        </div>
      )}
    </div>
  );
};

export default App;
