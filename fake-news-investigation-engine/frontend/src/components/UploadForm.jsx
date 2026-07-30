import React, { useState } from 'react';

function UploadForm({ onSubmit, onFileUpload, loading }) {
  const [content, setContent] = useState('');
  const [activeTab, setActiveTab] = useState('text');

  const handleTextSubmit = (e) => {
    e.preventDefault();
    if (content.trim()) {
      onSubmit(content);
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      onFileUpload(file);
    }
  };

  return (
    <div className="upload-form">
      <div className="form-tabs">
        <button 
          className={`form-tab ${activeTab === 'text' ? 'active' : ''}`}
          onClick={() => setActiveTab('text')}
        >
          📝 Text Input
        </button>
        <button 
          className={`form-tab ${activeTab === 'file' ? 'active' : ''}`}
          onClick={() => setActiveTab('file')}
        >
          📄 Upload File
        </button>
      </div>

      {activeTab === 'text' ? (
        <form onSubmit={handleTextSubmit} className="text-form">
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Paste the article, tweet, or news content here..."
            rows="10"
            disabled={loading}
          />
          <button type="submit" disabled={loading || !content.trim()}>
            {loading ? '🔄 Analyzing...' : '🔍 Investigate'}
          </button>
        </form>
      ) : (
        <div className="file-form">
          <label htmlFor="file-input" className="file-label">
            <span>📤 Click to upload or drag and drop</span>
            <p>PDF, DOCX, or TXT files (Max 10MB)</p>
          </label>
          <input
            id="file-input"
            type="file"
            onChange={handleFileChange}
            accept=".pdf,.docx,.txt"
            disabled={loading}
          />
        </div>
      )}
    </div>
  );
}

export default UploadForm;
