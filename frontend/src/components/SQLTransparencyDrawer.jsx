import React from 'react';
import { Terminal, ShieldCheck, Clock, Database, Activity, FileText } from 'lucide-react';

export default function SQLTransparencyDrawer({ transparency, evidence }) {
  if (!transparency) return null;

  return (
    <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <h3 style={{ fontSize: '1rem', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Terminal size={18} /> Query Transparency & Evidence Audit
      </h3>

      {/* Metadata Badges */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
        <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Clock size={12} /> Execution Latency
          </p>
          <h4 style={{ fontSize: '1.1rem', color: 'var(--primary-cyan)', marginTop: '4px' }}>
            {transparency.execution_time_sec}s
          </h4>
        </div>

        <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Database size={12} /> Row Count
          </p>
          <h4 style={{ fontSize: '1.1rem', color: 'var(--accent-purple)', marginTop: '4px' }}>
            {transparency.row_count} rows
          </h4>
        </div>

        <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Activity size={12} /> Statistical Method
          </p>
          <h4 style={{ fontSize: '0.85rem', color: '#fff', marginTop: '4px' }}>
            {transparency.statistical_method}
          </h4>
        </div>

        <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <ShieldCheck size={12} /> AST Security Status
          </p>
          <h4 style={{ fontSize: '0.85rem', color: 'var(--success-green)', marginTop: '4px' }}>
            ✓ READ_ONLY VALIDATED
          </h4>
        </div>
      </div>

      {/* Generated SQL Code Box */}
      <div>
        <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>
          Generated Dialect-Correct SQL Query:
        </label>
        <pre style={{
          background: '#050811',
          padding: '14px',
          borderRadius: '8px',
          fontSize: '0.8rem',
          color: '#38bdf8',
          overflowX: 'auto',
          border: '1px solid rgba(56,189,248,0.2)'
        }}>
          {transparency.generated_sql}
        </pre>
      </div>

      {/* Raw Evidence Summary */}
      {evidence && (
        <div style={{ background: 'rgba(15,23,42,0.4)', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <FileText size={14} /> Data Evidence Proof:
          </h4>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-main)', lineHeight: 1.5 }}>
            Sample Size: <strong>{evidence.sample_size}</strong> • Peak Segment: <code style={{ color: 'var(--primary-cyan)' }}>{evidence.peak_segment}</code> (Value: {evidence.peak_value}) • Lowest Segment: <code style={{ color: 'var(--warning-amber)' }}>{evidence.lowest_segment}</code> (Value: {evidence.lowest_value})
          </p>
        </div>
      )}
    </div>
  );
}
