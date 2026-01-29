import React from 'react';

interface IncidentsListProps {
  data: any[];
  detailed?: boolean;
}

const IncidentsList: React.FC<IncidentsListProps> = ({ data, detailed = false }) => {
  if (!data || data.length === 0) {
    return <div style={{ padding: '20px', textAlign: 'center', color: '#64748b' }}>No incidents found</div>;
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

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'open':
        return '#ef4444';
      case 'investigating':
        return '#f59e0b';
      case 'resolved':
        return '#10b981';
      case 'closed':
        return '#64748b';
      default:
        return '#94a3b8';
    }
  };

  return (
    <div className="incident-list">
      {data.map((incident: any) => (
        <div key={incident.id} className="incident-item">
          <h4>
            {getSeverityBadge(incident.severity)} {incident.title}
          </h4>
          <p>
            <strong>Status:</strong>{' '}
            <span style={{ color: getStatusColor(incident.status) }}>
              {incident.status.toUpperCase()}
            </span>
          </p>
          {detailed && (
            <>
              <p>{incident.description}</p>
              {incident.affected_services && incident.affected_services.length > 0 && (
                <p>
                  <strong>Affected Services:</strong> {incident.affected_services.join(', ')}
                </p>
              )}
              {incident.root_cause && (
                <p>
                  <strong>Root Cause:</strong> {incident.root_cause}
                </p>
              )}
              {incident.remediation && (
                <p>
                  <strong>Remediation:</strong> {incident.remediation}
                </p>
              )}
            </>
          )}
          <p style={{ fontSize: '11px', marginTop: '8px' }}>
            Created: {new Date(incident.created_at).toLocaleString()}
          </p>
        </div>
      ))}
    </div>
  );
};

export default IncidentsList;
