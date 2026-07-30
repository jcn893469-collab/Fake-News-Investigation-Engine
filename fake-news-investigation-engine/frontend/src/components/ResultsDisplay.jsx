import React from 'react';

function ResultsDisplay({ results }) {
  const getVerdictColor = (isMinformation) => {
    return isMinformation ? '#e74c3c' : '#27ae60';
  };

  const getConfidenceColor = (score) => {
    if (score > 80) return '#e74c3c';
    if (score > 60) return '#f39c12';
    return '#27ae60';
  };

  if (results.error) {
    return (
      <div className="results-error">
        <p>❌ {results.error}</p>
      </div>
    );
  }

  const overallVerdict = results.overall_verdict;
  const mlClassification = results.ml_classification;

  return (
    <div className="results-display">
      <div className="results-header">
        <h2>Investigation Results</h2>
        <p className="timestamp">{new Date(results.timestamp).toLocaleString()}</p>
      </div>

      <div className="verdict-card" style={{ borderLeft: `4px solid ${getVerdictColor(overallVerdict.is_misinformation)}` }}>
        <h3>Overall Verdict</h3>
        <div className="verdict-content">
          <p className="verdict-status" style={{ color: getVerdictColor(overallVerdict.is_misinformation) }}>
            {overallVerdict.is_misinformation ? '⚠️ MISINFORMATION DETECTED' : '✅ CONTENT VERIFIED'}
          </p>
          <p className="verdict-confidence">
            Confidence: <strong style={{ color: getConfidenceColor(overallVerdict.confidence_score) }}>
              {overallVerdict.confidence_score.toFixed(2)}%
            </strong>
          </p>
          <p className="verdict-recommendation">{overallVerdict.recommendation}</p>
        </div>
      </div>

      <div className="analysis-grid">
        <div className="analysis-card">
          <h4>🤖 ML Classification</h4>
          <div className="metric">
            <span>Fake Probability:</span>
            <strong style={{ color: getConfidenceColor(mlClassification.fake_probability * 100) }}>
              {(mlClassification.fake_probability * 100).toFixed(2)}%
            </strong>
          </div>
          <div className="metric">
            <span>Real Probability:</span>
            <strong>{(mlClassification.real_probability * 100).toFixed(2)}%</strong>
          </div>
        </div>

        <div className="analysis-card">
          <h4>📚 Evidence Retrieved</h4>
          <div className="metric">
            <span>Documents Found:</span>
            <strong>{results.evidence_retrieved.count}</strong>
          </div>
          {results.evidence_retrieved.sources.length > 0 && (
            <div className="sources-list">
              {results.evidence_retrieved.sources.map((source, idx) => (
                <p key={idx}>• {source}</p>
              ))}
            </div>
          )}
        </div>
      </div>

      {results.credibility_analysis && (
        <div className="analysis-card full-width">
          <h4>📋 Credibility Analysis</h4>
          <pre>{JSON.stringify(results.credibility_analysis, null, 2)}</pre>
        </div>
      )}

      <div className="results-id">
        Investigation ID: <code>{results.investigation_id}</code>
      </div>
    </div>
  );
}

export default ResultsDisplay;
