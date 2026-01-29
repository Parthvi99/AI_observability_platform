import React from 'react';
import { useQuery } from '@tanstack/react-query';
import axios from 'axios';

const LogsViewer: React.FC = () => {
  const { data: logsData, isLoading } = useQuery({
    queryKey: ['logs'],
    queryFn: async () => {
      const response = await axios.get('/observability/logs?minutes=60&limit=50');
      return response.data;
    },
  });

  if (isLoading) {
    return <div style={{ padding: '20px', textAlign: 'center', color: '#64748b' }}>Loading logs...</div>;
  }

  if (!logsData || logsData.length === 0) {
    return <div style={{ padding: '20px', textAlign: 'center', color: '#64748b' }}>No logs available</div>;
  }

  const getLevelColor = (level: string) => {
    switch (level) {
      case 'CRITICAL':
        return '#dc2626';
      case 'ERROR':
        return '#ef4444';
      case 'WARNING':
        return '#f59e0b';
      case 'INFO':
        return '#3b82f6';
      case 'DEBUG':
        return '#64748b';
      default:
        return '#94a3b8';
    }
  };

  return (
    <div style={{ maxHeight: '600px', overflowY: 'auto' }}>
      {logsData.map((log: any, idx: number) => (
        <div
          key={idx}
          style={{
            background: '#0f172a',
            border: '1px solid #334155',
            borderRadius: '8px',
            padding: '12px',
            marginBottom: '8px',
            fontFamily: 'monospace',
            fontSize: '12px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ color: getLevelColor(log.level), fontWeight: 'bold', marginRight: '12px' }}>
              {log.level}
            </span>
            <span style={{ color: '#64748b' }}>{new Date(log.timestamp).toLocaleString()}</span>
            <span style={{ marginLeft: '12px', color: '#94a3b8' }}>
              [{log.source}]
            </span>
          </div>
          <div style={{ color: '#e2e8f0' }}>{log.message}</div>
        </div>
      ))}
    </div>
  );
};

export default LogsViewer;
