import React from 'react';
import { BarChart3, MessageSquare, Database, ShieldCheck, Activity, Award } from 'lucide-react';

export default function Header({ activeTab, setActiveTab }) {
  return (
    <header className="glass-panel" style={{ margin: '20px', padding: '16px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ background: 'linear-gradient(135deg, #38bdf8, #3b82f6)', padding: '10px', borderRadius: '12px', display: 'flex' }}>
          <BarChart3 size={24} color="#fff" />
        </div>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: 700, background: 'linear-gradient(90deg, #38bdf8, #c084fc)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            AI BI Copilot
          </h1>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Autonomous Business Intelligence • Semantic SQL • Statistical Analysis • Plotly Visualization
          </p>
        </div>
      </div>

      <nav style={{ display: 'flex', gap: '8px' }}>
        {[
          { id: 'chat', label: 'NL Copilot Chat', icon: MessageSquare },
          { id: 'semantic', label: 'Semantic Catalog', icon: Database },
          { id: 'benchmark', label: '100Q Benchmark', icon: Award },
          { id: 'observability', label: 'Telemetry & Logs', icon: Activity },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={isActive ? 'btn-glow' : 'btn-secondary'}
              style={{ fontSize: '0.85rem', padding: '8px 14px' }}
            >
              <Icon size={16} />
              {tab.label}
            </button>
          );
        })}
      </nav>
    </header>
  );
}
