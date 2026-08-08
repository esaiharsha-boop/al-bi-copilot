import React, { useEffect, useRef } from 'react';

export default function PlotlyViewer({ plotlySpec, title }) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!plotlySpec || !plotlySpec.data || !containerRef.current) return;

    // Load Plotly globally or dynamically
    if (window.Plotly) {
      window.Plotly.newPlot(containerRef.current, plotlySpec.data, plotlySpec.layout, { responsive: true, displayModeBar: false });
    } else {
      import('plotly.js-dist-min').then((Plotly) => {
        Plotly.newPlot(containerRef.current, plotlySpec.data, plotlySpec.layout, { responsive: true, displayModeBar: false });
      });
    }
  }, [plotlySpec]);

  if (!plotlySpec || !plotlySpec.data) {
    return (
      <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
        No chart visualization spec generated.
      </div>
    );
  }

  return (
    <div style={{ width: '100%', height: '360px' }}>
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
    </div>
  );
}
