import React, { useState } from 'react';

const ReportForm = ({ onSubmit }) => {
  const [text, setText] = useState('');
  const [location, setLocation] = useState(null);
  const [isRecording, setIsRecording] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({ text, location });
    setText('');
    setIsRecording(false);
  };

  return (
    <form onSubmit={handleSubmit} className="report-form">
      <h3>Report Issue</h3>
      <div className="form-group">
        <label>Voice Input</label>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="e.g., 'Current poyindi' or 'Neellu vachayi'"
          disabled={isRecording}
          rows={2}
        ></textarea>
      </div>
      
      {location && (
        <div className="form-group">
          <label>Your Location</label>
          <p>{`Lat: ${location.lat}, Lng: ${location.lng}`}</p>
        </div>
      )}

      <button type="submit" disabled={isRecording} className="submit-btn">
        {isRecording ? 'Listening...' : 'Submit Report'}
      </button>
    </form>
  );
};

export default ReportForm;