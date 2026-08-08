import React, { useState } from 'react';
import { Send, Bot, User, Sparkles, TrendingDown, Target, Lightbulb, CheckCircle2, ChevronRight } from 'lucide-react';
import PlotlyViewer from './PlotlyViewer';
import SQLTransparencyDrawer from './SQLTransparencyDrawer';
import { askCopilotQuery } from '../api/client';

const SUGGESTION_QUESTIONS = [
  "Why did revenue fall last month?",
  "Which customer segment is growing fastest?",
  "Compare retention between India and the US.",
  "Which products have declining margins?",
  "What is our monthly recurring revenue (MRR) by plan type?"
];

export default function CopilotChatView() {
  const [questionInput, setQuestionInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [activeResult, setActiveResult] = useState(null);
  const [previousContext, setPreviousContext] = useState(null);
  const [activeTab, setActiveTab] = useState('insights'); // insights, sql, table

  const handleSubmit = async (qText) => {
    const textToSubmit = qText || questionInput;
    if (!textToSubmit.trim()) return;

    setLoading(true);
    try {
      const result = await askCopilotQuery(textToSubmit, 'default_session', previousContext);
      setActiveResult(result);
      
      if (result.intent) {
        setPreviousContext({
          previous_metric: result.intent.metric_name,
          previous_filters: result.intent.applied_filters
        });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Top Search Card */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h2 style={{ fontSize: '1.1rem', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary-cyan)' }}>
          <Sparkles size={18} /> Ask Business Intelligence Copilot
        </h2>

        <div style={{ display: 'flex', gap: '12px', marginBottom: '16px' }}>
          <input
            type="text"
            value={questionInput}
            onChange={(e) => setQuestionInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
            placeholder="Ask anything (e.g., 'Why did revenue fall last month?', 'Compare retention between India and US')..."
            style={{
              flex: 1,
              background: 'rgba(15,23,42,0.6)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '12px 16px',
              color: '#fff',
              fontFamily: 'var(--font-sans)',
              fontSize: '0.95rem'
            }}
          />
          <button onClick={() => handleSubmit()} disabled={loading} className="btn-glow">
            <Send size={16} /> {loading ? 'Analyzing...' : 'Ask Copilot'}
          </button>
        </div>

        {/* Suggestion Chips */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Quick Prompts:</span>
          {SUGGESTION_QUESTIONS.map((sq, idx) => (
            <button key={idx} onClick={() => { setQuestionInput(sq); handleSubmit(sq); }} className="chip-suggestion">
              {sq}
            </button>
          ))}
        </div>
      </div>

      {/* Main Analysis Result Canvas */}
      {activeResult ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Answer Navigation Tabs */}
          <div style={{ display: 'flex', gap: '12px', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
            <button
              onClick={() => setActiveTab('insights')}
              className={activeTab === 'insights' ? 'btn-glow' : 'btn-secondary'}
              style={{ fontSize: '0.85rem' }}
            >
              <Lightbulb size={16} /> Executive Insights & Visualization
            </button>

            <button
              onClick={() => setActiveTab('sql')}
              className={activeTab === 'sql' ? 'btn-glow' : 'btn-secondary'}
              style={{ fontSize: '0.85rem' }}
            >
              <Target size={16} /> SQL & Evidence Transparency
            </button>

            <button
              onClick={() => setActiveTab('table')}
              className={activeTab === 'table' ? 'btn-glow' : 'btn-secondary'}
              style={{ fontSize: '0.85rem' }}
            >
              Raw Query Results ({activeResult.table_data?.rows?.length || 0})
            </button>
          </div>

          {/* TAB 1: Insights & Visualization */}
          {activeTab === 'insights' && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 480px', gap: '20px' }}>
              {/* Plotly Chart View */}
              <div className="glass-panel" style={{ padding: '24px' }}>
                <h3 style={{ fontSize: '1rem', color: 'var(--primary-cyan)', marginBottom: '16px' }}>
                  {activeResult.visualization?.title || 'Automated Plotly Visualization'}
                </h3>
                <PlotlyViewer plotlySpec={activeResult.visualization?.plotly_spec} />
              </div>

              {/* Business Insights Card */}
              <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <h3 style={{ fontSize: '1rem', color: 'var(--accent-purple)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Lightbulb size={18} /> Evidence-Backed Business Recommendations
                </h3>

                <div style={{ background: 'rgba(56,189,248,0.1)', borderLeft: '4px solid var(--primary-cyan)', padding: '16px', borderRadius: '8px' }}>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>Key Empirical Finding</p>
                  <p style={{ fontSize: '0.95rem', fontWeight: 600, color: '#fff', marginTop: '4px', lineHeight: 1.5 }}>
                    {activeResult.insights?.key_finding}
                  </p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Magnitude Impact</p>
                    <h4 style={{ fontSize: '1.1rem', color: 'var(--warning-amber)', marginTop: '4px' }}>
                      {activeResult.insights?.magnitude}
                    </h4>
                  </div>

                  <div style={{ background: 'rgba(15,23,42,0.6)', padding: '12px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Statistical Method</p>
                    <h4 style={{ fontSize: '0.85rem', color: '#fff', marginTop: '4px' }}>
                      {activeResult.transparency?.statistical_method}
                    </h4>
                  </div>
                </div>

                <div>
                  <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '8px' }}>Recommended Actions:</h4>
                  <ul style={{ listStyle: 'none', paddingLeft: 0, display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {(activeResult.insights?.evidence_linked_recommendations || []).map((rec, idx) => (
                      <li key={idx} style={{ fontSize: '0.85rem', color: 'var(--text-main)', display: 'flex', alignItems: 'flex-start', gap: '8px', lineHeight: 1.5 }}>
                        <CheckCircle2 size={16} color="var(--success-green)" style={{ flexShrink: 0, marginTop: '2px' }} /> {rec}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {/* TAB 2: SQL Transparency */}
          {activeTab === 'sql' && (
            <SQLTransparencyDrawer
              transparency={activeResult.transparency}
              evidence={activeResult.insights?.raw_evidence_summary}
            />
          )}

          {/* TAB 3: Raw Table */}
          {activeTab === 'table' && (
            <div className="glass-panel" style={{ padding: '24px' }}>
              <h3 style={{ fontSize: '1rem', color: 'var(--primary-cyan)', marginBottom: '16px' }}>Query Results Matrix</h3>
              <div style={{ overflowX: 'auto', maxHeight: '450px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                      {(activeResult.table_data?.columns || []).map((col, idx) => (
                        <th key={idx} style={{ padding: '10px' }}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {(activeResult.table_data?.rows || []).map((row, rIdx) => (
                      <tr key={rIdx} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                        {(activeResult.table_data?.columns || []).map((col, cIdx) => (
                          <td key={cIdx} style={{ padding: '10px' }}>{String(row[col])}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="glass-panel" style={{ padding: '60px', textAlign: 'center', color: 'var(--text-muted)' }}>
          Click a <strong>Quick Prompt</strong> above or type any business question to execute natural language BI copilot reasoning.
        </div>
      )}
    </div>
  );
}
