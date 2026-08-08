import axios from 'axios';

const API_BASE = '/api';

export const askCopilotQuery = async (question, sessionId = 'default_session', previousContext = null) => {
  const res = await axios.post(`${API_BASE}/copilot/ask`, {
    question,
    session_id: sessionId,
    previous_context: previousContext
  });
  return res.data;
};

export const fetchSemanticCatalog = async () => {
  const res = await axios.get(`${API_BASE}/metrics/catalog`);
  return res.data;
};

export const runBenchmarkSuite = async (maxQuestions = 100) => {
  const res = await axios.get(`${API_BASE}/benchmark/run`, {
    params: { max_questions: maxQuestions }
  });
  return res.data;
};

export const fetchObservabilityLogs = async () => {
  const res = await axios.get(`${API_BASE}/observability/logs`);
  return res.data;
};
