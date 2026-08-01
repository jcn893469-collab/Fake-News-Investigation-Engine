import React, { useState, useEffect } from 'react';

function Dashboard() {
  const [stats, setStats] = useState({
    totalInvestigations: 0,
    misinformationDetected: 0,
    averageConfidence: 0,
    recent: [],
  });
  const [error, setError] = useState(null);
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  useEffect(() => {
    let cancelled = false;

    const fetchStats = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/stats`);
        if (!response.ok) throw new Error(`Request failed: ${response.status}`);
        const data = await response.json();
        if (!cancelled) setError(null);
        if (!cancelled) setStats(data);
      } catch (err) {
        if (!cancelled) setError('Could not load dashboard stats');
      }
    };

    fetchStats();
    const interval = setInterval(fetchStats, 10000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [API_BASE_URL]);

  const detectionRate = stats.totalInvestigations
    ? ((stats.misinformationDetected / stats.totalInvestigations) * 100).toFixed(1)
    : 0;

  return (
    <div className="dashboard">
      <h2>Investigation Dashboard</h2>
      {error && <p className="dashboard-error">⚠️ {error}</p>}

      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Investigations</h3>
          <p className="stat-number">{stats.totalInvestigations}</p>
        </div>

        <div className="stat-card">
          <h3>Misinformation Rate</h3>
          <p className="stat-number">{detectionRate}%</p>
        </div>

        <div className="stat-card">
          <h3>Misinformation Detected</h3>
          <p className="stat-number">{stats.misinformationDetected}</p>
        </div>

        <div className="stat-card">
          <h3>Avg Confidence</h3>
          <p className="stat-number">{stats.averageConfidence}%</p>
        </div>
      </div>

      <div className="dashboard-section">
        <h3>Recent Investigations</h3>
        {stats.recent && stats.recent.length > 0 ? (
          <table className="recent-table">
            <thead>
              <tr>
                <th>Source</th>
                <th>Verdict</th>
                <th>Confidence</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent.map((item) => (
                <tr key={item.investigation_id}>
                  <td>{item.source}</td>
                  <td style={{ color: item.is_misinformation ? '#e74c3c' : '#27ae60' }}>
                    {item.is_misinformation ? '⚠️ Flagged' : '✅ Verified'}
                  </td>
                  <td>{item.confidence_score}%</td>
                  <td>{new Date(item.timestamp).toLocaleTimeString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No investigations yet. Run one from the Investigate tab.</p>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
