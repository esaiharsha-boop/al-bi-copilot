import React, { useState, useEffect } from 'react';
import { Database, Tag, Layers, CheckCircle } from 'lucide-react';
import { fetchSemanticCatalog } from '../api/client';

export default function SemanticCatalogView() {
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSemanticCatalog()
      .then(res => {
        setMetrics(res.metrics || []);
      })
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h2 style={{ fontSize: '1.2rem', color: 'var(--primary-cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Database size={22} /> Semantic Layer Metric Catalog & Term Mappings
        </h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          Standardized business logic layer mapping natural language terminology to SQL CTE definitions.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '20px' }}>
        {metrics.map((m) => (
          <div key={m.name} className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <h3 style={{ fontSize: '1.1rem', color: '#fff' }}>{m.display_name}</h3>
                <span className="badge badge-approved"><code>{m.name}</code></span>
              </div>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '16px', lineHeight: 1.5 }}>
                {m.description}
              </p>

              <div style={{ marginBottom: '12px' }}>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block', marginBottom: '4px' }}>
                  Mapped Business Term Aliases:
                </label>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {m.aliases.map((alias, idx) => (
                    <span key={idx} className="chip-suggestion" style={{ fontSize: '0.75rem', padding: '4px 10px' }}>
                      {alias}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div style={{ paddingTop: '12px', borderTop: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', color: 'var(--text-dim)' }}>
              <span>Source Tables: <code>{m.source_tables.join(', ')}</code></span>
              <span>Aggregation: <strong style={{ color: 'var(--primary-cyan)' }}>{m.default_aggregation}</strong></span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
