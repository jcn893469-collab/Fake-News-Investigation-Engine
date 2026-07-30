import React, { useState, useEffect } from 'react';

function Dashboard() {
  const [stats, setStats] = useState({
    totalInvestigations: 0,
    accuracyRate: 0,
    misinformationDetected: 0,
    averageConfidence: 0
  });

  useEffect(() => {
    // Fetch dashboard stats
    // This would connect to your backend endpoint
  }, []);

  return (
    <div className="dashboard">
      <h2>Investigation Dashboard</h2>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Investigations</h3>
          <p className="stat-number">{stats.totalInvestigations}</p>
        </div>
        
        <div className="stat-card">
          <h3>Accuracy Rate</h3>
          <p className="stat-number">{stats.accuracyRate}%</p>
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
        <p>Dashboard feature coming soon...</p>
      </div>
    </div>
  );
}

export default Dashboard;
