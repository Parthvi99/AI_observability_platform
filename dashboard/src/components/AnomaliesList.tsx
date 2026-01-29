import React from 'react';

interface AnomaliesListProps {
  data: any[];
}

const AnomaliesList: React.FC<AnomaliesListProps> = ({ data }) => {
  if (!data || data.length === 0) {
    return <div style={{ padding: '20px', textAlign: 'center', color: '#64748b' }}>No anomalies detected</div>;
  }

  const getSeverityBadge = (severity: number) => {
    if (severity >= 0.7) {
      return <span className="severity-badge severity-high">High</span>;
    } else if (severity >= 0.4) {
      return <span className="severity-badge severity-medium">Medium</span>;
    } else {
      return <span className="severity-badge severity-low">Low</span>;
    }
  };

  return (
    <div className="anomaly-list">
      {data.map((anomaly: any) => (
        <div key={anomaly.id} className="anomaly-item">
          <h4>
            {getSeverityBadge(anomaly.severity)} {anomaly.type}
          </h4>
          <p><strong>Source:</strong> {anomaly.source}</p>
          {anomaly.metric_name && <p><strong>Metric:</strong> {anomaly.metric_name}</p>}
          <p>{anomaly.description}</p>
          <p style={{ fontSize: '11px', marginTop: '8px' }}>
            {new Date(anomaly.timestamp).toLocaleString()}
          </p>
        </div>
      ))}
    </div>
  );
};

export default AnomaliesList;
