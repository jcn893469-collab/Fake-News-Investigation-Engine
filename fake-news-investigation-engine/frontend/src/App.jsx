import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import UploadForm from './components/UploadForm';
import ResultsDisplay from './components/ResultsDisplay';
import './styles/App.css';

function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('investigate');

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const handleInvestigate = async (content) => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/investigate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: content,
          source: 'user_input',
          article_type: 'article'
        })
      });
      const data = await response.json();
      if (!response.ok) {
        setResults({ error: data.detail || 'Failed to analyze content' });
      } else {
        setResults(data);
      }
    } catch (error) {
      console.error('Error investigating:', error);
      setResults({ error: 'Failed to analyze content' });
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (file) => {
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await fetch(`${API_BASE_URL}/api/investigate/file`, {
        method: 'POST',
        body: formData
      });
      const data = await response.json();
      if (!response.ok) {
        setResults({ error: data.detail || 'Failed to process file' });
      } else {
        setResults(data);
      }
    } catch (error) {
      console.error('Error uploading file:', error);
      setResults({ error: 'Failed to process file' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🔍 AI Fake News Investigation Engine</h1>
        <p>Advanced misinformation detection using multi-agent AI</p>
      </header>

      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'investigate' ? 'active' : ''}`}
          onClick={() => setActiveTab('investigate')}
        >
          Investigate
        </button>
        <button 
          className={`tab ${activeTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => setActiveTab('dashboard')}
        >
          Dashboard
        </button>
      </div>

      <main className="app-main">
        {activeTab === 'investigate' ? (
          <>
            <UploadForm onSubmit={handleInvestigate} onFileUpload={handleFileUpload} loading={loading} />
            {results && <ResultsDisplay results={results} />}
          </>
        ) : (
          <Dashboard />
        )}
      </main>
    </div>
  );
}

export default App;
