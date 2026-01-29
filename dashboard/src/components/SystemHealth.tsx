import React from 'react';

interface SystemHealthProps {
  data: any;
}

const SystemHealth: React.FC<SystemHealthProps> = ({ data }) => {
  if (!data) return null;

  const getStatusClass = (status: string) => {
    switch (status.toLowerCase()) {
      case 'healthy':
        return 'status-healthy';
      case 'degraded':
        return 'status-degraded';
      case 'critical':
        return 'status-critical';
      default:
        return '';
    }
  };

  return (
    <div className="card">
      <h2>System Health</h2>
      <div style={{ display: 'flex', alignItems: 'center', marginTop: '16px' }}>
        <span className={`status-indicator ${getStatusClass(data.status)}`}></span>
        <span
          className="stat-value"
          style={{
            fontSize: '24px',
            color:
              data.status === 'healthy'
                ? '#10b981'
                : data.status === 'degraded'
                ? '#f59e0b'
                : '#ef4444',
          }}
        >
          {data.status.toUpperCase()}
        </span>
      </div>
      <div className="stat-label" style={{ marginTop: '12px' }}>
        Last updated: {new Date(data.timestamp).toLocaleTimeString()}
      </div>
    </div>
  );
};

export default SystemHealth;
