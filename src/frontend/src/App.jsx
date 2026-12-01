import React, { useState, useEffect } from 'react';
import ReportForm from './components/ReportForm';
import './App.css';

const App = () => {
  const [reports, setReports] = useState([]);
  const [intent, setIntent] = useState(null);
  const [statusQuery, setStatusQuery] = useState(false);

  const API_URL = 'https://line-bol-1.onrender.com/api';

  const submitReport = async (data) => {
    try {
      const response = await fetch(`${API_URL}/reports/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const report = await response.json();
      setReports([report, ...reports]);
      console.log('Report created:', report);
    } catch (error) {
      console.error('Error creating report:', error);
    }
  };

  const classifyIntent = async (text) => {
    try {
      const response = await fetch(`${API_URL}/intent/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ text }),
      });
      const result = await response.json();
      setIntent(result);
      setStatusQuery(result.intent === 'status_query');
      console.log('Intent classified:', result);
    } catch (error) {
      console.error('Error classifying intent:', error);
    }
  };

  const loadReports = async () => {
    try {
      const response = await fetch(`${API_URL}/reports/`);
      const reports = await response.json();
      setReports(reports);
    } catch (error) {
      console.error('Error loading reports:', error);
    }
  };

  const confirmReport = async (reportId, userId) => {
    try {
      const response = await fetch(`${API_URL}/reports/${reportId}/confirm`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ user_id: userId }),
      });
      const report = await response.json();
      setReports(reports.map(r => r.id === reportId ? report : r));
      console.log('Report confirmed:', report);
    } catch (error) {
      console.error('Error confirming report:', error);
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  return (
    <div className="app">
      <header>
        <h1>Line-Bol: Telugu Voice Reporting</h1>
        <p>Community issue reporting system</p>
      </header>

      <main>
        {/* Intent Classification Section */}
        {intent && (
          <div className="intent-card">
            <h3>Intent Classification</h3>
            <p><strong>Text:</strong> {intent.intent}</p>
            <p>Confidence: {Math.round(intent.confidence * 100)}%</p>
            <p>{intent.explanation || ''}</p>
          </div>
        )}

        {/* Status Query Indicator */}
        {statusQuery && (
          <div className="status-query-badge">
            <strong>Status Query</strong> - This is a question, not a report submission
          </div>
        )}

        {/* Report Form */}
        <section>
          <h2>Submit a Report</h2>
          <ReportForm onSubmit={submitReport} />
        </section>

        {/* Reports List */}
        <section>
          <h2>Current Reports</h2>
          <div className="reports-list">
            {reports.map(report => (
              <div key={report.id} className="report-item">
                <div className="report-info">
                  <span>{report.report_type || 'Unknown'}</span>
                  <span>{report.user_text.substring(0, 50) + (report.user_text.length > 50 ? '...' : '')}</span>
                </div>
                <div className="report-actions">
                  <button onClick={() => confirmReport(report.id, 'resident1')}
                    className="confirm-btn">Confirm</button>
                  <span>{report.status}</span>
                </div>
              </div>
            ))}
          </div>
          {reports.length === 0 && <p>No reports yet</p>}
        </section>
      </main>
    </div>
  );
};

export default App;