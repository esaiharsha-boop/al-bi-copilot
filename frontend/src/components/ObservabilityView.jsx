import React, { useState, useEffect } from 'react';
import { Activity, Clock, Database, Terminal } from 'lucide-react';
import { fetchObservabilityLogs } from '../api/client';

export default function ObservabilityView() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchObservabilityLogs()
      .then(res => setLogs(res.logs || []))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h2 style={{ fontSize: '1.2rem', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Activity size={22} /> Observability Telemetry & Security Audit Logs
        </h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          Real-time query execution telemetry logging NL questions, validated SQL, latency, row counts, statistical methods, and security status.
        </p>
      </div>

      <div className="glass-panel" style={{ padding: '24px' }}>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                <th style={{ padding: '12px' }}>Timestamp</th>
                <th style={{ padding: '12px' }}>Question</th>
                <th style={{ padding: '12px' }}>Latency</th>
                <th style={{ padding: '12px' }}>Rows</th>
                <th style={{ padding: '12px' }}>Statistical Method</th>
                <th style={{ padding: '12px' }}>Chart</th>
                <th style={{ padding: '12px' }}>Status</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log, idx) => (
                <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                  <td style={{ padding: '12px', color: 'var(--text-dim)' }}>{log.timestamp}</td>
                  <td style={{ padding: '12px', fontWeight: 500 }}>{log.user_question}</td>
                  <td style={{ padding: '12px', color: 'var(--primary-cyan)' }}>{log.execution_time_sec}s</td>
                  <td style={{ padding: '12px' }}>{log.row_count}</td>
                  <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{log.statistical_method}</td>
                  <td style={{ padding: '12px', color: 'var(--accent-purple)' }}>{log.chart_type}</td>
                  <td style={{ padding: '12px' }}>
                    <span className={log.status === 'SUCCESS' ? 'badge badge-approved' : 'badge badge-error'}>
                      {log.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
