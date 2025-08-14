import React, { useEffect, useState } from 'react';

const apiBase = (process.env.REACT_APP_API_BASE as string) || 'http://localhost:8001';

function App() {
  const [health, setHealth] = useState<string>('');

  useEffect(() => {
    fetch(`${apiBase}/health`).then(async (r) => {
      const j = await r.json();
      setHealth(JSON.stringify(j));
    }).catch(() => setHealth('')); 
  }, []);

  return (
    <div style={{ fontFamily: 'system-ui, Arial', padding: 24 }}>
      <h1>Operate-I UI</h1>
      <p>Backend API base: <code>{apiBase}</code></p>
      <p>Health: <code>{health || '...'}</code></p>
      <p>Open API docs: <a href={`${apiBase}/docs`} target="_blank" rel="noreferrer">{`${apiBase}/docs`}</a></p>
    </div>
  );
}

export default App;
