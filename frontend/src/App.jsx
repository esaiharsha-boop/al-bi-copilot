import React, { useState } from 'react';
import Header from './components/Header';
import CopilotChatView from './components/CopilotChatView';
import SemanticCatalogView from './components/SemanticCatalogView';
import BenchmarkView from './components/BenchmarkView';
import ObservabilityView from './components/ObservabilityView';

export default function App() {
  const [activeTab, setActiveTab] = useState('chat');

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header activeTab={activeTab} setActiveTab={setActiveTab} />

      <main style={{ flex: 1 }}>
        {activeTab === 'chat' && <CopilotChatView />}
        {activeTab === 'semantic' && <SemanticCatalogView />}
        {activeTab === 'benchmark' && <BenchmarkView />}
        {activeTab === 'observability' && <ObservabilityView />}
      </main>
    </div>
  );
}
