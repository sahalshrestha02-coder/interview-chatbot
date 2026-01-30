import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Upload, Send, Briefcase, User, Search, MessageSquare, Star, Github } from 'lucide-react';
import './App.css';

const API_BASE = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([
    { role: 'agent', text: 'Welcome to the Agentic Interview Portal. Please start by uploading your CV.' }
  ]);
  const [inputText, setInputText] = useState('');
  const [jds, setJds] = useState([]);
  const [selectedJd, setSelectedJd] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [currentCv, setCurrentCv] = useState(null);
  const [stage, setStage] = useState('upload'); // upload, match, interview, feedback
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Fetch JDs on load
    axios.get(`${API_BASE}/jds`).then(res => {
      setJds(res.data.jds);
      if (res.data.jds.length > 0) setSelectedJd(res.data.jds[0]);
    });
  }, []);

  const addMessage = (role, text) => {
    setMessages(prev => [...prev, { role, text }]);
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post(`${API_BASE}/upload-cv`, formData);
      setCurrentCv(res.data.filename);
      addMessage('user', `Uploaded CV: ${file.name}`);
      addMessage('agent', `Great! I've parsed your CV. I found skills such as: ${res.data.data.skills.join(', ')}.`);
      addMessage('agent', `Now, please select the Job Description you are applying for in the sidebar and click "Start Interview".`);
      setStage('match');
    } catch (err) {
      addMessage('agent', 'Error uploading CV. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const [sessionId, setSessionId] = useState(null);

  const startInterview = async () => {
    if (!currentCv || !selectedJd) return;
    setLoading(true);
    try {
      const res = await axios.post(`${API_BASE}/start-interview`, null, {
        params: { cv_filename: currentCv, jd_filename: selectedJd }
      });
      setSessionId(res.data.session_id);
      addMessage('agent', res.data.greeting);

      if (res.data.requires_github) {
        addMessage('agent', "[Orchestrator]: I noticed your GitHub is missing. Could you please paste a link here?");
        setStage('github_prompt');
      } else {
        // If GitHub is already present, the backend needs to handle this transition
        // For simplicity in this demo, we'll prompt for it anyway if missing in CV
        // or add a 'continue' trigger.
        setStage('interview');
        addNextQuestion(res.data.session_id);
      }
    } catch (err) {
      addMessage('agent', 'Error starting interview.');
    } finally {
      setLoading(false);
    }
  };

  const addNextQuestion = async (sid) => {
    setLoading(true);
    try {
      // For simplicity, we trigger the first question after verifying (or skipping) GitHub
      const res = await axios.post(`${API_BASE}/chat-turn`, null, {
        params: { session_id: sid, user_message: "Let's start the technical interview." }
      });
      addMessage('agent', res.data.response);
      setStage('interview');
    } catch (err) {
      addMessage('agent', 'Error fetching next question.');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    const text = inputText;
    setInputText('');
    addMessage('user', text);

    setLoading(true);
    try {
      if (stage === 'github_prompt') {
        const res = await axios.post(`${API_BASE}/submit-github`, null, {
          params: { session_id: sessionId, github_url: text }
        });
        addMessage('agent', "Verification Research:");
        addMessage('agent', res.data.research);
        addMessage('agent', "Let's move to the technical interview.");
        addMessage('agent', res.data.first_question);
        setStage('interview');
      } else if (stage === 'interview') {
        const res = await axios.post(`${API_BASE}/chat-turn`, null, {
          params: { session_id: sessionId, user_message: text }
        });
        addMessage('agent', res.data.response);

        if (res.data.stage === 'feedback') {
          addMessage('agent', "Interview Concluded. Here is your final evaluation:");
          addMessage('agent', res.data.evaluation);
          setStage('feedback');
        }
      }
    } catch (err) {
      addMessage('agent', `Error in ${stage} turn.`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="sidebar">
        <h2>Dashboard</h2>
        <div style={{ marginTop: '20px' }}>
          <h4>1. Upload CV</h4>
          <label className="btn-secondary" style={{ display: 'inline-block', width: '100%', textAlign: 'center', marginTop: '10px', cursor: 'pointer' }}>
            <Upload size={16} /> {isUploading ? 'Uploading...' : 'Choose File'}
            <input type="file" hidden onChange={handleFileUpload} disabled={isUploading} />
          </label>
        </div>

        <div style={{ marginTop: '30px' }}>
          <h4>2. Select Job</h4>
          <div className="jd-list">
            {jds.map(jd => (
              <div
                key={jd}
                className={`jd-item ${selectedJd === jd ? 'active' : ''}`}
                onClick={() => setSelectedJd(jd)}
              >
                {jd.replace('.txt', '').split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
              </div>
            ))}
          </div>
        </div>

        <button
          style={{ marginTop: 'auto' }}
          disabled={!currentCv || stage !== 'match' || loading}
          onClick={startInterview}
        >
          {loading ? 'Processing...' : 'Start Interview'}
        </button>
      </div>

      <div className="main-content">
        <div className="chat-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <MessageSquare size={20} color="#6366f1" />
            <h3 style={{ fontSize: '1.1rem' }}>Interview Session</h3>
          </div>
          <div style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>
            {stage.toUpperCase()} STAGE
          </div>
        </div>

        <div className="chat-messages">
          {messages.map((m, i) => (
            <div key={i} className={`message ${m.role}`}>
              {m.text}
            </div>
          ))}
          {loading && (
            <div className="typing-indicator">
              <div className="dot"></div>
              <div className="dot"></div>
              <div className="dot"></div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="chat-input-area" onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Type your response..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            disabled={stage === 'upload' || stage === 'match' || stage === 'feedback' || loading}
          />
          <button type="submit" disabled={!inputText || loading}>
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
