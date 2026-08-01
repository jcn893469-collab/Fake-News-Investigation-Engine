import React from 'react';

function ResultsDisplay({ results }) {
  const getVerdictColor = (isMisinformation) => (isMisinformation ? '#e74c3c' : '#27ae60');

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

  const overallVerdict = results.overall_verdict || {};
  const mlClassification = results.ml_classification || {};
  const credibility = results.credibility_analysis || {};
  const bias = results.bias_detection || {};
  const factCheck = results.fact_check || {};
  const confidenceScore = Number(overallVerdict.confidence_score) || 0;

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
            Confidence: <strong style={{ color: getConfidenceColor(confidenceScore) }}>
              {confidenceScore.toFixed(2)}%
            </strong>
          </p>
          <p className="verdict-recommendation">{overallVerdict.recommendation}</p>
          {mlClassification.model_status === 'heuristic_fallback' && (
            <p className="verdict-note">
              ℹ️ ML classifier hasn't been trained yet — this used a lightweight heuristic instead.
            </p>
          )}
        </div>
      </div>

      <div className="analysis-grid">
        <div className="analysis-card">
          <h4>🤖 ML Classification</h4>
          <div className="metric">
            <span>Fake Probability:</span>
            <strong style={{ color: getConfidenceColor((mlClassification.fake_probability || 0) * 100) }}>
              {((mlClassification.fake_probability || 0) * 100).toFixed(2)}%
            </strong>
          </div>
          <div className="metric">
            <span>Real Probability:</span>
            <strong>{((mlClassification.real_probability || 0) * 100).toFixed(2)}%</strong>
          </div>
        </div>

        <div className="analysis-card">
          <h4>📚 Evidence Retrieved</h4>
          <div className="metric">
            <span>Documents Found:</span>
            <strong>{results.evidence_retrieved?.count ?? 0}</strong>
          </div>
          {results.evidence_retrieved?.sources?.length > 0 && (
            <div className="sources-list">
              {results.evidence_retrieved.sources.map((source, idx) => (
                <p key={idx}>• {source}</p>
              ))}
            </div>
          )}
        </div>

        <div className="analysis-card">
          <h4>⚖️ Bias Detection</h4>
          {bias.error ? (
            <p className="analysis-unavailable">{bias.error}</p>
          ) : (
            <>
              <div className="metric"><span>Type:</span><strong>{bias.bias_type || '—'}</strong></div>
              <div className="metric"><span>Level:</span><strong>{bias.bias_level || '—'}</strong></div>
              <div className="metric"><span>Neutrality Score:</span><strong>{bias.neutrality_score ?? '—'}</strong></div>
            </>
          )}
        </div>

        <div className="analysis-card">
          <h4>✅ Fact Check</h4>
          {factCheck.error ? (
            <p className="analysis-unavailable">{factCheck.error}</p>
          ) : (
            <>
              <div className="metric"><span>Verdict:</span><strong>{factCheck.verdict || '—'}</strong></div>
              <p className="fact-explanation">{factCheck.explanation}</p>
            </>
          )}
        </div>
      </div>

      {credibility && !credibility.error && (
        <div className="analysis-card full-width">
          <h4>📋 Credibility Analysis</h4>
          <div className="metric"><span>Credibility Score:</span><strong>{credibility.credibility_score ?? '—'}</strong></div>
          <div className="metric"><span>Category:</span><strong>{credibility.fake_news_category || '—'}</strong></div>
          {Array.isArray(credibility.key_findings) && credibility.key_findings.length > 0 && (
            <ul>
              {credibility.key_findings.map((finding, idx) => <li key={idx}>{finding}</li>)}
            </ul>
          )}
          {credibility.recommendations && <p>{credibility.recommendations}</p>}
        </div>
      )}

      <div className="results-id">
        Investigation ID: <code>{results.investigation_id}</code>
      </div>
    </div>
  );
}

export default ResultsDisplay;
