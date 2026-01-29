import React, { useMemo } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface MetricsChartProps {
  data: any[];
}

const MetricsChart: React.FC<MetricsChartProps> = ({ data }) => {
  const chartData = useMemo(() => {
    if (!data || data.length === 0) return [];

    // Group by metric name and prepare chart data
    const grouped: { [key: string]: any[] } = {};
    data.forEach((metric: any) => {
      if (!grouped[metric.name]) {
        grouped[metric.name] = [];
      }
      grouped[metric.name].push({
        timestamp: new Date(metric.timestamp).getTime(),
        value: metric.value,
      });
    });

    // Take the first metric for simplicity (or you can add metric selector)
    const metricNames = Object.keys(grouped);
    if (metricNames.length === 0) return [];

    return grouped[metricNames[0]].sort((a, b) => a.timestamp - b.timestamp);
  }, [data]);

  if (!chartData || chartData.length === 0) {
    return <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>No metric data available</div>;
  }

  return (
    <div style={{ height: '400px', marginTop: '20px' }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
          <XAxis
            dataKey="timestamp"
            tickFormatter={(value) => new Date(value).toLocaleTimeString()}
            stroke="#94a3b8"
          />
          <YAxis stroke="#94a3b8" />
          <Tooltip
            contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
            labelStyle={{ color: '#e2e8f0' }}
            itemStyle={{ color: '#94a3b8' }}
            labelFormatter={(value) => new Date(value).toLocaleString()}
          />
          <Legend />
          <Line type="monotone" dataKey="value" stroke="#667eea" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default MetricsChart;
